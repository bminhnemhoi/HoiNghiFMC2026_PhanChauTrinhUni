An AI agent (Claude Fable 5.2, reviewer "simulation") wrote this report on 24 and 25 December 2026; no person has checked it.

# Cue session, final check: do the simulated error rates describe the rule, and is there a null the grid missed?

Read-only review. I changed no file of the repository; this report is the one file I created. No request went to a model or to an outside service. No blinded answer file was opened. Every number below that is not quoted from `results/cue/design_sim.json` is from my own runs; these are reviewer's checks outside the registered analysis (exploratory), not results of the study, and none was written to the registry.

Files reviewed (first 16 hex digits of SHA-256 at the end of my session): `scripts/analysis/cuespec_design_sim.py` 85abee06e3591a4c, `results/cue/design_sim.json` db9738bb500407cf, `review/method_upgrade_2026-12-23/cue_design_sim.md` 7f761d69f187fcbb, `review/method_upgrade_2026-12-23/cue_session_spec.md` 5176fe2cae5ec200, `experiments/cue/plan_v1.md` 82b7a404714c2c08, `src/vnsoc/analysis/cuespec.py` 974cf0dee1eb56ea, `configs/cuespec.yaml` da45d17b6526074a.

## Short answer

1. The printed rates describe the rule that will be used. The simulation counts `rejects` of `vnsoc.analysis.cuespec.estimate`, the function the driver reaches through `analyse` and `contrast`, with the registered 10,000 resamples and seed. My own data generator reproduced three scenarios of the JSON within Monte Carlo error (section 2).
2. The grid misses nulls where both rules fail. With a true difference of exactly 0 for every pair, and dependence inside a guideline that acts on one direction only, the configured three-condition rule rejected in 0.042 to 0.160 of runs and the two-condition rule in 0.035 to 0.191 (section 3, findings S1 and S2). Inside the script's own model, a third split of unequal effects gave 0.031 for the three-condition rule (finding S3).
3. Sixteen of the 24 size scenarios could not have shown a failure of either rule (section 1). The count "24 of 24" rests on eight scenarios of two designs.
4. The A/A control is simulated as the driver applies it. It can fail, it does not fail by construction, and it passes without information when no answer differs (section 4). No finding.
5. Every simulated number in the three texts equals the JSON (2,360 comparisons, none different). Run counts and the Monte Carlo limit are stated. One footnote is false for the configured rule (finding S4), and one sentence states a guarantee that does not hold (finding S1).

## 1. Which null, and where the grid sits

What the texts say:
- Two-condition rule. Spec 7.1 (line 122): "The two-condition rule keeps the one-sided error at 0.025 when the true difference is 0 in every guideline". Spec 12.1 (line 376) and plan 5.2 (line 113) carry the same sentence for option A2 and add that it is "not shown to keep it when only the item-weighted mean is 0 or below". So the stated null is the point null "true difference 0 in every guideline".
- Three-condition rule (configured). No sentence of spec section 7 or of the plan names its null. What is there: the estimand `est` (item-weighted mean, models weighted equally), "The test is one-sided", the heading "Size (item-weighted true difference 0)", and the reason of the recommendation in spec 12.1 (line 393), that the error rate "should not rest on the assumption that every guideline has the same true difference". I read the intended null as: item-weighted mean difference at or below 0, guidelines free to differ. The dependence under which the level should hold is not stated anywhere.

Where the 24 size scenarios sit:
- In the mean, all 24 are on the boundary. `delta` is 0.0 in the 16 scenarios with equal effects, and the `het` sets are built to an item-weighted mean of exactly 0 (my own construction gives 2.5e-17). The largest absolute mean estimate over the 24 scenarios in the JSON is 0.0027. No scenario is strictly inside the null, which is right for a one-sided test.
- In the other directions the grid is narrow. In the 16 scenarios with equal effects, every pair has P(+1) = P(-1) and the latent value is normal, so the generator is unchanged when the signs of all pairs of one guideline are flipped. In the 8 `plain` ones the guidelines are also independent. Condition 1 (the sign-flip test) then has a level of at most 0.025 by the randomisation argument, and both rules reject only where condition 1 rejects. These 8 scenarios could not have come out above 0.025 for either rule, whatever the code of conditions 2 and 3 did. The 8 `nested` ones differ only through the 9 families that hold items of two guidelines. The sign-flip column of the JSON agrees: 0.0200 to 0.0283 in `plain`, 0.0210 to 0.0323 in `nested`.
- The eight scenarios that can show a failure are two designs (`het1`, `het5`), one discordance (0.20), symmetric normal dependence, guideline share at most 0.3.

