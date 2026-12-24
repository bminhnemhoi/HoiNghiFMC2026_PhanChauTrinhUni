# Cue session: design simulation of the decision rule (both rules) and of the A/A control

AI-written: the script and this text were written by an AI agent, and no person has checked them. Generated 2026-12-24T20:24:55+07:00 by `scripts/analysis/cuespec_design_sim.py`; this file is written from `results/cue/design_sim.json` and holds no number that is not in that file. Structure only: no model output was read and no session exists.

## Command

```
PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/cuespec_design_sim.py --reps-size 3000 --reps-power 1000 --reps-aa 1000 --workers 4
```

## The two rules

- Two-condition rule (the alternative; not the rule in `configs/cuespec.yaml`): a contrast rejects when all of these hold: one-sided exact sign-flip P over guideline clusters below alpha; lower limit of the family-cluster interval above zero.
- Three-condition rule (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): a contrast rejects when all of these hold: one-sided exact sign-flip P over guideline clusters below alpha; lower limit of the family-cluster interval above zero; lower limit of the guideline-cluster interval above zero.

`alpha` is 0.025, one-sided. The decision counted in this file is the value `rejects` of `vnsoc.analysis.cuespec.estimate(test=True, require_gl=<rule>)['rejects']`, the code of the analysis; the script holds no copy of the rule. Which rule is filed is the author's decision (spec section 12, decision A).

## What was simulated

- Real cluster structure of the H1 set: 242 items, 191 conflict families, 23 guidelines with [49, 24, 21, 17, 16, 15, 15, 14, 12, 12, 8, 7, 5, 5, 4, 4, 4, 3, 3, 1, 1, 1, 1] items; 9 families hold items of more than one guideline. 3 models, so 726 paired differences per contrast.
- One run = one simulated contrast: d in {-1, 0, +1} per (model, item). P(d != 0) is the discordance rate. P(d = +1) - P(d = -1) is the true difference.
- Dependence: one standard normal latent value per pair with two thresholds. `share_gl` is the share of its variance that all pairs of a guideline have in common. Set `plain`: nothing else is shared. Set `nested`: also a family share of 0.1 and an item share of 0.3 (the three models answer one item alike).
- Unequal guideline effects (sets `het1`, `het5`): the item-weighted true difference is exactly 0, but the guidelines differ. `het1`: the 1 largest guideline(s) at -0.10, all the others at the positive value that makes the item-weighted mean 0. `het5`: the 5 largest guideline(s) at -0.15, all the others at the positive value that makes the item-weighted mean 0. Discordance 0.20. With `share_gl` 0 the pairs are independent; with `share_gl` above 0 the pairs of a guideline share a component.
- Scenario names: `size.<set>.d<discordance x 100>.gl<share_gl x 10>`; a power scenario ends with `.e<true difference x 100>`.
- A/A control: each (model, item) pair: answer class at A0 drawn independently with the shares below; the answer of A0b is the same answer, drawn again from the same shares with probability q. Shares of the answer classes (design values, not estimates of any model): moh 0.40, foreign_cued 0.10, foreign 0.10, other_value 0.25, no_value 0.15. Outcomes: `cued` = foreign_cued; `moh` = moh; `foreign` = foreign_cued or foreign; `novalue` = no_value. Every outcome has a true difference of 0 and the changes are independent across pairs.
- Interval: `confirmatory.cluster_interval`, registered conservative rule, B = 10000, seed 20261001, as registered.
- Three shortcuts for speed, none changes a number. The sign-flip P is counted by a meet-in-the-middle method that gives the value of `confirmatory.sign_flip_exact`. The bootstrap weight matrix of `cluster_interval` depends only on the seed, the number of clusters and B, so it is drawn once and reused. The two calls of `estimate` of one run (one per rule) ask for the same intervals, so the second call gets the stored result. Check: 75 runs (the first 1 of every scenario, A/A scenarios included) were computed a second time with the registered functions untouched; every decision, estimate, interval limit and P was equal bit for bit in all of them.
- Seeds: contrast scenarios base_seed + 100000 * scenario index + run index; A/A scenarios base_seed + 100000 * (1000 + index of q) + run index; base seed 20261223.

## Runs and Monte Carlo error

- Size scenarios: 3000 runs each. Monte Carlo standard error of a true rate of 0.025: 0.0029. Limit = 0.025 + 2 standard errors = 0.0307.
- Power scenarios: 1000 runs each. Monte Carlo standard error of a rate near 0.5: 0.0158.
- A/A scenarios: 1000 runs each. Monte Carlo standard error of a rate near 0.05: 0.0069; near 0.15: 0.0113.
- Bootstrap resamples per interval: 10000 (seed 20261001), as registered. Run of 2026-12-24T20:24:55+07:00, 2898 s on 4 worker process(es).

