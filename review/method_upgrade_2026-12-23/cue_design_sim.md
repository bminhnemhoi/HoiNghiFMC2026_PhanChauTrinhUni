# Cue session: design simulation of the decision rule

> **Outdated, do not quote (24 December 2026).** This run covers the two-condition rule and does not combine unequal guideline effects with dependence inside a guideline. In that case an independent check found rejection rates of 0.05 to 0.21 at nominal 0.025 (`cue_analysis_verify.md`, A.1). `configs/cuespec.yaml` now asks for a third condition. The simulation has to be run again for both rules before the plan is filed (D113).

AI-written. Generated 2026-12-23T22:04:28+07:00 by `scripts/analysis/cuespec_design_sim.py`. Structure only: no model output was read and no session exists.

## Command

```
PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/cuespec_design_sim.py --workers 7
```

Run time 2621 s. Numbers: `results/cue/design_sim.json`.

## What was simulated

- Real cluster structure of the H1 set: 242 items, 191 conflict families, 23 guidelines with [49, 24, 21, 17, 16, 15, 15, 14, 12, 12, 8, 7, 5, 5, 4, 4, 4, 3, 3, 1, 1, 1, 1] items; 9 families hold items of more than one guideline. 3 models, so 726 paired differences per contrast.
- One contrast per replicate: d in {-1, 0, +1} per (model, item). P(d != 0) is the discordance rate. P(d = +1) - P(d = -1) is the true difference.
- Dependence: one standard normal latent value per pair with two thresholds. `share_gl` is the share of its variance that all pairs of a guideline have in common. Set `plain`: nothing else is shared. Set `nested`: also a family share of 0.1 and an item share of 0.3 (the three models answer one item alike).
- The rule, as in the analysis code (`vnsoc.analysis.cuespec.estimate`): rejects = (exact sign-flip P over guideline clusters < 0.025) and (lower limit of the registered conservative family-cluster interval > 0). Interval: `confirmatory.cluster_interval`, B = 10000, seed 20261001, as registered.
- Two shortcuts for speed, neither changes a number. The sign-flip P is counted by a meet-in-the-middle method that gives the value of `confirmatory.sign_flip_exact`. The bootstrap weight matrix of `cluster_interval` depends only on the seed, the number of clusters and B, so it is drawn once and reused. Check: 132 replicates (the first of every scenario) were computed a second time with the registered functions untouched; estimate, both interval limits and P were equal bit for bit in all of them.
- Seeds: base_seed + 100000 * scenario index + replicate, base seed 20261223.

## Size

Rejection rates at a true difference of 0. `Limit` = 0.025 + 2 Monte Carlo standard errors of a true rate of 0.025. `Holds size` = the rate of the rule is at or below the limit.

### Every guideline has a true difference of 0

| Set | Discordance | share_gl | Replicates | Rule | Sign-flip part alone | Family-interval part alone | Guideline interval alone | Limit | Holds size |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plain | 0.10 | 0.0 | 5000 | 0.0068 | 0.0234 | 0.0208 | 0.0204 | 0.0294 | yes |
| plain | 0.10 | 0.1 | 5000 | 0.0210 | 0.0278 | 0.1418 | 0.0300 | 0.0294 | yes |
| plain | 0.10 | 0.2 | 5000 | 0.0160 | 0.0210 | 0.1860 | 0.0256 | 0.0294 | yes |
| plain | 0.10 | 0.3 | 5000 | 0.0218 | 0.0242 | 0.2122 | 0.0228 | 0.0294 | yes |
| plain | 0.20 | 0.0 | 5000 | 0.0078 | 0.0240 | 0.0246 | 0.0244 | 0.0294 | yes |
| plain | 0.20 | 0.1 | 5000 | 0.0180 | 0.0248 | 0.1610 | 0.0262 | 0.0294 | yes |
| plain | 0.20 | 0.2 | 5000 | 0.0244 | 0.0278 | 0.2198 | 0.0282 | 0.0294 | yes |
| plain | 0.20 | 0.3 | 5000 | 0.0230 | 0.0252 | 0.2324 | 0.0254 | 0.0294 | yes |
| nested | 0.10 | 0.0 | 5000 | 0.0090 | 0.0286 | 0.0262 | 0.0260 | 0.0294 | yes |
| nested | 0.10 | 0.1 | 5000 | 0.0192 | 0.0286 | 0.1112 | 0.0328 | 0.0294 | yes |
| nested | 0.10 | 0.2 | 5000 | 0.0176 | 0.0230 | 0.1450 | 0.0254 | 0.0294 | yes |
| nested | 0.10 | 0.3 | 5000 | 0.0214 | 0.0236 | 0.1776 | 0.0250 | 0.0294 | yes |
| nested | 0.20 | 0.0 | 5000 | 0.0064 | 0.0252 | 0.0250 | 0.0260 | 0.0294 | yes |
| nested | 0.20 | 0.1 | 5000 | 0.0146 | 0.0226 | 0.1274 | 0.0286 | 0.0294 | yes |
| nested | 0.20 | 0.2 | 5000 | 0.0178 | 0.0230 | 0.1682 | 0.0236 | 0.0294 | yes |
| nested | 0.20 | 0.3 | 5000 | 0.0220 | 0.0242 | 0.2006 | 0.0258 | 0.0294 | yes |