So the grid visits the boundary of the mean, but for two thirds of its scenarios the pass was known beforehand. The texts do say "it is not a proof for other nulls"; they do not say that 16 of the 24 scenarios carry no evidence.

## 2. Independent replication of three scenarios

My generator (scratch file `mysim.py`, own code): cluster structure read from the atom ids of `experiments/cue/inputs/requests_v1.jsonl` and the fields `guideline` and `conflict_family` of `data/frozen/atoms_v1.jsonl`; one standard normal latent value per pair, `u = Phi(z)`, `d = +1 if u > 1 - (disc + delta)/2, -1 if u < (disc - delta)/2`. Structure: 242 items, 191 families, 23 guidelines with [49, 24, 21, 17, 16, 15, 15, 14, 12, 12, 8, 7, 5, 5, 4, 4, 4, 3, 3, 1, 1, 1, 1] items, 9 families in more than one guideline; equal to `structure` of the JSON. The rule is `cuespec.estimate(..., test=True, require_gl=True)`; the two-condition decision is read from its `rule_parts` (equal to `estimate(require_gl=False)['rejects']` in 20 of 20 runs). Sign-flip P by my own exact count (equal to `confirmatory.sign_flip_exact` in 36 small cases and one case with K = 20). Bootstrap weights drawn once per cluster count and reused (equal to the uncached call in 3 of 3 runs at each B). B = 10,000 in every run of this report: the budget allowed it, so nothing was reduced except the number of runs. Seed of run r: `numpy.random.SeedSequence([seed0, zlib.crc32(name), r])`, `seed0` = 11 here.

| Scenario of the JSON | JSON: two-condition (SE), three-condition (SE), runs | Mine: two-condition (SE), three-condition (SE), runs | Difference in SE of the difference |
| --- | --- | --- | --- |
| `size.plain.d20.gl00` (plain null) | 0.0077 (0.0016), 0.0057 (0.0014), 3000 | 0.0080 (0.0014), 0.0057 (0.0012), 4000 | 0.1, 0.0 |
| `size.het5.d20.gl03` (largest two-condition rate) | 0.1990 (0.0073), 0.0173 (0.0024), 3000 | 0.1903 (0.0062), 0.0138 (0.0018), 4000 | -0.9, -1.2 |
| `power.plain.d20.gl01.e08` | 0.579 (0.016), 0.433 (0.016), 1000 | 0.589 (0.011), 0.430 (0.011), 2000 | 0.5, -0.2 |

All six rates agree within two standard errors of the difference. Parts, mine against the JSON: sign-flip 0.030 / 0.024, 0.432 / 0.441, 0.607 / 0.599; family interval 0.024 / 0.024, 0.216 / 0.221, 0.901 / 0.897; guideline interval 0.027 / 0.023, 0.014 / 0.019, 0.569 / 0.576.

## 3. Nulls the grid does not hold

Every scenario below has an item-weighted, model-equal true difference of exactly 0. B = 10,000, real structure, rule as in section 2. `SE` = Monte Carlo standard error of the rate shown. Standard error of a true rate of 0.025: 0.0040 at 1,500 runs, 0.0025 at 4,000, 0.0016 at 10,000.

### 3.1 Screen (seed0 = 21, 1,500 runs each)

Latent-normal scenarios, parameters as in the script (`sg` guideline share, `sf` family share, `si` item share; `hetK(x)` = the K largest guidelines at -x, all others at the positive value that makes the mean 0):