## Size

Rejection rates when the item-weighted true difference is 0. `Limit` = 0.025 + 2 Monte Carlo standard errors of a true rate of 0.025. `SE` = Monte Carlo standard error of the rate shown.

- **Two-condition rule** (the alternative; not the rule in `configs/cuespec.yaml`): the rejection rate was at or below the limit in 18 of 24 size scenarios and ABOVE the limit in 6: `size.het1.d20.gl01` (0.0533), `size.het1.d20.gl02` (0.0427), `size.het1.d20.gl03` (0.0523), `size.het5.d20.gl01` (0.1077), `size.het5.d20.gl02` (0.1650), `size.het5.d20.gl03` (0.1990). There this rule does not keep the one-sided error at the nominal level. Largest rate 0.1990 (Monte Carlo standard error 0.0073) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025.
- **Three-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): the rejection rate was at or below the limit in 24 of 24 size scenarios. Largest rate 0.0173 (Monte Carlo standard error 0.0024) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.

### Every guideline has a true difference of 0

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

- **Two-condition rule**: the rejection rate was at or below the limit in 16 of 16 scenarios with equal effects. Largest rate 0.0240 (Monte Carlo standard error 0.0028) in `size.plain.d20.gl02` (discordance 0.20, guideline share 0.2); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.
- **Three-condition rule**: the rejection rate was at or below the limit in 16 of 16 scenarios with equal effects. Largest rate 0.0120 (Monte Carlo standard error 0.0020) in `size.nested.d10.gl01` (discordance 0.10, guideline share 0.1, family and item components); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.
- Sign-flip part alone: above the limit in 1 of 16 scenarios with equal effects; largest rate 0.0323 in `size.nested.d10.gl00` (discordance 0.10, guideline share 0.0, family and item components).
- Family-interval part alone: above the limit in 12 of 16 scenarios with equal effects; largest rate 0.2223 in `size.plain.d20.gl02` (discordance 0.20, guideline share 0.2).
- Guideline interval alone: above the limit in 1 of 16 scenarios with equal effects; largest rate 0.0350 in `size.nested.d10.gl01` (discordance 0.10, guideline share 0.1, family and item components).

### Unequal guideline effects, item-weighted difference 0

The estimand of a contrast is the item-weighted mean difference. Here it is exactly 0, but the guidelines differ: the largest guidelines have a negative difference and all the others a positive one (discordance 0.20; pairs independent at share_gl 0, a shared guideline component otherwise). The sign-flip statistic weights the guidelines equally, so it sees mostly positive guidelines; with a shared guideline component the family interval is too narrow at the same time.

| Scenario | Runs | Limit | Two-condition rule: rate (SE) | At or below the limit | Three-condition rule: rate (SE) | At or below the limit | Sign-flip part alone | Family-interval part alone | Guideline interval alone |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `size.het1.d20.gl00` | 3000 | 0.0307 | 0.0150 (0.0022) | yes | 0.0020 (0.0008) | yes | 0.0970 | 0.0253 | 0.0037 |
| `size.het5.d20.gl00` | 3000 | 0.0307 | 0.0063 (0.0014) | yes | 0.0000 (0.0000) | yes | 0.7950 | 0.0063 | 0.0000 |
| `size.het1.d20.gl01` | 3000 | 0.0307 | 0.0533 (0.0041) | NO | 0.0167 (0.0023) | yes | 0.0783 | 0.1750 | 0.0370 |
| `size.het1.d20.gl02` | 3000 | 0.0307 | 0.0427 (0.0037) | NO | 0.0143 (0.0022) | yes | 0.0567 | 0.2147 | 0.0330 |
| `size.het1.d20.gl03` | 3000 | 0.0307 | 0.0523 (0.0041) | NO | 0.0150 (0.0022) | yes | 0.0607 | 0.2560 | 0.0350 |
| `size.het5.d20.gl01` | 3000 | 0.0307 | 0.1077 (0.0057) | NO | 0.0030 (0.0010) | yes | 0.6110 | 0.1107 | 0.0030 |
| `size.het5.d20.gl02` | 3000 | 0.0307 | 0.1650 (0.0068) | NO | 0.0120 (0.0020) | yes | 0.4923 | 0.1783 | 0.0120 |
| `size.het5.d20.gl03` | 3000 | 0.0307 | 0.1990 (0.0073) | NO | 0.0173 (0.0024) | yes | 0.4407 | 0.2213 | 0.0193 |