**The rule held its size when every guideline has a true difference of 0: 16 of 16 scenarios at or below the limit.** Largest rejection rate of the rule: 0.0244 (nominal 0.025).

The family-interval part alone was above the limit in 12 of 16 of these scenarios (largest rate 0.2324). It does not protect against dependence at the guideline level; the sign-flip part does.

### Unequal guideline effects, item-weighted difference 0

The estimand of a contrast is the item-weighted mean difference. Here it is exactly 0, but the guidelines differ: the largest guidelines have a negative difference and all the others a positive one (pairs independent, discordance 0.20). The sign-flip statistic weights the guidelines equally, so it sees mostly positive guidelines.

- `het1`: the 1 largest guideline(s) at -0.10, the others at the positive value that makes the item-weighted mean 0.
- `het5`: the 5 largest guideline(s) at -0.15, the others at the positive value that makes the item-weighted mean 0.

| Set | Discordance | share_gl | Replicates | Rule | Sign-flip part alone | Family-interval part alone | Guideline interval alone | Limit | Holds size |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| het1 | 0.20 | 0.0 | 5000 | 0.0126 | 0.0984 | 0.0222 | 0.0028 | 0.0294 | yes |
| het5 | 0.20 | 0.0 | 5000 | 0.0076 | 0.7996 | 0.0076 | 0.0000 | 0.0294 | yes |

**The rule held its size under unequal guideline effects: 2 of 2 scenarios at or below the limit.** Largest rejection rate of the rule: 0.0126 (nominal 0.025).

In such a case the sign-flip part gives little protection, and the rejection rate of the rule can rise to that of the family-interval part alone.

## Power

Rejection rates of the rule and of its two parts.