| Name | Definition | Two-condition (SE) | Three-condition (SE) |
| --- | --- | --- | --- |
| `rev1.d20.gl00` | largest guideline at +0.15, all others negative, disc 0.20 | 0.0000 (0.0000) | 0.0000 (0.0000) |
| `rev1.d20.gl03` | the same, sg 0.3 | 0.0040 (0.0016) | 0.0013 (0.0009) |
| `few.d02.gl00` | delta 0, disc 0.02 (about 14 non-zero pairs) | 0.0080 (0.0023) | 0.0067 (0.0021) |
| `few.d02.nested.gl03` | delta 0, disc 0.02, sg 0.3, sf 0.1, si 0.3 | 0.0107 (0.0027) | 0.0060 (0.0020) |
| `few.d04.het5.gl03` | het5(0.03), disc 0.04, sg 0.3 | 0.0987 (0.0077) | 0.0167 (0.0033) |
| `fam08.d20` | delta 0, disc 0.20, sf 0.8 | 0.0100 (0.0026) | 0.0080 (0.0023) |
| `fam08.het5.d20` | het5(0.15), disc 0.20, sf 0.8 | 0.0187 (0.0035) | 0.0000 (0.0000) |
| `fam06.gl03.het5.d20` | het5(0.15), disc 0.20, sf 0.6, sg 0.3 | 0.1327 (0.0088) | 0.0220 (0.0038) |
| `models.d20` | model differences +0.10, -0.05, -0.05, disc 0.20 | 0.0080 (0.0023) | 0.0020 (0.0012) |
| `models.item06.d20` | the same, si 0.6 | 0.0080 (0.0023) | 0.0053 (0.0019) |
| `models.het5one.gl03.d20` | het5(0.18) in the first model only, 0 in the two others, sg 0.3 | 0.0753 (0.0068) | 0.0173 (0.0034) |
| `het5.d20.gl05` / `gl07` / `gl09` | het5(0.15), disc 0.20, sg 0.5 / 0.7 / 0.9 | 0.1947 / 0.2060 / 0.1920 | 0.0193 (0.0036) / 0.0267 (0.0042) / 0.0193 (0.0036) |
| `het1.d20.gl05` / `gl07` | het1(0.10), disc 0.20, sg 0.5 / 0.7 | 0.0393 / 0.0573 | 0.0087 (0.0024) / 0.0187 (0.0035) |
| `het2.d20.gl03` / `gl06` | het2(0.20), disc 0.20 | 0.1307 / 0.1140 | 0.0040 (0.0016) / 0.0087 (0.0024) |
| `het3.d40.gl03` / `gl06` | het3(0.30), disc 0.40 | 0.1507 / 0.1367 | 0.0120 (0.0028) / 0.0220 (0.0038) |
| `het5.item06.gl03.d20` | het5(0.15), disc 0.20, sg 0.3, si 0.6 | 0.1393 (0.0089) | 0.0147 (0.0031) |
| `het10.d20.gl03` / `gl06` | het10(0.04): 10 largest guidelines (195 items) at -0.04, the 13 others (47 items) at +0.166; disc 0.20 | 0.1647 / 0.1593 | 0.0300 (0.0044) / 0.0273 (0.0042) |

Scenarios outside the latent-normal model:

| Name | Definition | Two-condition (SE) | Three-condition (SE) |
| --- | --- | --- | --- |
| `asym.p10.s3` / `s6` / `s9` | direction-specific guideline dependence, p 0.10, share 0.3 / 0.6 / 0.9 (below) | 0.0407 / 0.0653 / 0.0993 | 0.0240 (0.0040) / 0.0447 (0.0053) / 0.0653 (0.0064) |
| `asym.p05.s3` / `s6` / `s9` | the same, p 0.05 | 0.0313 / 0.0960 / 0.1880 | 0.0200 (0.0036) / 0.0760 (0.0068) / 0.1627 (0.0095) |
| `asymfam.p10.s9` | the same with the shared component inside the family, not the guideline | 0.0120 (0.0028) | 0.0093 (0.0025) |
| `mix.pi10.neg18.d20` | each guideline independently at -0.18 with probability 0.10, else at +0.02; pairs independent given that; disc 0.20 | 0.0167 (0.0033) | 0.0140 (0.0030) |
| `mix.pi20.neg16.d20` | each guideline at -0.16 with probability 0.20, else at +0.04 | 0.0187 (0.0035) | 0.0127 (0.0029) |

