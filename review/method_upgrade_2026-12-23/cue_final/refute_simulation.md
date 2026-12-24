An AI agent (Claude Fable 5.2, refuter "refute_simulation") wrote this report on 25 December 2026; no person has checked it.

# Cue session, final check: attempt to refute the four findings of the reviewer "simulation"

Read-only work. I changed no file of the repository; this report is the one file I created. Nothing was sent to a model or to an outside service. No plan record and no approval was created. Every number below that is not quoted from `results/cue/design_sim.json` comes from my own runs in a scratch folder. They are checks of a reviewer's claim (exploratory), not results of the study, and none was written to the registry.

Result: all four findings held when I reproduced them. S1 CONFIRMED (blocker), S2 CONFIRMED (major), S3 CONFIRMED (minor), S4 CONFIRMED (minor). Two of the proposed fixes need a correction (S3: the run count; S2 and S3: a pinned test and the summary code), see each section.

## What I checked and how

- Files, first 16 hex digits of SHA-256 at my session: `scripts/analysis/cuespec_design_sim.py` 85abee06e3591a4c, `results/cue/design_sim.json` db9738bb500407cf, `review/method_upgrade_2026-12-23/cue_design_sim.md` 7f761d69f187fcbb, `review/method_upgrade_2026-12-23/cue_session_spec.md` 5176fe2cae5ec200, `experiments/cue/plan_v1.md` 82b7a404714c2c08, `src/vnsoc/analysis/cuespec.py` 974cf0dee1eb56ea, `configs/cuespec.yaml` da45d17b6526074a. These are the versions the reviewer names.
- I read the code first (`cuespec.estimate`, `sign_flip`, `sim_draw`, `sim_het_delta`, `confirmatory.cluster_interval`, `confirmatory.sign_flip_exact`, the grid and the text writers of the script), then the quoted lines of the plan and the spec, then the reviewer's report. The earlier reports were opened last, with a search only.
- My harness (`harness.py` in the scratch folder) imports the script and the analysis module from the repository and decides every run with `cuespec.estimate(test=True, require_gl=False / True)`, B = 10,000, registered seed, on the real structure from `cuespec_design_sim.structure()` (242 items, 191 families, 23 guidelines, 726 pairs). The script's two memos were on, as in the script's own run.
- Check that the harness is the script's pipeline: `size.het5.d20.gl03` with the script's own seeds (27361223 + run), 3,000 runs, gave 597 and 52 rejections, that is 0.1990 and 0.0173, with parts 0.4407 / 0.2213 / 0.0193. These equal the JSON.
- Check against the registered functions untouched (no weight memo, `confirmatory.sign_flip_exact`): 13 runs of mine (2 in each of five `asym` scenarios, 3 in `het10`), all equal in every returned value.
- Seeds of my own: `asym` runs use `numpy.random.Generator(Philox(SeedSequence([5150, tag, run])))`; `het10` uses the script's seed rule with base 8,800,000,000. Neither repeats a seed of the reviewer (seed0 11, 21, 31, another seed rule) or of the script.
- "null SE" below = Monte Carlo standard error of a true rate of 0.025 at that number of runs.

## S1. Verdict: CONFIRMED. Rating after check: blocker

What the finding says: the sentence "The rule keeps the one-sided error at 0.025 when the true difference is 0 in every guideline" is false as worded.

What I saw in the texts. The sentence is at `experiments/cue/plan_v1.md` line 113 (option A2: "the following sentence is part of this plan and of the limitations of the paper"), at `cue_session_spec.md` line 122 (without a condition: "The two-condition rule keeps the one-sided error at 0.025 when the true difference is 0 in every guideline; the simulation below shows where it does not") and line 376. The plan defines the term itself (section 9, line 217): "P(d = +1) - P(d = -1) is the true difference". The reviewer's null meets that definition for every pair.