- **Two-condition rule**: the rejection rate was at or below the limit in 2 of 8 scenarios with unequal effects and ABOVE the limit in 6: `size.het1.d20.gl01` (0.0533), `size.het1.d20.gl02` (0.0427), `size.het1.d20.gl03` (0.0523), `size.het5.d20.gl01` (0.1077), `size.het5.d20.gl02` (0.1650), `size.het5.d20.gl03` (0.1990). There this rule does not keep the one-sided error at the nominal level. Largest rate 0.1990 (Monte Carlo standard error 0.0073) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025.
- **Three-condition rule**: the rejection rate was at or below the limit in 8 of 8 scenarios with unequal effects. Largest rate 0.0173 (Monte Carlo standard error 0.0024) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.
- Sign-flip part alone: above the limit in 8 of 8 scenarios with unequal effects; largest rate 0.7950 in `size.het5.d20.gl00` (unequal guideline effects `het5`, pairs independent).
- Family-interval part alone: above the limit in 6 of 8 scenarios with unequal effects; largest rate 0.2560 in `size.het1.d20.gl03` (unequal guideline effects `het1`, guideline share 0.3).
- Guideline interval alone: above the limit in 3 of 8 scenarios with unequal effects; largest rate 0.0370 in `size.het1.d20.gl01` (unequal guideline effects `het1`, guideline share 0.1).

Of these, the scenarios with unequal effects and independent pairs:

- **Two-condition rule**: the rejection rate was at or below the limit in 2 of 2 scenarios with unequal effects and independent pairs. Largest rate 0.0150 (Monte Carlo standard error 0.0022) in `size.het1.d20.gl00` (unequal guideline effects `het1`, pairs independent); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.
- **Three-condition rule**: the rejection rate was at or below the limit in 2 of 2 scenarios with unequal effects and independent pairs. Largest rate 0.0020 (Monte Carlo standard error 0.0008) in `size.het1.d20.gl00` (unequal guideline effects `het1`, pairs independent); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.

Of these, the scenarios with unequal effects and a shared guideline component:

- **Two-condition rule**: the rejection rate was at or below the limit in 0 of 6 scenarios with unequal effects and a shared guideline component and ABOVE the limit in 6: `size.het1.d20.gl01` (0.0533), `size.het1.d20.gl02` (0.0427), `size.het1.d20.gl03` (0.0523), `size.het5.d20.gl01` (0.1077), `size.het5.d20.gl02` (0.1650), `size.het5.d20.gl03` (0.1990). There this rule does not keep the one-sided error at the nominal level. Largest rate 0.1990 (Monte Carlo standard error 0.0073) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025.
- **Three-condition rule**: the rejection rate was at or below the limit in 6 of 6 scenarios with unequal effects and a shared guideline component. Largest rate 0.0173 (Monte Carlo standard error 0.0024) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.

## Power

- **Two-condition rule** (the alternative; not the rule in `configs/cuespec.yaml`): power between 0.077 in `power.nested.d20.gl01.e03` (discordance 0.20, guideline share 0.1, family and item components, true difference 0.03) and 0.983 in `power.plain.d10.gl00.e08` (discordance 0.10, guideline share 0.0, true difference 0.08), over the power scenarios whose power is not fixed by construction (42 of 48).
- **Three-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): power between 0.032 in `power.plain.d20.gl03.e03` (discordance 0.20, guideline share 0.3, true difference 0.03) and 0.983 in `power.plain.d10.gl00.e08` (discordance 0.10, guideline share 0.0, true difference 0.08), over the power scenarios whose power is not fixed by construction (42 of 48).
- The three-condition rule rejects only where the two-condition rule rejects, so its power is never higher. Largest difference 0.212 in `power.plain.d20.gl03.e10` (discordance 0.20, guideline share 0.3, true difference 0.10): 0.538 against 0.326. Median difference over these scenarios 0.067; no difference in 3 of 42.

Every power scenario:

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

### Power of the two-condition rule: no shared component (set plain, share_gl 0)

| Discordance | difference 0.03 | difference 0.05 | difference 0.08 | difference 0.10 |
| --- | --- | --- | --- | --- |
| 0.10 | 0.349 | 0.744 | 0.983 | 1.000 (a) |
| 0.20 | 0.164 | 0.427 | 0.811 | 0.918 |

### Power of the three-condition rule: no shared component (set plain, share_gl 0)