The examples named in my task (one large positive guideline, very few discordant pairs, strong family dependence, effects that differ between models) gave no rate above 0.025 for the three-condition rule. A screen of 1,500 runs can miss a true rate of about 0.03.

### 3.2 Confirmation with fresh seeds (seed0 = 31)

| Name | Runs | Two-condition (SE) | Three-condition (SE) | Three-condition minus 0.025, in SE | Sign-flip / family / guideline part alone |
| --- | --- | --- | --- | --- | --- |
| `asym.p10.s3` | 4,000 | 0.0348 (0.0029) | 0.0187 (0.0021) | -3.0 | 0.044 / 0.191 / 0.067 |
| `asym.p10.s6` | 4,000 | 0.0648 (0.0039) | 0.0423 (0.0032) | +5.4 | 0.073 / 0.271 / 0.103 |
| `asym.p10.s9` | 4,000 | 0.0932 (0.0046) | 0.0675 (0.0040) | +10.7 | 0.100 / 0.334 / 0.139 |
| `asym.p05.s6` | 4,000 | 0.0912 (0.0046) | 0.0700 (0.0040) | +11.2 | 0.099 / 0.280 / 0.137 |
| `asym.p05.s9` | 4,000 | 0.1905 (0.0062) | 0.1598 (0.0058) | +23.3 | 0.197 / 0.405 / 0.252 |
| `het10.d20.gl03` | 10,000 | 0.1717 (0.0038) | 0.0312 (0.0017) | +3.6 | 0.284 / 0.235 / 0.033 |
| `het5.d20.gl07` | 6,000 | 0.2143 (0.0053) | 0.0252 (0.0020) | +0.1 | 0.275 / 0.309 / 0.027 |

Above 0.025 by more than two standard errors, three-condition rule: `asym.p10.s6`, `asym.p10.s9`, `asym.p05.s6`, `asym.p05.s9`, `het10.d20.gl03`. Two-condition rule: all seven rows. The same runs decided a second time with the registered functions untouched (no cache, `confirmatory.sign_flip_exact`) gave equal decisions, P values, estimates and lower limits in 40 of 40 (`asym.p05.s9`), 30 of 30 (`asym.p10.s6`) and 25 of 25 (`het10.d20.gl03`) runs.

### 3.3 Exact definition of the `asym` scenarios

Per pair, two independent standard normal latent values. `z_up` is independent between pairs. `z_down = sqrt(s) * (one standard normal value per guideline) + sqrt(1 - s) * (one standard normal value per pair)`. With `t = Phi^-1(p)`: `up = z_up > -t`, `down = z_down < t`, `d = up - down`. Then P(up) = P(down) = p for every pair, P(d = +1) = P(d = -1) = p(1 - p), and the true difference is 0 for every pair, so also in every guideline and in the item-weighted mean. Only the dependence is one-sided: the pairs that move against the cue share a guideline component, the pairs that move with it do not. Discordance: 0.18 at p = 0.10, 0.095 at p = 0.05. The code that ran (pairs in model-major order; `gcode` = guideline index per item, `item` = item index per pair):

```python
def asym_draw(rng, gcode, item, n_guidelines, p, s):
    from scipy.special import ndtri
    t = float(ndtri(p))
    up = rng.standard_normal(len(item)) > -t
    zd = (s ** 0.5) * rng.standard_normal(n_guidelines)[gcode][item] + ((1 - s) ** 0.5) * rng.standard_normal(len(item))
    return up.astype(float) - (zd < t).astype(float)
# rng of run r: numpy.random.Generator(numpy.random.PCG64(numpy.random.SeedSequence([seed0, zlib.crc32(name.encode()), r])))
# decision: vnsoc.analysis.cuespec.estimate(model, y, family, guideline, test=True, n_boot=10000, require_gl=True)
```

`het10.d20.gl03` in the script's own terms: `cuespec.sim_draw(rng, S, delta=cuespec.sim_het_delta(S, n_largest=10, neg=0.04), disc=0.20, share_gl=0.3)`. I ran it with my generator, which reproduced `size.het5.d20.gl03` (section 2); I did not run it with the script's generator.