What I ran. My own generator of the null (own code, not the reviewer's lines): for every pair an independent Bernoulli(p) indicator "moves with the cue"; an indicator "moves against the cue" with the same probability p from a normal latent value that shares the variance share s inside a guideline; d = with - against. Then P(d = +1) = P(d = -1) = p(1 - p) for every pair. Mean estimate over the runs between -0.0018 and +0.0007 in the five scenarios; mean number of +1 and -1 pairs equal within one pair.

| Scenario | Runs | Two-condition rule: rate (SE) | Minus 0.025, in null SE | Reviewer (4,000 runs) |
| --- | --- | --- | --- | --- |
| p 0.05, s 0.9 | 1,500 | 0.1787 (0.0099) | +38.1 | 0.1905 (0.0062) |
| p 0.05, s 0.6 | 2,500 | 0.0856 (0.0056) | +19.4 | 0.0912 (0.0046) |
| p 0.10, s 0.9 | 2,000 | 0.1010 (0.0067) | +21.8 | 0.0932 (0.0046) |
| p 0.10, s 0.6 | 4,000 | 0.0673 (0.0040) | +17.1 | 0.0648 (0.0039) |
| p 0.10, s 0.3 | 4,000 | 0.0330 (0.0028) | +3.2 | 0.0348 (0.0029) |

Every one of my rates is within one standard error of the difference from the reviewer's. The sign-flip part alone was 0.185, 0.093, 0.105, 0.075, 0.043.

Attempts to refute, and why they failed.
- "The null is not the one the sentence means." By the plan's own definition the true difference is 0 for every pair, so in every guideline, and the plan's vocabulary calls a shared guideline component dependence, not effect (section 9: "`share_gl` is the share of its variance that all pairs of a guideline have in common"). One can read the shared component as a fixed guideline effect; then the guidelines differ and the premise of the sentence is not met. The plan does not use that reading anywhere, and its simulation does not either.
- "It is an artefact of a generator." The reason needs no generator. Condition 1 is exact when the guideline means are independent and each is symmetric about zero. A mean of zero does not give symmetry. Guideline means that are mostly a little above zero and rarely far below it have mean zero and make a one-sided sign-flip test reject too often. The same paragraph of the plan says what the test needs ("Condition 1 tests that the guideline means are symmetric about zero").
- "The grid of the script shows the opposite." It cannot: with `delta` 0 the two thresholds of `sim_draw` are `norm.isf(disc/2)` and `norm.ppf(disc/2)`, equal with opposite sign, and every component is a centred normal value. The 16 scenarios with equal effects are unchanged under a change of sign, so they cannot speak against the sentence. Sign-flip column of the JSON: 0.0200 to 0.0283 (`plain`), 0.0210 to 0.0323 (`nested`), as the reviewer reports.
- "It is only decision A." No. Decision A is which rule; this is a sentence about option A2 that is untrue whichever option is taken.

Rating. The rule of this check names "a false statement in the plan text" a blocker, the plan text does not change after the deposit, and the author reads this sentence to take decision A. Its reach is limited: it becomes part of the plan only under option A2, which is not the configured option. I keep blocker for that reason and say so; by weight of consequence it is a wording error.

Fix. The reviewer's wording is correct: the two-condition rule rejects only where condition 1 rejects, and condition 1 has a level of at most 0.025 when the guideline means are independent and each symmetric about zero. Replace the first sentence in the three places (plan line 113, spec lines 122 and 376) by: "The rule keeps the one-sided error at 0.025 when the guideline means are independent between guidelines and each is symmetric about zero. A true difference of 0 in every guideline is not enough." Keep the second sentence. The sentence is typed by hand outside the `design_sim` markers; I found it in no code and no test (search of `src`, `scripts`, `tests`, `experiments`, `configs`, `prereg`, `manuscript`, `docs`, `review/method_upgrade_2026-12-23`), so the change breaks nothing and `--check-fill` is not touched. Two cautions: print no rate beside it that is not in `results/cue/design_sim.json`; and the new words must not read as if option A1 were free of the same limit (S2).

## S2. Verdict: CONFIRMED. Rating after check: major

What the finding says: the configured three-condition rule is far above 0.025 in a null the grid does not hold; the texts name no assumption on dependence; 16 of the 24 size scenarios cannot show a failure.

What I ran: the same runs as in S1, three-condition decision (`require_gl=True`).

| Scenario | Runs | Three-condition rule: rate (SE) | Minus 0.025, in null SE | Guideline interval alone | Reviewer (4,000 runs) |
| --- | --- | --- | --- | --- | --- |
| p 0.05, s 0.9 | 1,500 | 0.1527 (0.0093) | +31.7 | 0.256 | 0.1598 (0.0058) |
| p 0.05, s 0.6 | 2,500 | 0.0660 (0.0050) | +13.1 | 0.141 | 0.0700 (0.0040) |
| p 0.10, s 0.9 | 2,000 | 0.0725 (0.0058) | +13.6 | 0.146 | 0.0675 (0.0040) |
| p 0.10, s 0.6 | 4,000 | 0.0418 (0.0032) | +6.8 | 0.105 | 0.0423 (0.0032) |
| p 0.10, s 0.3 | 4,000 | 0.0173 (0.0021) | -3.1 | 0.058 | 0.0187 (0.0021) |

All within one standard error of the difference from the reviewer's rates. As the reviewer says, the rule is above 0.025 at shares 0.6 and 0.9 and not at 0.3.

The other parts of the claim.
- 16 of 24 by construction: confirmed by reading `sim_draw` (see S1). For the 8 `plain` scenarios the argument is exact (guidelines independent, sign change inside one guideline leaves the distribution unchanged, both rules are sub-events of condition 1). For the 8 `nested` ones it is near exact; 9 families hold items of two guidelines.
- No named assumption in the plan: confirmed. The plan has the heading "Size (item-weighted true difference 0)" and twice "it is not a proof for other nulls" (lines 228, 230, 361). It does not say that the level was looked at only under dependence that moves both directions alike. `cue_design_sim.md` goes further ("The scenarios are a grid of nulls, not all nulls", "The latent model is one choice among many", the guideline interval "Alone ... is not a test with a guaranteed level"), but that file is not the plan text.
- One more observation of mine: the failure has a direction. With the roles swapped (the pairs that move WITH the cue share the component; p 0.05, s 0.9; 1,000 runs) both rules rejected in 0 of 1,000 runs. So the excess exists only when the moves against the cue are the clustered ones.

Attempts to refute. No sentence of the texts is false for the three-condition rule; the hedge is there. What stands is the reviewer's weaker claim: the count "24 of 24" rests on eight scenarios of two designs, and a null with a true difference of exactly 0 for every pair puts the configured rule at 0.04 to 0.15. Whether such one-directional dependence occurs in the real contrasts cannot be checked without answers; I rate its plausibility as unknown, not as low. It is not decision A itself: it holds under both options.

Fix. The smallest correct fix is text typed by hand, without a number: (a) in plan 5.2 under "Why the two options differ" and in plan section 11, a sentence that the level of either rule was looked at only for dependence that moves both directions alike, and that with guideline dependence on the moves against the cue alone both rules exceed 0.025 although the true difference is 0 for every pair; (b) in the typed line above the size block of section 9, that the 16 scenarios with equal effects are symmetric by construction. The reviewer's part (1), adding the scenarios to the script, is the complete fix and is needed before any rate is printed, but it is more than an append: `tests/test_cuespec_analysis.py` lines 1925 to 1950 pin 24 size scenarios and `sc[66:]` as exactly the six `het` scenarios; `summary()` (script lines 407 to 409) would count a scenario without the key `het` in the group "equal"; `_where()` and the name pattern describe a scenario by `disc` and `share_gl`; `replicate()` passes `DRAW_KEYS` to `cuespec.sim_draw`. These change together with the tests. At 3,000 runs the rates at shares 0.6 and 0.9 are far enough above the limit of 0.0307 to be printed as above it.

## S3. Verdict: CONFIRMED. Rating after check: minor

What the finding says: inside the script's own model, `het10` (the 10 largest guidelines at -0.04, the 13 others at +0.166, discordance 0.20, guideline share 0.3) puts the three-condition rule at about 0.031. The reviewer had run it with its own generator only.

What I ran: the script's generator and the script's replicate, `cuespec_design_sim._job(("contrast", scenario with het = {"n_largest": 10, "neg": 0.04}, seed, check))`, that is `cuespec.sim_het_delta` and `cuespec.sim_draw`; 12,000 runs, seeds 8,800,000,000 + run.

What I saw: three-condition rule 360 of 12,000 = 0.0300 (SE 0.0016), +3.5 null SE above 0.025 and above the limit for 12,000 runs (0.0279). Two-condition rule 0.1690 (0.0034). Parts: sign-flip 0.279, family 0.231, guideline interval 0.031. Mean estimate -0.0008. Three runs decided again with the registered functions untouched: equal. The reviewer had 0.0312 (0.0017) in 10,000 runs; the two results differ by 0.5 standard errors of the difference. Both together: 672 of 22,000 = 0.0305, +5.3 null SE.

The 10 largest guidelines hold 49 + 24 + 21 + 17 + 16 + 15 + 15 + 14 + 12 + 12 = 195 items and the others 47, as stated.

The excess is small and no sentence becomes false ("24 of 24" describes the scenarios that were run). Minor is right.

Fix: the reviewer's fix needs one correction. Appended with the run count of the other size scenarios (3,000, limit 0.0307), a true rate near 0.0305 comes out "at or below the limit" in about half of all reruns (92 of 3,000 is below the limit, 93 is above). The scenario needs about 12,000 runs or more (limit 0.0279), and the script has one run count for all size scenarios (`--reps-size`). So either a run count per scenario, or the plan says in words that the three-condition rule is not exact (rates near 0.03 in a design with ten negative guidelines). The pinned test of S2 (lines 1925 to 1950) breaks here too and changes with it.

## S4. Verdict: CONFIRMED. Rating after check: minor

What the finding says: footnote (a) of the power table ("the power is 1 by construction. They carry no information about the rule.") is false for the configured rule in three of its six rows.

What I saw in the files. `results/cue/design_sim.json`, two-condition / three-condition / guideline interval: `power.plain.d10.gl00.e10` 1.000 / 1.000 / 1.000; `gl01` 1.000 / 0.999 / 0.999; `gl02` 1.000 / 0.995 / 0.995; `gl03` 1.000 / 0.971 / 0.971; `power.nested.d10.gl00.e10` and `gl01.e10` 1.000 / 1.000 / 1.000. All six carry `power_one_by_construction: true` (script line 319, from the scenario alone). The footnote is at script lines 744 to 746 and in the three texts (plan line 324, spec line 248, `cue_design_sim.md` line 161); the tables above it print 0.999, 0.995 and 0.971 (plan lines 282, 286, 290). `summary()` (line 412) leaves the six rows out for both rules: with all 48 rows the three-condition rule and the two-condition rule are equal in 6 of 48 scenarios, not "3 of 42", and the median difference is 0.0485, not 0.0665.

What I ran: `power.plain.d10.gl03.e10` with the script's own seeds (23561223 + run), 1,000 runs. Two-condition rule 1.000, three-condition rule 0.971, equal to the JSON. In 29 runs no pair was -1 and the three-condition rule did not reject. First such run (run 13): 45 pairs at +1, none at -1, 11 non-zero guidelines, P_gl 0.00049, lower limit of the family interval +0.0386, lower limit of the guideline interval -0.0010. The same run with the registered functions untouched: `rule_parts` sign_flip true, family true, guideline false; `rejects` false. In the first eight such runs the largest guideline held 40 to 69 per cent of the +1 pairs, and 9 to 17 guidelines were non-zero.

The test at `tests/test_cuespec_analysis.py` line 2296 looks at `power.plain.d10.gl00.e10` only, where both rules are at 1.0.

Fix. The reviewer's new footnote is right, and it is right to drop "by construction" for both rules: with every non-zero pair at +1 the exact P is 2^-K for K non-zero guidelines, below 0.025 only from K = 6 (2^-5 = 0.03125), so even the two-condition rule is at 1 in every run of these scenarios and not by construction. Smallest change: reword the footnote at script lines 744 to 746 and name the three-condition rates of the six rows in the power lines, then `--refresh` and `--fill`. Changing the flag to one per rule is a larger change: it alters the JSON field, the counts "42 of 48" and "3 of 42" of the generated sentences, and the tests at lines 2145, 2159 (which pins the words "1 by construction") and 2296 to 2297. Either way line 2159 changes with the footnote.

## New findings

- N1, minor (text; arithmetic and code reading, not simulated). Under both rules a contrast cannot reject when fewer than 6 guidelines have a non-zero mean: `sign_flip_exact` drops the zero guidelines and counts all 2^K sign vectors, so the smallest P is 2^-K, and 2^-5 = 0.03125 is not below 0.025. Plan 5.1 (line 102) says that guidelines with v_g = 0 are dropped but not what follows from it. One sentence in plan 5.2 would do. In the S4 runs this was not the cause (K was 9 to 17 in the first eight runs that failed).
- N2, minor (stale text, lowest priority). The docstring of `sim_replicate` in `src/vnsoc/analysis/cuespec.py` lines 798 to 805 says that the simulation report "does not print that column yet" (the three-condition rule). The report, the spec and the plan print it. The function is used by tests only.

## Not checked

- The mirror of S1 beyond one scenario; shares between 0.3 and 0.6; other discordance rates; `het10` at guideline shares 0.1 and 0.2.
- The A/A control, the 69 other contrast scenarios of the JSON, and the 2,360 text comparisons of the reviewer: outside the four findings.
- Whether one-directional dependence occurs in the real contrasts: no answer of the session exists.
- `tests/test_cuespec_analysis.py` was not run. `--refresh`, `--fill`, `--put` were not run.
- The fixes were not applied or tried (read-only task).

## Compute, scratch folder, and one thing to disclose

- About 21 minutes of wall time: timing run 41 s and main run 871 s with 2 worker processes, the S4 run 324 s with one process.
- Scratch folder: `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cuefinal\refute_simulation\` (`harness.py`, `spec_main.json`, `main.json`, `main.log`, `s4.py`, `s4.json`, `spec_timing.json`, `timing.json`). It is a temporary folder.
- Disclosure. One search of mine was too wide: a recursive `grep` for the words "keeps the one-sided error" over the whole repository, limited to files ending in .py, .md, .yaml and .json. It did not finish in 120 seconds, was moved to the background, and I stopped it at once; its output was the single word "[killed]". I cannot say whether it had reached a file with one of those four endings under `data/runs/` before it was stopped, and I did not list those folders to find out. No line of any file was shown to me by that search. I repeated the search on the folders named in S1 only.
- State of the repository at the end: no `experiments/cue/plan_filed.json`, no `prereg/addenda/addendum_7_filed.json`; the only path of mine in `git status` is this report under `review/method_upgrade_2026-12-23/cue_final/`. I ran no `git add`, `commit`, `stash`, `checkout` or `reset`.
