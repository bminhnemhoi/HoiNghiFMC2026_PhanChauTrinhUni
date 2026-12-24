# Cue session: design simulation for both rules, spec update and plan text (24 December 2026)

Written by an AI agent (Claude Fable 5.2, in the role of project statistician). No person has checked this file or
the work it describes. The cue session has not been run: no model was run, no Kaggle or Modal command was called, no
study question was sent anywhere, `sentences_approved` is still false in `configs/cuespec.yaml`, and
`experiments/cue/plan_filed.json` does not exist. Nothing was committed. No file under `data/runs/` was opened (the
names of the stored bridge files were listed once, to check the paths that the plan text prints).

Status of this file: DONE (items 1 to 5). Every simulated number below is copied by code from
`results/cue/design_sim.json` (the texts of `scripts/analysis/cuespec_design_sim.py`); none is typed by hand.

## 0. Short answers

- **Registry keys**: none written. The session has no data, so there is no result to register. The simulation script
  can write the keys `cue.design.*` with `--put`; I did not run it, because `results/numbers.json` is a shared file
  that this task does not name as mine (section 7).
- **DR decisions applied**: none. DR0 to DR13 are rules of the main study; this step is a design simulation and two
  texts.
- **Figures**: none.
- **Results that do not favour the earlier design**: the two-condition rule of 23 December is above its limit in
  6 of the 6 new size scenarios (the three-condition rule in 0; section 2.2); the A/A control at the level of 23 December (0.95) fails in a noticeable
  share of simulated sessions with nothing wrong (section 2.4); the three-condition rule costs power (section 2.3).

Start state: branch `t8/gpu-cue-session`. SHA-256 (first 16) of the files as found:

| File | SHA-256 as found (first 16) |
| --- | --- |
| `scripts/analysis/cuespec_design_sim.py` | `a80385fc8578db77` |
| `results/cue/design_sim.json` | `999049941016b311` |
| `review/method_upgrade_2026-12-23/cue_design_sim.md` | `0878f2ad53d4be21` |
| `review/method_upgrade_2026-12-23/cue_session_spec.md` | `eec47487cd27eef4` |
| `src/vnsoc/analysis/cuespec.py` (not mine, read only) | `974cf0dee1eb56ea` |
| `scripts/analysis/cuespec.py` (not mine, read only) | `c91e7b0c28b0e2b8` |
| `tests/test_cuespec_analysis.py` (only the simulation tests are mine) | `01b05809b9c4d49c` |
| `configs/cuespec.yaml` (not edited) | `da45d17b6526074a` |