Why the rule fails there. With one-sided dependence the guideline means have mean 0 but are skewed: most guidelines are slightly positive, a few are strongly negative in some runs. In runs where no large guideline is hit, the sign-flip test sees mostly positive guidelines, and both intervals are short. A test over 23 clusters cannot keep its level for every distribution with mean 0, so this is a limit to state before filing, not a bug to code away. Whether such dependence is plausible for `cued(PC) - cued(A0)`, `cued(PC) - cued(PX)` or `cued(PC) - cued(GI)` cannot be checked without answers. One reading: a registered foreign label that misleads the models for the items of one guideline, while the cue helps single items elsewhere.

## 4. The A/A control

- Same function, same unit, same level. The driver calls `cs.analyse(..., aa_level=dc["aa_level"])` (`scripts/analysis/cuespec.py` lines 670 to 676); `analyse` calls `aa_control(d, level=aa_level)`; the simulation calls `cs.aa_control(d, n_boot, level=lv)` for both levels of `AA_LEVELS`. I ran `cs.analyse(decide=False)` on three synthetic complete frames (9 cells, 6,534 rows, n_boot 2000) and `cs.aa_control` at the configured level on their A0 and A0b rows: level 0.9875 in both, the four intervals equal, 191 family clusters, `sequence.aa_passed` equal to `aa.passed`.
- Replication with my own frame builder and generator, q = 0.05, 300 sessions: fails at 0.95 in 0.147 (SE 0.020), at 0.9875 in 0.030 (SE 0.010). JSON: 0.162 (0.012) and 0.032 (0.006). Agreement within Monte Carlo error.
- No pair differs (temperature 0 and an engine that repeats itself): all four intervals are the point 0 (method `t_degenerate`) and the control passes at both levels. It cannot fail in that state, and it then says only that the engine repeated itself. The earlier report `cue_sim_and_plan_report.md` (section 6, point 6) lists this; `smoke_t4_result.md` measured that repeats are not always identical (2 of 15 immediate repeats, 2 of 60 reordered repeats gave another text), so the state "no pair differs" is not expected.
- Few pairs differ. k pairs changed in one direction (A0 `moh`, A0b no value), one pair in each of k different families: the control passes for k = 1 to 3 at 0.95 and fails from k = 4; at 0.9875 it passes for k = 1 to 6 and fails from k = 7. If the directions of k changes were fair coins, k changes in one direction have probability 2 x 0.5^k: 0.125 at k = 4, 0.016 at k = 7. Random sessions with q = 0.005 (mean 2.6 changed pairs of 726; 21 of 300 sessions with none): fails at 0.95 in 0.017 (SE 0.007), at 0.9875 in 0.003 (SE 0.003).
- All 18 pairs of the largest family changed in one direction: passes at both levels (one cluster; interval at 0.95 from -0.136 to +0.024). 12 pairs one way and 12 the other way: passes.

The control can fail and does not fail by construction. I have no finding on it beyond the open decision B.

## 5. The texts

- `scripts/analysis/cuespec_design_sim.py --check-fill` on the spec and the plan: exit 0; spec 11 blocks, plan 8 blocks, none different.
- My own reading of the JSON (scratch file `numcheck.py`, no function of the script): every cell of the 24 size rows, 48 power rows and 3 A/A rows in `cue_design_sim.md`, in the spec and in the plan (75 rows per file); the run counts, standard errors and the limit; the counts "18 of 24", "24 of 24", "42 of 48", "6 of 48"; the six rates above the limit; both largest rates with their standard errors; the power ranges; the largest and median difference and "3 of 42"; the six A/A rates of both levels; "75 runs". Also inside the JSON: every rate is a multiple of 1/runs, every standard error equals sqrt(r(1 - r)/n), every limit equals 0.025 + 2 sqrt(0.025 x 0.975 / n), every `within_limit` flag follows from its rate, three-condition <= two-condition <= each of its parts. 2,360 comparisons, 0 different.
- Run counts (3000, 1000, 1000), B (10000), the standard errors and the limit (0.0307) are stated in all three texts.
- Proof wording: every "at or below the limit" sentence ends with "it is not a proof for other nulls"; plan section 11 and the "Reading and limits" section say the same. Two statements go further than the simulation supports: the "keeps" sentence (finding S1) and footnote (a) of the power table (finding S4).