| Set | Discordance | share_gl | True difference | Replicates | Rule | Sign-flip part alone | Family-interval part alone | Guideline interval alone |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plain | 0.10 | 0.0 | 0.03 | 2000 | 0.351 | 0.390 | 0.708 | 0.622 |
| plain | 0.10 | 0.0 | 0.05 | 2000 | 0.748 | 0.749 | 0.992 | 0.981 |
| plain | 0.10 | 0.0 | 0.08 | 2000 | 0.982 | 0.982 | 1.000 | 1.000 |
| plain | 0.10 | 0.0 | 0.10 | 2000 | 1.000 | 1.000 | 1.000 | 1.000 |
| plain | 0.10 | 0.1 | 0.03 | 2000 | 0.237 | 0.260 | 0.596 | 0.248 |
| plain | 0.10 | 0.1 | 0.05 | 2000 | 0.570 | 0.586 | 0.892 | 0.594 |
| plain | 0.10 | 0.1 | 0.08 | 2000 | 0.953 | 0.953 | 1.000 | 0.967 |
| plain | 0.10 | 0.1 | 0.10 | 2000 | 1.000 | 1.000 | 1.000 | 0.999 |
| plain | 0.10 | 0.2 | 0.03 | 2000 | 0.191 | 0.204 | 0.570 | 0.187 |
| plain | 0.10 | 0.2 | 0.05 | 2000 | 0.469 | 0.485 | 0.820 | 0.409 |
| plain | 0.10 | 0.2 | 0.08 | 2000 | 0.912 | 0.915 | 0.992 | 0.849 |
| plain | 0.10 | 0.2 | 0.10 | 2000 | 1.000 | 1.000 | 1.000 | 0.997 |
| plain | 0.10 | 0.3 | 0.03 | 2000 | 0.154 | 0.166 | 0.547 | 0.136 |
| plain | 0.10 | 0.3 | 0.05 | 2000 | 0.370 | 0.382 | 0.791 | 0.295 |
| plain | 0.10 | 0.3 | 0.08 | 2000 | 0.867 | 0.871 | 0.981 | 0.732 |
| plain | 0.10 | 0.3 | 0.10 | 2000 | 1.000 | 1.000 | 1.000 | 0.969 |
| plain | 0.20 | 0.0 | 0.03 | 2000 | 0.157 | 0.206 | 0.430 | 0.357 |
| plain | 0.20 | 0.0 | 0.05 | 2000 | 0.419 | 0.433 | 0.838 | 0.770 |
| plain | 0.20 | 0.0 | 0.08 | 2000 | 0.803 | 0.803 | 0.999 | 0.992 |
| plain | 0.20 | 0.0 | 0.10 | 2000 | 0.926 | 0.926 | 1.000 | 1.000 |
| plain | 0.20 | 0.1 | 0.03 | 2000 | 0.107 | 0.127 | 0.438 | 0.126 |
| plain | 0.20 | 0.1 | 0.05 | 2000 | 0.245 | 0.271 | 0.653 | 0.269 |
| plain | 0.20 | 0.1 | 0.08 | 2000 | 0.581 | 0.597 | 0.898 | 0.582 |
| plain | 0.20 | 0.1 | 0.10 | 2000 | 0.810 | 0.825 | 0.969 | 0.771 |
| plain | 0.20 | 0.2 | 0.03 | 2000 | 0.092 | 0.104 | 0.445 | 0.095 |
| plain | 0.20 | 0.2 | 0.05 | 2000 | 0.203 | 0.216 | 0.592 | 0.195 |
| plain | 0.20 | 0.2 | 0.08 | 2000 | 0.458 | 0.474 | 0.816 | 0.389 |
| plain | 0.20 | 0.2 | 0.10 | 2000 | 0.648 | 0.663 | 0.915 | 0.549 |
| plain | 0.20 | 0.3 | 0.03 | 2000 | 0.085 | 0.092 | 0.435 | 0.079 |
| plain | 0.20 | 0.3 | 0.05 | 2000 | 0.166 | 0.174 | 0.572 | 0.143 |
| plain | 0.20 | 0.3 | 0.08 | 2000 | 0.372 | 0.394 | 0.783 | 0.306 |
| plain | 0.20 | 0.3 | 0.10 | 2000 | 0.559 | 0.580 | 0.864 | 0.433 |
| nested | 0.10 | 0.0 | 0.03 | 2000 | 0.280 | 0.327 | 0.546 | 0.481 |
| nested | 0.10 | 0.0 | 0.05 | 2000 | 0.657 | 0.666 | 0.954 | 0.907 |
| nested | 0.10 | 0.0 | 0.08 | 2000 | 0.964 | 0.964 | 1.000 | 1.000 |
| nested | 0.10 | 0.0 | 0.10 | 2000 | 1.000 | 1.000 | 1.000 | 1.000 |
| nested | 0.10 | 0.1 | 0.03 | 2000 | 0.186 | 0.216 | 0.498 | 0.225 |
| nested | 0.10 | 0.1 | 0.05 | 2000 | 0.508 | 0.531 | 0.830 | 0.549 |
| nested | 0.10 | 0.1 | 0.08 | 2000 | 0.929 | 0.930 | 0.998 | 0.951 |
| nested | 0.10 | 0.1 | 0.10 | 2000 | 1.000 | 1.000 | 1.000 | 1.000 |
| nested | 0.20 | 0.0 | 0.03 | 2000 | 0.104 | 0.162 | 0.281 | 0.241 |
| nested | 0.20 | 0.0 | 0.05 | 2000 | 0.280 | 0.315 | 0.644 | 0.560 |
| nested | 0.20 | 0.0 | 0.08 | 2000 | 0.644 | 0.651 | 0.971 | 0.939 |
| nested | 0.20 | 0.0 | 0.10 | 2000 | 0.820 | 0.820 | 1.000 | 0.993 |
| nested | 0.20 | 0.1 | 0.03 | 2000 | 0.090 | 0.113 | 0.346 | 0.104 |
| nested | 0.20 | 0.1 | 0.05 | 2000 | 0.205 | 0.229 | 0.581 | 0.263 |
| nested | 0.20 | 0.1 | 0.08 | 2000 | 0.488 | 0.508 | 0.842 | 0.540 |
| nested | 0.20 | 0.1 | 0.10 | 2000 | 0.700 | 0.713 | 0.946 | 0.715 |

### Power of the rule (both parts): no shared component (set plain, share_gl 0)

| Discordance | difference 0.03 | difference 0.05 | difference 0.08 | difference 0.10 |
| --- | --- | --- | --- | --- |
| 0.10 | 0.351 | 0.748 | 0.982 | 1.000 |
| 0.20 | 0.157 | 0.419 | 0.803 | 0.926 |

### Power of the rule (both parts): family and item components and a guideline share of 0.1 (set nested)

| Discordance | difference 0.03 | difference 0.05 | difference 0.08 | difference 0.10 |
| --- | --- | --- | --- | --- |
| 0.10 | 0.186 | 0.508 | 0.929 | 1.000 |
| 0.20 | 0.090 | 0.205 | 0.488 | 0.700 |

## Reading and limits

- The sign-flip statistic is the unweighted sum of the guideline means. A guideline with one item weighs as much as the guideline with 49 items. This costs power: compare the column of the rule with the column of the family-interval part alone.
- The two parts test different things. The sign-flip part tests that the guideline means are symmetric about zero. The family-interval part tests the item-weighted mean. They agree when every guideline has the same true difference; the section on unequal guideline effects shows a case where they do not.
- The sentence 'specific to the named guideline' needs C2 and C2g together. Its probability is at most the smaller of the two single powers in this table. It was not simulated: the dependence between the two contrasts is unknown.
- The true differences, discordance rates and variance shares are a grid, not estimates. No value of this session is known.
- The latent model is one choice among many.
- Model outputs, the grader and missing answers play no part in this simulation.