Copies of the files of mine as found are in the scratch folder
`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cue2\sim\orig\`.

## Progress log

- [x] (1) simulation script: six scenarios, both rules, A/A block, texts, tests
- [x] (2) full run, JSON and report regenerated
- [x] (3) spec sections 6 to 10, 12, 13
- [x] (4) `experiments/cue/plan_v1.md`
- [x] (5) tests and ruff

## 1. Simulation script (item 1) - DONE

File: `scripts/analysis/cuespec_design_sim.py` (SHA-256 at the start of the full run, first 16: `85abee06e3591a4c`).

- Finding A.1 part 1: six size scenarios appended last (`size.het1.d20.gl01`, `.gl02`, `.gl03`, `size.het5.d20.gl01`,
  `.gl02`, `.gl03`; index 66 to 71). The 66 scenarios of the run of 23 December keep their index, and with it their
  seeds and draws. Now 24 size and 48 power scenarios. Comment of `HET` and the report text corrected as the finding
  asks (pairs are independent only at `share_gl` 0); one bullet per set of unequal effects, not per scenario.
- Both rules for every scenario. One replicate calls `vnsoc.analysis.cuespec.estimate(test=True, require_gl=False)` and
  `...require_gl=True)` and counts the value `rejects` of each call; the parts alone are the `rule_parts` of that
  function. The script holds no copy of the rule. Which rule is the configured one is read from
  `configs/cuespec.yaml` through `cuespec.decision_config()` and stored in the JSON (`config`), together with the fact
  that the comment above the value still says "awaiting the author's decision".
- A/A block (finding A.2): `aa_frame` builds the outcome rows of A0 and A0b for the 726 (model, item) pairs of the
  real structure; an answer is in one of five classes with fixed shares (design values, not estimates: moh 0.40,
  foreign and cued 0.10, foreign 0.10, other value 0.25, no value 0.15); the answer of A0b is the same answer, drawn
  again from the same shares with probability q in 0.02, 0.05, 0.20. The verdict is `cuespec.aa_control(level=...)`
  at each of the two levels the config may name (`cuespec.AA_LEVELS`: 0.95 and 0.9875); the configured level is read
  from the config.
- Finding A.12: the six power cells in which the true difference equals the discordance rate are marked "(a)" in
  every table and explained under it (power 1 by construction); the guideline interval alone is reported with its own
  count of scenarios above the limit and its largest rate, per group of scenarios.
- Wording: a rule is reported as "at or below the limit in k of n size scenarios" or "ABOVE the limit in ...", with
  the largest rate and where. No text of the script says that a rule holds its size. In every text the script writes,
  one simulated contrast or session is called a "run" (the plan text must not use the word that the code uses).
- Seeds: contrast scenarios `20261223 + 100000 * scenario index + run index`; A/A scenarios
  `20261223 + 100000 * (1000 + index of q) + run index`; bootstrap seed and B as registered (20261001, 10,000).
- A third speed shortcut besides the two of 23 December: the two calls of `estimate` of one run ask for the same two
  intervals, so the second call gets the stored result of the first (`_memo_interval`). The first `--verify` runs of
  every scenario are computed again with all registered functions untouched and must be equal bit for bit.
- New modes, all from the saved JSON and without simulation: `--refresh` (writes the report again; labels the JSON
  again if the author changed a decision in the config), `--fill FILE...` (writes the marked blocks of the spec and
  the plan text), `--check-fill FILE...` (exit 1 unless every block equals the JSON; also refuses when the JSON names
  another configured rule or level than the config of the day), `--put` (registry keys `cue.design.*`; NOT run by me,
  see "Not done"). `_save` now writes through a temporary file, so a reader never sees half a file.
- Cross-check before the run (scratch script `cross.py`, B = 10,000, seeds of the real scenarios): 48 of 48 runs of
  `replicate()` equal `cuespec.sim_replicate()` in every field (`rule_two` = `rule`, `rule_three` =
  `rule_with_guideline_interval`, parts, estimate, limits, P). So the module's two code paths agree.
- Tests (in `tests/test_cuespec_analysis.py`, only the section "design simulation script" was replaced; the 1,919
  lines above it are byte-identical to the file as found): grid (24 + 48, the six new ones last, old indices pinned),
  both memos, decisions taken from the module under both rules (spy and a fake decision function), A/A block (spy on
  `aa_control`, shares, q = 0 gives exactly zero), report statements under both config values (hand-made rows; no
  "holds its size"), blocks/fill/refresh/put, the saved JSON against report, spec and plan, and the small run on the
  real structure.

## 2. Full run (item 2) - DONE

### 2.1 Runs, time, Monte Carlo error

Command (background, log in the scratch folder `logs/full_run.log`):

```
PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe -B scripts/analysis/cuespec_design_sim.py --reps-size 3000 --reps-power 1000 --reps-aa 1000 --workers 4
```

- Size scenarios: 3000 runs each. Monte Carlo standard error of a true rate of 0.025: 0.0029. Limit = 0.025 + 2 standard errors = 0.0307.
- Power scenarios: 1000 runs each. Monte Carlo standard error of a rate near 0.5: 0.0158.
- A/A scenarios: 1000 runs each. Monte Carlo standard error of a rate near 0.05: 0.0069; near 0.15: 0.0113.
- Bootstrap resamples per interval: 10000 (seed 20261001), as registered. Run of 2026-12-24T20:24:55+07:00, 2898 s on 4 worker process(es).
- Checked against the registered functions: 75 runs, all equal bit for bit.
- Numbers: `results/cue/design_sim.json`; full report: `review/method_upgrade_2026-12-23/cue_design_sim.md`; script: `scripts/analysis/cuespec_design_sim.py`.

- Run time: 2898 s (48.3 minutes) on 4 worker processes, for 72 contrast scenarios and 3
  A/A scenarios. Bootstrap draws were not reduced.
- Runs used: 3000 per size scenario, 1000 per power scenario, 1000 per A/A scenario.
- Monte Carlo standard error near 0.025: 0.00285 (limit 0.0307); near 0.5: 0.0158; A/A near 0.05:
  0.0069.
- Why fewer runs than on 23 December (5000 per size scenario and 2000 per power scenario then). A first attempt with the larger counts
  was started and stopped by me after 3 scenarios: the machine was shared with other agents and one size
  scenario took about two minutes, so the run would have taken about two hours. Only my own process tree was
  stopped. The 3 scenarios it finished (`size.plain.d10.gl00`, `size.plain.d10.gl01`, `size.plain.d10.gl02`) gave the two-condition rate and the three single parts
  of the run of 23 December to the last printed digit (log `logs/full_run_abandoned_5000.log`).
- Same draws as on 23 December. The seed of a run depends on the scenario index and the run index only, so the
  runs of this file are the first runs of the run of 23 December for the 66 scenarios both have
  (6 are new). For the two-condition rule the largest change of a rate between the two files is in
  `power.nested.d10.gl00.e03`: 0.2795 with 2000 runs on 23 December, 0.2520 with 1000 runs now. Standardised by the error of a subsample, 6 of 66 differences are beyond 2 (by chance about one
  in twenty is expected there); the largest is -2.74 in `power.nested.d10.gl00.e03`; 21 are positive and 39 negative,
  mean -0.26. More differences are negative than positive, so I checked whether the code gives other values
  than on 23 December: 2 scenarios were computed again with the run counts of 23 December (`size.nested.d10.gl01` with 5000 runs and `power.nested.d10.gl00.e03` with 2000 runs;
  the second is the one with the largest difference), and the two-condition rate and the three single parts
  equalled the file of 23 December exactly (scratch files `recheck.json`, `logs/recheck.log`). The differences are
  therefore those between the first runs and all runs of the same sequence, that is, subsampling error.
- Check against the registered functions: 75 runs (the first of every scenario) computed again with every
  shortcut off, all equal bit for bit. Before the run, 48 of 48 runs equalled `cuespec.sim_replicate()` in every
  field (section 1).

What was simulated:

- Real cluster structure of the H1 set: 242 items, 191 conflict families, 23 guidelines with [49, 24, 21, 17, 16, 15, 15, 14, 12, 12, 8, 7, 5, 5, 4, 4, 4, 3, 3, 1, 1, 1, 1] items; 9 families hold items of more than one guideline. 3 models, so 726 paired differences per contrast.
- One run = one simulated contrast: d in {-1, 0, +1} per (model, item). P(d != 0) is the discordance rate. P(d = +1) - P(d = -1) is the true difference.
- Dependence: one standard normal latent value per pair with two thresholds. `share_gl` is the share of its variance that all pairs of a guideline have in common. Set `plain`: nothing else is shared. Set `nested`: also a family share of 0.1 and an item share of 0.3 (the three models answer one item alike).
- Unequal guideline effects (sets `het1`, `het5`): the item-weighted true difference is exactly 0, but the guidelines differ. `het1`: the 1 largest guideline(s) at -0.10, all the others at the positive value that makes the item-weighted mean 0. `het5`: the 5 largest guideline(s) at -0.15, all the others at the positive value that makes the item-weighted mean 0. Discordance 0.20. With `share_gl` 0 the pairs are independent; with `share_gl` above 0 the pairs of a guideline share a component.
- Scenario names: `size.<set>.d<discordance x 100>.gl<share_gl x 10>`; a power scenario ends with `.e<true difference x 100>`.
- A/A control: each (model, item) pair: answer class at A0 drawn independently with the shares below; the answer of A0b is the same answer, drawn again from the same shares with probability q. Shares of the answer classes (design values, not estimates of any model): moh 0.40, foreign_cued 0.10, foreign 0.10, other_value 0.25, no_value 0.15. Outcomes: `cued` = foreign_cued; `moh` = moh; `foreign` = foreign_cued or foreign; `novalue` = no_value. Every outcome has a true difference of 0 and the changes are independent across pairs.

### 2.2 Size, both rules

`Limit` = 0.025 + 2 Monte Carlo standard errors of a true rate of 0.025. `SE` = Monte Carlo standard error of the
rate shown (the Monte Carlo margin of a rate is 2 SE).

- **Two-condition rule** (the alternative; not the rule in `configs/cuespec.yaml`): the rejection rate was at or below the limit in 18 of 24 size scenarios and ABOVE the limit in 6: `size.het1.d20.gl01` (0.0533), `size.het1.d20.gl02` (0.0427), `size.het1.d20.gl03` (0.0523), `size.het5.d20.gl01` (0.1077), `size.het5.d20.gl02` (0.1650), `size.het5.d20.gl03` (0.1990). There this rule does not keep the one-sided error at the nominal level. Largest rate 0.1990 (Monte Carlo standard error 0.0073) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025.
- **Three-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): the rejection rate was at or below the limit in 24 of 24 size scenarios. Largest rate 0.0173 (Monte Carlo standard error 0.0024) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.
- **Two-condition rule**: the rejection rate was at or below the limit in 0 of 6 scenarios with unequal effects and a shared guideline component and ABOVE the limit in 6: `size.het1.d20.gl01` (0.0533), `size.het1.d20.gl02` (0.0427), `size.het1.d20.gl03` (0.0523), `size.het5.d20.gl01` (0.1077), `size.het5.d20.gl02` (0.1650), `size.het5.d20.gl03` (0.1990). There this rule does not keep the one-sided error at the nominal level. Largest rate 0.1990 (Monte Carlo standard error 0.0073) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025.
- **Three-condition rule**: the rejection rate was at or below the limit in 6 of 6 scenarios with unequal effects and a shared guideline component. Largest rate 0.0173 (Monte Carlo standard error 0.0024) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.

| Scenario | Runs | Limit | Two-condition rule: rate (SE) | At or below the limit | Three-condition rule: rate (SE) | At or below the limit | Sign-flip part alone | Family-interval part alone | Guideline interval alone |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `size.plain.d10.gl00` | 3000 | 0.0307 | 0.0047 (0.0012) | yes | 0.0037 (0.0011) | yes | 0.0217 | 0.0223 | 0.0223 |
| `size.plain.d10.gl01` | 3000 | 0.0307 | 0.0213 (0.0026) | yes | 0.0100 (0.0018) | yes | 0.0280 | 0.1400 | 0.0297 |
| `size.plain.d10.gl02` | 3000 | 0.0307 | 0.0157 (0.0023) | yes | 0.0057 (0.0014) | yes | 0.0200 | 0.1823 | 0.0240 |
| `size.plain.d10.gl03` | 3000 | 0.0307 | 0.0237 (0.0028) | yes | 0.0093 (0.0018) | yes | 0.0253 | 0.2217 | 0.0250 |
| `size.plain.d20.gl00` | 3000 | 0.0307 | 0.0077 (0.0016) | yes | 0.0057 (0.0014) | yes | 0.0240 | 0.0237 | 0.0233 |
| `size.plain.d20.gl01` | 3000 | 0.0307 | 0.0187 (0.0025) | yes | 0.0080 (0.0016) | yes | 0.0243 | 0.1667 | 0.0263 |
| `size.plain.d20.gl02` | 3000 | 0.0307 | 0.0240 (0.0028) | yes | 0.0080 (0.0016) | yes | 0.0283 | 0.2223 | 0.0273 |
| `size.plain.d20.gl03` | 3000 | 0.0307 | 0.0197 (0.0025) | yes | 0.0073 (0.0016) | yes | 0.0220 | 0.2223 | 0.0243 |
| `size.nested.d10.gl00` | 3000 | 0.0307 | 0.0110 (0.0019) | yes | 0.0080 (0.0016) | yes | 0.0323 | 0.0287 | 0.0267 |
| `size.nested.d10.gl01` | 3000 | 0.0307 | 0.0177 (0.0024) | yes | 0.0120 (0.0020) | yes | 0.0300 | 0.1057 | 0.0350 |
| `size.nested.d10.gl02` | 3000 | 0.0307 | 0.0163 (0.0023) | yes | 0.0060 (0.0014) | yes | 0.0230 | 0.1410 | 0.0227 |
| `size.nested.d10.gl03` | 3000 | 0.0307 | 0.0213 (0.0026) | yes | 0.0087 (0.0017) | yes | 0.0247 | 0.1717 | 0.0250 |
| `size.nested.d20.gl00` | 3000 | 0.0307 | 0.0070 (0.0015) | yes | 0.0050 (0.0013) | yes | 0.0243 | 0.0267 | 0.0260 |
| `size.nested.d20.gl01` | 3000 | 0.0307 | 0.0130 (0.0021) | yes | 0.0053 (0.0013) | yes | 0.0210 | 0.1270 | 0.0267 |
| `size.nested.d20.gl02` | 3000 | 0.0307 | 0.0170 (0.0024) | yes | 0.0070 (0.0015) | yes | 0.0213 | 0.1620 | 0.0233 |
| `size.nested.d20.gl03` | 3000 | 0.0307 | 0.0207 (0.0026) | yes | 0.0093 (0.0018) | yes | 0.0233 | 0.1973 | 0.0240 |
| `size.het1.d20.gl00` | 3000 | 0.0307 | 0.0150 (0.0022) | yes | 0.0020 (0.0008) | yes | 0.0970 | 0.0253 | 0.0037 |
| `size.het5.d20.gl00` | 3000 | 0.0307 | 0.0063 (0.0014) | yes | 0.0000 (0.0000) | yes | 0.7950 | 0.0063 | 0.0000 |
| `size.het1.d20.gl01` | 3000 | 0.0307 | 0.0533 (0.0041) | NO | 0.0167 (0.0023) | yes | 0.0783 | 0.1750 | 0.0370 |
| `size.het1.d20.gl02` | 3000 | 0.0307 | 0.0427 (0.0037) | NO | 0.0143 (0.0022) | yes | 0.0567 | 0.2147 | 0.0330 |
| `size.het1.d20.gl03` | 3000 | 0.0307 | 0.0523 (0.0041) | NO | 0.0150 (0.0022) | yes | 0.0607 | 0.2560 | 0.0350 |
| `size.het5.d20.gl01` | 3000 | 0.0307 | 0.1077 (0.0057) | NO | 0.0030 (0.0010) | yes | 0.6110 | 0.1107 | 0.0030 |
| `size.het5.d20.gl02` | 3000 | 0.0307 | 0.1650 (0.0068) | NO | 0.0120 (0.0020) | yes | 0.4923 | 0.1783 | 0.0120 |
| `size.het5.d20.gl03` | 3000 | 0.0307 | 0.1990 (0.0073) | NO | 0.0173 (0.0024) | yes | 0.4407 | 0.2213 | 0.0193 |

Each condition alone, over all size scenarios:

- Sign-flip part alone: above the limit in 9 of 24 size scenarios; largest rate 0.7950 in `size.het5.d20.gl00` (unequal guideline effects `het5`, pairs independent).
- Family-interval part alone: above the limit in 18 of 24 size scenarios; largest rate 0.2560 in `size.het1.d20.gl03` (unequal guideline effects `het1`, guideline share 0.3).
- Guideline interval alone: above the limit in 4 of 24 size scenarios; largest rate 0.0370 in `size.het1.d20.gl01` (unequal guideline effects `het1`, guideline share 0.1).

The guideline interval alone is above the limit in 4 of 24 size scenarios: `size.nested.d10.gl01` (0.0350), `size.het1.d20.gl01` (0.0370), `size.het1.d20.gl02` (0.0330), `size.het1.d20.gl03` (0.0350). The limit
is not adjusted for the number of scenarios, and these rates are close to it; alone the guideline interval is not a
test with a guaranteed level. In the three-condition rule it is one condition of three, and the rate of that rule is
at or below the limit in every scenario that was run.

### 2.3 Power, both rules

- **Two-condition rule** (the alternative; not the rule in `configs/cuespec.yaml`): power between 0.077 in `power.nested.d20.gl01.e03` (discordance 0.20, guideline share 0.1, family and item components, true difference 0.03) and 0.983 in `power.plain.d10.gl00.e08` (discordance 0.10, guideline share 0.0, true difference 0.08), over the power scenarios whose power is not fixed by construction (42 of 48).
- **Three-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): power between 0.032 in `power.plain.d20.gl03.e03` (discordance 0.20, guideline share 0.3, true difference 0.03) and 0.983 in `power.plain.d10.gl00.e08` (discordance 0.10, guideline share 0.0, true difference 0.08), over the power scenarios whose power is not fixed by construction (42 of 48).
- The three-condition rule rejects only where the two-condition rule rejects, so its power is never higher. Largest difference 0.212 in `power.plain.d20.gl03.e10` (discordance 0.20, guideline share 0.3, true difference 0.10): 0.538 against 0.326. Median difference over these scenarios 0.067; no difference in 3 of 42.

| Scenario | Runs | Two-condition rule: power (SE) | Three-condition rule: power (SE) | Sign-flip part alone | Family-interval part alone | Guideline interval alone |
| --- | --- | --- | --- | --- | --- | --- |
| `power.plain.d10.gl00.e03` | 1000 | 0.349 (0.015) | 0.321 (0.015) | 0.393 | 0.700 | 0.613 |
| `power.plain.d10.gl00.e05` | 1000 | 0.744 (0.014) | 0.741 (0.014) | 0.744 | 0.993 | 0.981 |
| `power.plain.d10.gl00.e08` | 1000 | 0.983 (0.004) | 0.983 (0.004) | 0.983 | 1.000 | 1.000 |
| `power.plain.d10.gl00.e10` (a) | 1000 | 1.000 (0.000) | 1.000 (0.000) | 1.000 | 1.000 | 1.000 |
| `power.plain.d10.gl01.e03` | 1000 | 0.239 (0.013) | 0.146 (0.011) | 0.266 | 0.587 | 0.252 |
| `power.plain.d10.gl01.e05` | 1000 | 0.560 (0.016) | 0.426 (0.016) | 0.583 | 0.890 | 0.600 |
| `power.plain.d10.gl01.e08` | 1000 | 0.949 (0.007) | 0.926 (0.008) | 0.949 | 1.000 | 0.968 |
| `power.plain.d10.gl01.e10` (a) | 1000 | 1.000 (0.000) | 0.999 (0.001) | 1.000 | 1.000 | 0.999 |
| `power.plain.d10.gl02.e03` | 1000 | 0.211 (0.013) | 0.121 (0.010) | 0.222 | 0.588 | 0.198 |
| `power.plain.d10.gl02.e05` | 1000 | 0.468 (0.016) | 0.306 (0.015) | 0.484 | 0.819 | 0.414 |
| `power.plain.d10.gl02.e08` | 1000 | 0.918 (0.009) | 0.819 (0.012) | 0.921 | 0.992 | 0.856 |
| `power.plain.d10.gl02.e10` (a) | 1000 | 1.000 (0.000) | 0.995 (0.002) | 1.000 | 1.000 | 0.995 |
| `power.plain.d10.gl03.e03` | 1000 | 0.136 (0.011) | 0.070 (0.008) | 0.149 | 0.542 | 0.126 |
| `power.plain.d10.gl03.e05` | 1000 | 0.377 (0.015) | 0.220 (0.013) | 0.383 | 0.812 | 0.305 |
| `power.plain.d10.gl03.e08` | 1000 | 0.876 (0.010) | 0.689 (0.015) | 0.880 | 0.985 | 0.737 |
| `power.plain.d10.gl03.e10` (a) | 1000 | 1.000 (0.000) | 0.971 (0.005) | 1.000 | 1.000 | 0.971 |
| `power.plain.d20.gl00.e03` | 1000 | 0.164 (0.012) | 0.132 (0.011) | 0.216 | 0.439 | 0.368 |
| `power.plain.d20.gl00.e05` | 1000 | 0.427 (0.016) | 0.409 (0.016) | 0.441 | 0.857 | 0.781 |
| `power.plain.d20.gl00.e08` | 1000 | 0.811 (0.012) | 0.809 (0.012) | 0.811 | 1.000 | 0.994 |
| `power.plain.d20.gl00.e10` | 1000 | 0.918 (0.009) | 0.918 (0.009) | 0.918 | 1.000 | 1.000 |
| `power.plain.d20.gl01.e03` | 1000 | 0.112 (0.010) | 0.061 (0.008) | 0.129 | 0.444 | 0.137 |
| `power.plain.d20.gl01.e05` | 1000 | 0.223 (0.013) | 0.142 (0.011) | 0.246 | 0.642 | 0.270 |
| `power.plain.d20.gl01.e08` | 1000 | 0.579 (0.016) | 0.433 (0.016) | 0.599 | 0.897 | 0.576 |
| `power.plain.d20.gl01.e10` | 1000 | 0.807 (0.012) | 0.679 (0.015) | 0.820 | 0.968 | 0.780 |
| `power.plain.d20.gl02.e03` | 1000 | 0.087 (0.009) | 0.041 (0.006) | 0.103 | 0.434 | 0.088 |
| `power.plain.d20.gl02.e05` | 1000 | 0.199 (0.013) | 0.114 (0.010) | 0.212 | 0.600 | 0.204 |
| `power.plain.d20.gl02.e08` | 1000 | 0.443 (0.016) | 0.262 (0.014) | 0.457 | 0.811 | 0.378 |
| `power.plain.d20.gl02.e10` | 1000 | 0.635 (0.015) | 0.445 (0.016) | 0.651 | 0.914 | 0.548 |
| `power.plain.d20.gl03.e03` | 1000 | 0.088 (0.009) | 0.032 (0.006) | 0.097 | 0.445 | 0.069 |
| `power.plain.d20.gl03.e05` | 1000 | 0.162 (0.012) | 0.084 (0.009) | 0.169 | 0.565 | 0.138 |
| `power.plain.d20.gl03.e08` | 1000 | 0.359 (0.015) | 0.213 (0.013) | 0.383 | 0.776 | 0.320 |
| `power.plain.d20.gl03.e10` | 1000 | 0.538 (0.016) | 0.326 (0.015) | 0.556 | 0.848 | 0.422 |
| `power.nested.d10.gl00.e03` | 1000 | 0.252 (0.014) | 0.224 (0.013) | 0.297 | 0.517 | 0.464 |
| `power.nested.d10.gl00.e05` | 1000 | 0.670 (0.015) | 0.652 (0.015) | 0.681 | 0.947 | 0.904 |
| `power.nested.d10.gl00.e08` | 1000 | 0.962 (0.006) | 0.962 (0.006) | 0.962 | 1.000 | 1.000 |
| `power.nested.d10.gl00.e10` (a) | 1000 | 1.000 (0.000) | 1.000 (0.000) | 1.000 | 1.000 | 1.000 |
| `power.nested.d10.gl01.e03` | 1000 | 0.183 (0.012) | 0.116 (0.010) | 0.209 | 0.500 | 0.234 |
| `power.nested.d10.gl01.e05` | 1000 | 0.507 (0.016) | 0.399 (0.015) | 0.534 | 0.830 | 0.561 |
| `power.nested.d10.gl01.e08` | 1000 | 0.920 (0.009) | 0.886 (0.010) | 0.920 | 0.997 | 0.949 |
| `power.nested.d10.gl01.e10` (a) | 1000 | 1.000 (0.000) | 1.000 (0.000) | 1.000 | 1.000 | 1.000 |
| `power.nested.d20.gl00.e03` | 1000 | 0.095 (0.009) | 0.077 (0.008) | 0.147 | 0.281 | 0.241 |
| `power.nested.d20.gl00.e05` | 1000 | 0.286 (0.014) | 0.261 (0.014) | 0.321 | 0.633 | 0.548 |
| `power.nested.d20.gl00.e08` | 1000 | 0.639 (0.015) | 0.628 (0.015) | 0.645 | 0.976 | 0.947 |
| `power.nested.d20.gl00.e10` | 1000 | 0.833 (0.012) | 0.829 (0.012) | 0.833 | 1.000 | 0.991 |
| `power.nested.d20.gl01.e03` | 1000 | 0.077 (0.008) | 0.034 (0.006) | 0.098 | 0.330 | 0.092 |
| `power.nested.d20.gl01.e05` | 1000 | 0.199 (0.013) | 0.126 (0.010) | 0.231 | 0.572 | 0.258 |
| `power.nested.d20.gl01.e08` | 1000 | 0.499 (0.016) | 0.380 (0.015) | 0.514 | 0.855 | 0.562 |
| `power.nested.d20.gl01.e10` | 1000 | 0.694 (0.015) | 0.562 (0.016) | 0.706 | 0.940 | 0.700 |

(a) Scenarios in which the true difference equals the discordance rate (6 of 48): no pair is -1, every non-zero pair is +1, and the power is 1 by construction. They carry no information about the rule.

### 2.4 A/A control: false-stop rates

Share of simulated sessions with nothing wrong (repeat noise only) in which the control fails and the sequence ends
with sentence F0.

- **Four intervals at level 0.95** (the alternative; not the level in `configs/cuespec.yaml`): share of simulated sessions with repeat noise only in which the control failed: q = 0.02: 0.120 (Monte Carlo standard error 0.010); q = 0.05: 0.162 (Monte Carlo standard error 0.012); q = 0.20: 0.130 (Monte Carlo standard error 0.011).
- **Four intervals at level 0.9875** (the level in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): share of simulated sessions with repeat noise only in which the control failed: q = 0.02: 0.011 (Monte Carlo standard error 0.003); q = 0.05: 0.032 (Monte Carlo standard error 0.006); q = 0.20: 0.039 (Monte Carlo standard error 0.006).

| q | Runs | Share of pairs whose answer class changed | Control fails, four intervals at 0.95: rate (SE) | Control fails, four intervals at 0.9875: rate (SE) | Single outcomes outside zero at 0.95 (cued, moh, foreign, novalue) | Single outcomes outside zero at 0.9875 (cued, moh, foreign, novalue) |
| --- | --- | --- | --- | --- | --- | --- |
| 0.02 | 1000 | 0.015 | 0.120 (0.010) | 0.011 (0.003) | 0.020, 0.037, 0.054, 0.026 | 0.000, 0.006, 0.004, 0.001 |
| 0.05 | 1000 | 0.036 | 0.162 (0.012) | 0.032 (0.006) | 0.052, 0.056, 0.053, 0.033 | 0.003, 0.015, 0.015, 0.004 |
| 0.20 | 1000 | 0.147 | 0.130 (0.011) | 0.039 (0.006) | 0.044, 0.034, 0.036, 0.042 | 0.011, 0.008, 0.011, 0.014 |

### 2.5 Files written by the run

- `results/cue/design_sim.json` (complete run; `complete: true`, `all_checks_equal: true`).
- `review/method_upgrade_2026-12-23/cue_design_sim.md`: regenerated from the JSON by the script. The banner
  "Outdated" of the earlier file is gone, and the text of the file equals `report(json)` (test
  `test_saved_design_simulation_is_what_the_report_the_spec_and_the_plan_show`).

## 3. Spec `cue_session_spec.md` (item 3) - DONE

432 lines (173 as found). Changes by section:

- **Head**: the banner "Sections 7 to 9 are behind the code" is removed. The head line says which sections an AI
  agent revised on 24 December 2026 and that no person has checked the file.
- **Section 6**: three cases as the code treats them: a cut-off answer (kept and graded when the last try is still
  cut off; counted per model and cell), a missing answer (the session is not complete; no estimate), an extraction
  (the analysis waits; an extraction that returns nothing is label 6).
- **Section 7**: split into 7.1 (the three-condition rule as the configured rule, the two-condition rule as the
  alternative, why they differ), 7.2 (simulated error rates and power of both rules, written from the JSON into
  marked blocks: run, model, size summary, size table, power summary, power table; one sentence on the single
  conditions), 7.3 (the sequence, with the plan-record condition and the state "estimate only"), 7.4 (exploratory and
  descriptive outputs, with the two PX counts, the split C2 and the cut-off counts; versions).
- **Section 8**: the order "controls first"; the A/A control at the configured level with the alternative, and the
  simulated false-stop rates of both levels (marked blocks); the positive control named; the bridge on all session
  pairs.
- **Section 9**: the four wording states in a table (`prespecified`, `exploratory_plan`, `exploratory_late_plan`,
  `exploratory_no_plan`) with the status sentence of each; the fixed sentences copied from the module by code
  (`|en`, `.prop`), checked by `test_fixed_sentences_keep_the_words_of_the_spec_and_flag_every_number`.
- **Section 10**: the driver named as the caller of `numbers.put`; the simulation script as the second caller; the
  plan text listed; the list of registry keys completed (PX counts, split C2, cut-off counts, A/A level, decisions,
  design keys).
- **Section 11**: unchanged.
- **Section 12**: 12.1 has the two decisions for the author before filing. (A) three-condition or two-condition
  rule; (B) A/A level 0.9875 or 0.95. Each has both options, the simulated numbers of both (marked blocks) and an AI
  recommendation, which is not a decision: A1 (three conditions) and B1 (0.9875). 12.2 lists ten other open points.
- **Section 13 "Changes"**: new, dated 24 December 2026.

`scripts/analysis/cuespec_design_sim.py --check-fill` on the spec and on the plan text ends with exit code 0: every
marked block equals the JSON, and the JSON names the rule and the level that the config holds today.

## 4. Plan text `experiments/cue/plan_v1.md` (item 4) - DONE

398 lines, English, a draft for the author. It was built by a scratch script from a template: the fixed
sentences are copied from `vnsoc.analysis.cuespec` by code, the prompt templates from the table of the spec (GI, EX
and EN compared with `configs/cuespec.yaml`), the constants from `configs/cuespec.yaml`, the simulated numbers by
`--fill`, and the SHA-256 values of the committed files from the files.

| Section | Content | Brackets |
| --- | --- | --- |
| Head | AI-written draft; no person checked it; sources of every number | none |
| 1. Status and timing | nothing run; what exists; who decides; what was known (main study unblinded; stored answers of the same three models to A0, A1 and PC on the same items; extension answers blinded and not graded on 24 December 2026); not independent evidence; timing rule | `[author approves the three sentences]`, `[author decision A]`, `[author decision B]`, `[OSF URL]`, `[date]` (day of the deposit), `[date]` (state of the extension answers) |
| 2. Question and contrasts | C1; C2 and C2g; exploratory EX contrasts; descriptive outputs | none |
| 3. Cells, models, items, engine | items; the nine cells with their prompts; PX assignment and check value; queue; models and pins by reference; Kaggle T4, decoding | none |
| 4. Outcomes and grading | registered grader and labels; four outcomes; cut-off answer, missing answer, extraction failure | none |
| 5. Decision rule, sequence, alpha | 5.1 estimate, intervals, test; 5.2 the rule as configured (three conditions) and the alternative with its limiting sentence; 5.3 sequence; 5.4 alpha; 5.5 exploratory and descriptive outputs, versions | `[author decision A]` |
| 6. Controls | order "controls first"; A/A control, both levels, what happens when it fails; positive control; bridge | `[author decision B]` |
| 7. A model that fails its pins; an incomplete session | runner checks; continuation under the same plan record; no estimate until complete; fewer than three models is a deviation; more than one Kaggle session per model is reported | none |
| 8. Fixed sentences | four wording states (late-plan and no-plan included); LEAD, LEAD_NO_PLAN, S1, F1, S2, F2, N, F0, EX, the two bridge sentences; order | none (the square brackets inside F2 are the three texts the module chooses from) |
| 9. Simulated operating characteristics | eight marked blocks from the JSON; both rules, the configured one named | none |
| 10. Deviations | six rules | none |
| 11. What is not claimed | seven points | none |
| 12. Files and SHA-256 | table of sixteen rows; command that fills the column; order at filing | `[to be computed at filing]` in ten rows (and once in the sentence that explains it) |

SHA-256 values printed in the table now (computed from the files on 24 December 2026): `requests_v1.jsonl`,
`px_cues.jsonl`, `SHA256SUMS`, `configs/models.yaml`, `src/vnsoc/run/cuespec.py`. Left as
`[to be computed at filing]`: `configs/cuespec.yaml`, the analysis module and driver, the runner, the gate, the
kernel script, the simulation script and its JSON (all still under revision), and the files under `data/runs/`
that the analysis reads but the plan record does not bind (not read by me).

Choices of the AI agent in the plan text that are not in the spec or the config, for the author to accept or change
before the deposit:

1. Section 7, fourth point: if a model cannot be completed under its pins, the planned analysis is not run, and an
   analysis of fewer than three models is a deviation with estimates only. (The code gives no estimate for an
   incomplete session; the spec did not say what follows.)
2. Section 7, last point, and spec 12.2 point 5: more than one Kaggle session for a model is reported as a deviation
   from the first words of sentence S1 ("In one T4 session").
3. Section 10: a departure is written in `docs/DECISIONS.md` and in a dated addendum beside the deposit before the
   affected analysis is run; no control is repeated and no model is run again because of an outcome.
4. Section 1: `[OSF URL]` is the address of the OSF project that receives the deposit, because the text cannot hold
   the address of its own deposited file without changing after the deposit. The address and time of the file go
   into the plan record.
5. Section 12: the table has rows for `configs/models.yaml`, the builder, the kernel script, the simulation script,
   its JSON, the cue-key index and the stored bridge answers, beyond the files the task listed. The last two close
   the gap of finding A.9 (files the plan record does not bind) only if the author fills them.

Words: the plan text does not use the three words the task excludes for these analyses; the only match of a search
for them is the file name `src/vnsoc/analysis/confirmatory.py`. The word "robustness" appears once, inside the
module's sentence LEAD.

## 5. Defects and observations in the analysis files

No defect was found in `src/vnsoc/analysis/cuespec.py` or `scripts/analysis/cuespec.py`; neither file was changed
(SHA-256, first 16, now: `974cf0dee1eb56ea` and `c91e7b0c28b0e2b8`; `configs/cuespec.yaml`: `da45d17b6526074a`). The decision that the
simulation counts is the module's own (`estimate(...)["rejects"]`); 48 of 48 cross-checked runs agreed with
`sim_replicate`, and 75 runs agreed with the registered functions bit for bit.

Observations, none of them a demonstrated defect:

1. In the state `exploratory_plan` the first sentence is LEAD ("pre-specified robustness analysis") while the status
   sentence says the sequence is reported as exploratory. Spec 12.2 point 10.
2. Sentence S1 begins "In one T4 session"; the analysis does not read how many Kaggle sessions a model took. Spec
   12.2 point 5.
3. `test_constants_mirror_the_config` pins the comment "awaiting the author's decision" of the config. When the
   author decides A and B, that test and the comment change together; the simulation JSON is then labelled again
   with `--refresh` (no simulation).
4. `experiments/cue/README.md` (line 86) says that the plan text does not exist yet. The draft now exists. The
   README is a file of the runner step; I did not touch it.
5. The plan record binds the plan text, the three input files and the config. It does not bind the code, the
   cue-key index or the stored bridge answers (finding A.9). The plan text lists them in its hash table.

## 6. Warnings about assumptions

1. The simulation is a grid of nulls and alternatives under one latent model with design values. It is not a proof.
   The limit allows two Monte Carlo standard errors and is not adjusted for the number of scenarios.
2. The two-condition rule is above the limit in 6 of 6 scenarios where the guidelines differ
   in sign and share a component. If the author chooses it (option A2), the limiting sentence of spec 12.1 belongs in the plan and the
   paper.
3. The three-condition rule is conservative in every size scenario that was run and has less power; where the
   guidelines share a component the loss is largest (section 2.3). A session with a true difference of the size the
   authors hope for can end with F1 or F2 for lack of power. F1 and F2 are then not evidence of no effect.
4. The power of the specificity statement (C2 and C2g together) was not simulated; it is at most the smaller of the
   two single powers.
5. The guideline interval has 23 clusters of very unequal size (1 to 49 items); alone it is above the limit in some
   scenarios (section 2.2).
6. The A/A simulation has independent, symmetric repeat noise and one set of answer shares. Noise shared inside an
   item or a guideline, and a real drift between the main block and the duplicate block, were not simulated. With
   decoding at temperature 0 the two answers may be identical for most pairs; then few pairs differ, the intervals
   are discrete, and the false-stop rates above need not apply. With no changed answer at all the control passes
   (all four intervals are the point 0).
7. The session is not independent of the main study, and C1 is not blind (the stored A0 and PC answers of the same
   models are known).

## 7. Not done, and why

- `--put` (registry keys `cue.design.*`) was not run: `results/numbers.json` is shared with other agents and is not
  one of my files. Command for the owner of that file:
  `PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe -B scripts/analysis/cuespec_design_sim.py --put`.
- No second, larger run (the 5,000 and 2,000 runs of 23 December): it did not fit in about 60 minutes on the shared
  machine. The command is in the JSON; the seeds make a larger run an extension of this one.
- `experiments/cue/README.md` was not updated (not my file; observation 4 of section 5).
- Nothing was committed. `make verify` and the whole test suite were not run (rules of this step).
- The plan text is a draft. The author approves the three sentences, takes decisions A and B, fills the brackets,
  deposits it and writes the plan record. None of these was done, and no file says that it was.

## 8. Tests and ruff (last lines)

- `pytest tests/test_cuespec_analysis.py -k "design_simulation or reused_bootstrap or saved_design or fixed_sentences or constants_mirror"`:
  `13 passed, 64 deselected in 33.03s`
- `pytest tests/test_cuespec_analysis.py` (whole file, background): `77 passed in 5494.49s (1:31:34)`
- `ruff check --no-cache scripts/analysis/cuespec_design_sim.py tests/test_cuespec_analysis.py`: `All checks passed!`
- `cuespec_design_sim.py --check-fill` on the spec and the plan text: exit code 0.

## 9. Files of this step, SHA-256 at the end

| File | SHA-256 |
| --- | --- |
| `scripts/analysis/cuespec_design_sim.py` | `85abee06e3591a4cb9c66e6c05c32e0194029b5dc3c24e25c2489288c9c1e0f9` |
| `results/cue/design_sim.json` | `db9738bb500407cf9bccdcba3f1ab4c3d414044999c191b4625bb95f5f87e181` |
| `review/method_upgrade_2026-12-23/cue_design_sim.md` | `7f761d69f187fcbbcf9e5784f8049598f4d8a99405b0f5de660c6c81199a3f98` |
| `review/method_upgrade_2026-12-23/cue_session_spec.md` | `5176fe2cae5ec200d963834fd967845b35f45e200ab84657d39104eed1d21f24` |
| `experiments/cue/plan_v1.md` | `82b7a404714c2c08f7da25bf2b5aba87976aeaeb0f7769cac8943a014f739711` |
| `tests/test_cuespec_analysis.py` (the section "design simulation script" only) | `08cde73fd90ad1d3013f8a6a3ff944b9938704cf8cef3f2101103274a8c41299` |

This report file is the seventh file of the step. The two analysis files and the config are unchanged.

Order at filing, for the author: approval of the three sentences and decisions A and B in `configs/cuespec.yaml`;
`cuespec_design_sim.py --refresh`; `--fill` on the spec and the plan text; the brackets of the plan text; the
`sha256sum` command of plan section 12; the deposit on OSF; `scripts/analysis/cuespec.py file`.