| Discordance | difference 0.03 | difference 0.05 | difference 0.08 | difference 0.10 |
| --- | --- | --- | --- | --- |
| 0.10 | 0.321 | 0.741 | 0.983 | 1.000 (a) |
| 0.20 | 0.132 | 0.409 | 0.809 | 0.918 |

### Power of the two-condition rule: family and item components and a guideline share of 0.1 (set nested)

| Discordance | difference 0.03 | difference 0.05 | difference 0.08 | difference 0.10 |
| --- | --- | --- | --- | --- |
| 0.10 | 0.183 | 0.507 | 0.920 | 1.000 (a) |
| 0.20 | 0.077 | 0.199 | 0.499 | 0.694 |

### Power of the three-condition rule: family and item components and a guideline share of 0.1 (set nested)

| Discordance | difference 0.03 | difference 0.05 | difference 0.08 | difference 0.10 |
| --- | --- | --- | --- | --- |
| 0.10 | 0.116 | 0.399 | 0.886 | 1.000 (a) |
| 0.20 | 0.034 | 0.126 | 0.380 | 0.562 |

## A/A control

Share of simulated sessions with nothing wrong (repeat noise only) in which the control fails, that is, at least one of the four family intervals of A0 - A0b misses zero. A failed control ends the fixed sequence (sentence F0), and the analysis runs once.

- **Four intervals at level 0.95** (the alternative; not the level in `configs/cuespec.yaml`): share of simulated sessions with repeat noise only in which the control failed: q = 0.02: 0.120 (Monte Carlo standard error 0.010); q = 0.05: 0.162 (Monte Carlo standard error 0.012); q = 0.20: 0.130 (Monte Carlo standard error 0.011).
- **Four intervals at level 0.9875** (the level in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): share of simulated sessions with repeat noise only in which the control failed: q = 0.02: 0.011 (Monte Carlo standard error 0.003); q = 0.05: 0.032 (Monte Carlo standard error 0.006); q = 0.20: 0.039 (Monte Carlo standard error 0.006).

| q | Runs | Share of pairs whose answer class changed | Control fails, four intervals at 0.95: rate (SE) | Control fails, four intervals at 0.9875: rate (SE) | Single outcomes outside zero at 0.95 (cued, moh, foreign, novalue) | Single outcomes outside zero at 0.9875 (cued, moh, foreign, novalue) |
| --- | --- | --- | --- | --- | --- | --- |
| 0.02 | 1000 | 0.015 | 0.120 (0.010) | 0.011 (0.003) | 0.020, 0.037, 0.054, 0.026 | 0.000, 0.006, 0.004, 0.001 |
| 0.05 | 1000 | 0.036 | 0.162 (0.012) | 0.032 (0.006) | 0.052, 0.056, 0.053, 0.033 | 0.003, 0.015, 0.015, 0.004 |
| 0.20 | 1000 | 0.147 | 0.130 (0.011) | 0.039 (0.006) | 0.044, 0.034, 0.036, 0.042 | 0.011, 0.008, 0.011, 0.014 |

## Reading and limits

- A rate at or below its limit is not a proof that a rule keeps its error rate in that scenario: the limit allows two Monte Carlo standard errors, and it is not adjusted for the number of scenarios. A rate above the limit in one scenario can be chance when it is close to the limit; the tables give every rate with its standard error.
- The scenarios are a grid of nulls, not all nulls. The six scenarios with unequal effects and a shared guideline component were added because an independent check found the two-condition rule above its nominal level there (`cue_analysis_verify.md`, finding A.1).
- The sign-flip statistic is the unweighted sum of the guideline means. A guideline with one item weighs as much as the guideline with 49 items. The sign-flip part tests that the guideline means are symmetric about zero; the two interval parts test the item-weighted mean. They agree when every guideline has the same true difference.
- The guideline-cluster interval has 23 clusters of very unequal size. Alone it is not a test with a guaranteed level (see its column); in the three-condition rule it is one condition of three.
- The sentence 'specific to the named guideline' needs C2 and C2g together. Its probability is at most the smaller of the two single powers. It was not simulated: the dependence between the two contrasts is unknown.
- The true differences, discordance rates, variance shares and answer-class shares are design values, not estimates. No value of this session is known.
- The A/A model has one set of answer-class shares and independent changes. With few changed answers the intervals are discrete, so the failure rates depend on the shares; repeat noise that is shared inside an item or a guideline was not simulated.
- The latent model is one choice among many.
- Model outputs, the grader and missing answers play no part in this simulation.