## Findings

### S1. blocker. The sentence "The rule keeps the one-sided error at 0.025 when the true difference is 0 in every guideline" is false as worded

- Where: `experiments/cue/plan_v1.md` line 113 (section 5.2, option A2: the sentence "is part of this plan and of the limitations of the paper" if the author chooses A2); `review/method_upgrade_2026-12-23/cue_session_spec.md` line 122 (section 7.1, stated without condition) and line 376 (section 12.1). The sentence was proposed in `cue_analysis_verify.md` A.1, fix (a).
- Claim: a true difference of 0 in every guideline is not enough for the two-condition rule. Condition 1 needs guideline means that are symmetric about zero and independent between guidelines; the same paragraph of the spec says so three sentences earlier ("Condition 1 tests that the guideline means are symmetric about zero"). In a null where every pair has a true difference of exactly 0, the two-condition rule rejects far above 0.025.
- Evidence: section 3.2. `asym.p10.s3` 0.0348 (SE 0.0029), `asym.p10.s6` 0.0648 (0.0039), `asym.p10.s9` 0.0932 (0.0046), `asym.p05.s6` 0.0912 (0.0046), `asym.p05.s9` 0.1905 (0.0062); 4,000 runs each, B = 10,000, fresh seeds after a screen that gave 0.0407, 0.0653, 0.0993, 0.0960, 0.1880. The 16 scenarios of the grid with equal effects cannot contradict the sentence: their generator is symmetric under a change of sign (section 1).
- Rating reason: a statement of a guarantee in the plan text that a defined null contradicts. It is inside option A2, which is not the configured option, and the cure is a change of words; I rate it by the rule "a false statement in the plan text".
- Proposed fix: in the three places write the condition that the test has: "The rule keeps the one-sided error at 0.025 when the guideline means are symmetric about zero and independent between guidelines. A true difference of 0 in every guideline is not enough." Then the existing second sentence. If a rate is printed beside it, it must come from `results/cue/design_sim.json` after the scenarios of S2 are added to the script, not from this report.

### S2. major. The configured three-condition rule is above 0.025 in a null the grid does not hold, and the texts do not name the assumption the "24 of 24" rests on

- Where: `scripts/analysis/cuespec_design_sim.py` lines 81 to 90 and 110 to 134 (the grid; one latent value per pair, so every shared component acts on both directions alike); the block `size_summary` in plan section 9, spec 7.2 and 12.1, and `cue_design_sim.md` ("at or below the limit in 24 of 24 size scenarios"); spec line 393 (the reason of recommendation A1).
- Claim: with a true difference of 0 for every pair and guideline dependence on one direction only, the three-condition rule rejects in 0.042 to 0.160 of runs at shares 0.6 and 0.9; at share 0.3 it stays below 0.025 while the two-condition rule does not. Sixteen of the 24 size scenarios could not have shown this or any other failure (section 1). The plan states no null and no dependence assumption for the configured rule.
- Evidence: section 3.2. Three-condition rule: `asym.p10.s6` 0.0423 (SE 0.0032), `asym.p10.s9` 0.0675 (0.0040), `asym.p05.s6` 0.0700 (0.0040), `asym.p05.s9` 0.1598 (0.0058); `asym.p10.s3` 0.0187 (0.0021). Guideline interval alone 0.067 to 0.252. Definition in section 3.3. The registered functions untouched gave the same decisions in 70 of 70 runs.
- Proposed fix: (1) add this set to the script, appended after the 72 scenarios so that their seeds stay; it needs a second latent value, so a draw function beside `cuespec.sim_draw`. (2) After the rerun and `--fill`, state in plan 5.2 for both options, in plan section 11 and in the limitations of the paper that the level of the rule is shown only for dependence that acts on both directions alike, with the simulated rates. (3) Say in the `size` text that the scenarios with equal effects are symmetric by construction. Whether a level under that assumption is acceptable is the author's decision; it bears on decision A, because condition 3 does not remove this limit.

### S3. minor. Inside the script's own model, a third split of unequal effects puts the three-condition rule above the limit

- Where: `scripts/analysis/cuespec_design_sim.py` line 89 (`HET` holds two designs); the sentence "at or below the limit in 24 of 24 size scenarios" in the three texts.
- Claim: `het10` (the 10 largest guidelines, 195 items, at -0.04; the 13 others, 47 items, at +0.166; discordance 0.20; guideline share 0.3, a value of the grid) gives a three-condition rate of about 0.031. The excess is small, but it is above 0.025 by 3.6 standard errors and above the script's own limit for that number of runs (0.0281).
- Evidence: section 3.2: 0.0312 (SE 0.0017), 10,000 runs, fresh seeds; screen 0.0300 (0.0044) at share 0.3 and 0.0273 (0.0042) at share 0.6. Guideline interval alone 0.033, sign-flip part 0.284, family part 0.235. My generator, not the script's.
- Proposed fix: append `het10` (`n_largest` 10, `neg` 0.04) at guideline shares 0.1 to 0.3 after the existing scenarios, rerun, `--fill`. The script's `size_lines` then prints the scenario as above the limit by itself if it is.

### S4. minor. Footnote (a) of the power table is false for the configured rule

- Where: `scripts/analysis/cuespec_design_sim.py` lines 319, 412 and 744 to 746; plan line 324; spec line 248; `cue_design_sim.md` line 161.
- Claim: the footnote says that in the six scenarios with difference = discordance "the power is 1 by construction" and that "They carry no information about the rule". The table above it shows the three-condition rule at 0.999, 0.995 and 0.971 in three of the six. The flag is computed from the scenario, not per rule, so these three rows are also left out of the range, the median and "no difference in 3 of 42" of the three-condition rule.
- Evidence: JSON, `rule_two` / `rule_three` / `guideline_interval`: `power.plain.d10.gl01.e10` 1.000 / 0.999 / 0.999; `power.plain.d10.gl02.e10` 1.000 / 0.995 / 0.995; `power.plain.d10.gl03.e10` 1.000 / 0.971 / 0.971; all three flagged `power_one_by_construction: true`. The test at `tests/test_cuespec_analysis.py` line 2296 checks only `power.plain.d10.gl00.e10`, where both are 1.0.
- What it means: under the configured rule a contrast in which no pair moves against the cue can still fail, because the guideline interval can include zero when the positive pairs sit in few guidelines. The author should know this before decision A.
- Proposed fix: compute the flag per rule (rate equal to 1 by construction only for the two-condition rule), keep these rows in the summary of the three-condition rule, and reword the footnote: "every non-zero pair is +1; the two-condition rule rejected in every run; the three-condition rule did not (see its column)".

## Not checked

- 69 of the 72 contrast scenarios and two of the three A/A scenarios of the JSON were not replicated. The script's simulation was not run again; `--refresh`, `--fill` and `--put` were not run.
- Nulls with a negative item-weighted mean; the mirror of `asym` (the pairs that move with the cue share the component); components shared between guidelines or by all pairs of a model. The last is outside the claim of the session (three fixed models).
- `het10` with the script's generator; shares between 0.3 and 0.6 for `asym`; other discordance rates.
- The sequence as a whole (C1, then C2 and C2g) under a null; only single contrasts were simulated, as in the script.
- Whether one-sided dependence occurs in the real contrasts: no answer of the session exists.
- `tests/test_cuespec_analysis.py` was not run; the registry (`results/numbers.json`, keys `cue.design.*`) was not read.
- The screen of section 3.1 has 1,500 runs per scenario: a true three-condition rate of about 0.03 can have passed unnoticed there.

## Compute and state of the repository

About 24 minutes of wall time with at most 2 worker processes (replication 103 s, screen 457 s, confirmation 591 s, A/A 199 s, small checks about 110 s). Scratch folder with every script and log: `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cuefinal\simulation\` (`mysim.py`, `scen.py`, `run.py`, `aa_check.py`, `driver_path.py`, `numcheck.py`, `untouched.py`, `*.log`, `*.json`); it is a temporary folder.

During my session the files of the unit became staged in the git index (`git status` showed ` M` at the start and `M ` at the end). I ran no `git add`, `commit`, `stash`, `checkout` or `reset`; another process did this. The modification times of the files I reviewed are all earlier than my first command.
