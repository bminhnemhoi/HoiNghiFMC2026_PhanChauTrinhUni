# Methods literature for the method upgrade (lit-scout, 2026-12-23)

Scope: methodological literature (2005-2026, plus a few older originals) that the paper could build on for (1) the decoy comparator, (2) ambiguous source attribution, (3) imperfect labels with a small audit, (4) bias analysis, (5) certified abstention, (6) attribution with placebo values. Everything proposed here is POST HOC for the main study and must be labelled exploratory. No model output was read and no statistic was computed for this report; only code, docstrings, manuscripts and reviews were read.

## How references were verified

- "Verified" means: the record was returned today (2026-12-23) by the Crossref REST API (`api.crossref.org/works/<doi>`), the arXiv API (`export.arxiv.org/api/query?id_list=`) or PubMed E-utilities, and title, authors and year matched. Requests carried a generic client name only.
- "abs" after an id means I also read the abstract returned by the API today. Without "abs", the one-line description comes from my general knowledge of the paper and the verified title: check it against the paper before it enters the manuscript.
- Two DOIs I first recalled were wrong and were corrected from the Crossref record: Canay-Romano-Shaikh is 10.3982/ecta13081 (not ...13408), Molinari 2008 is 10.1016/j.jeconom.2007.12.003 (not ...2008.02.002).
- Three Crossref records have an empty author field: Manski 2003 (book), Stoye 2009, Molinari 2020 (chapter; authorship confirmed by arXiv 2004.11751). Author names for the first two are from my knowledge, not from the record.
- `manuscript/references.yaml` was NOT changed (rule 1 of this workflow: one output file). Section 9 lists the entries to add. None is marked as checked.
- "Cited?" = whether the DOI or arXiv id is in `manuscript/references.yaml` today (grep).

## 0. Findings that matter before the strands

1. **No near-identical study found.** Searches for work since 2026-09-01: arXiv API (keyword queries on guideline + LLM + jurisdiction, national guideline, Vietnam, Ministry of Health, decoy, negative control, outdated), PubMed (5 queries, `edat` from 2026/09/01), DataCite arXiv (5 queries), tapchiyhocvietnam.vn ("ChatGPT" and "mô hình ngôn ngữ": "Không có kết quả phù hợp"; "trí tuệ nhân tạo" timed out, not checked). PubMed returned 0 records for LLM + guideline + (Vietnam or "Ministry of Health") and 0 for LLM + guideline + (decoy or "negative control" or "chance level"). The closest neighbours remain the ones already cited (feng2026rightnumber, feng2026gtfeng, guan2026temporal, bergamaschi2026scalable, epstein2026ausclinbench). Nothing to block.
2. **I found no clinical guideline audit of LLMs with a pre-specified chance comparator** beyond those in Table 1 of `manuscript/main.md` (TempoMed-Bench: distractors reported but not compared; GT-FENG: perturbation baseline and jurisdiction-shuffle null computed after the answers). Keyword search only; absence is not proof.
3. **Tenenbein 1970 is used in code but not cited.** `src/vnsoc/analysis/label_audit.py` names the "double-sampling estimator, Tenenbein 1970"; no file under `manuscript/` contains "Tenenbein". DOI verified: 10.1080/01621459.1970.10481170.
4. **No human anchor exists for label error.** D107 records that the co-authors returned 0/180 and 0/230 items. So prediction-powered inference with human gold labels cannot be run today; strand 3 explains what the literature says about correcting with AI reference labels (it does not make the correction independent).
5. **Parts of strands 1, 2 and 5 are already in the code**: exact sign-flip tests (`confirmatory.py`, H2 and the wild cluster bootstrap with full enumeration when C <= 13), RQ3 regime (b) split by guideline, bounds for missing answers in the extension (`extension.missing_bounds`, Addendum 6 §5 item 7), the GT-FENG local-perturbation baseline (A5.5). The proposals below extend these; they do not duplicate them.

## 1. Decoy and negative-control designs for chance matches

| Reference | Verified id | What the method does | Cited? |
| --- | --- | --- | --- |
| Elias, Gygi. Target-decoy search strategy... Nat Methods 2007;4(3):207-214 | DOI 10.1038/nmeth1019 | Searches spectra against real plus reversed (decoy) sequences; decoy hits estimate how many real-database hits are false. | No |
| He, Fu, Zeng, et al. A theoretical foundation of the target-decoy search strategy... 2015 | arXiv 1501.00537 (abs) | Proves that the usual concatenated target-decoy estimate is conservative but does not control the FDR, and that a small change to the formula does at peptide level. | No |
| Barber, Candès. Controlling the false discovery rate via knockoffs. Ann Stat 2015;43(5):2055-2085 | DOI 10.1214/15-aos1337 | Builds a synthetic "knockoff" for each variable and compares each variable with its own knockoff; validity rests on a null variable being exchangeable with its knockoff. | No |
| Keich, Noble. Progressive calibration and averaging...: why settle for a single decoy? RECOMB 2017 (LNCS 10229:99-116) | DOI 10.1007/978-3-319-56970-3_7 (abs) | Uses several randomly drawn decoy databases and averages them, which reduces the bias and the decoy-induced variability of single-decoy competition. | No |
| Keich, Tamura, Noble. Averaging strategy to reduce variability in target-decoy estimates of FDR. J Proteome Res 2019;18(2):585-593 | DOI 10.1021/acs.jproteome.8b00802 (abs) | Tutorial and improved variant of averaged target-decoy competition; notes that results change with the decoy set, most for small data sets. | No |
| Emery, Hasam, Noble, Keich. Multiple competition-based FDR control for peptide detection. 2019 | arXiv 1907.01458 (abs) | A finite-sample framework for competition against several null scores per hypothesis instead of one. | No |
| Keich, Noble. Controlling the FDR in imperfect matches to an incomplete database. JASA 2018;113(523):973-982 | DOI 10.1080/01621459.2017.1375931 (abs) | Shows that an incomplete reference database creates two kinds of false discovery (no true match in the database; wrong match) and that standard procedures are inadequate for it. | No |
| Wen, Freestone, Riffle, MacCoss, Noble, Keich. Assessment of FDR control... using entrapment. Nat Methods 2025;22(7):1454-1463 | DOI 10.1038/s41592-025-02719-x (abs) | Gives a framework for "entrapment" experiments, which test whether a decoy-based error estimate is itself valid; classifies common validation methods as invalid, lower bound only, or valid but weak. | No |
| Lipsitch, Tchetgen Tchetgen, Cohen. Negative controls. Epidemiology 2010;21(3):383-388 | DOI 10.1097/ede.0b013e3181d61eeb (abs) | Defines negative control outcomes and exposures: a control must share the sources of bias with the real comparison but not the causal path. | No |
| Sofer, Richardson, Colicino, Schwartz, Tchetgen Tchetgen. On negative outcome control... as a generalization of difference-in-differences. Stat Sci 2016;31(3):348-361 | DOI 10.1214/16-sts558 | Shows when subtracting the association with a negative control outcome identifies the effect, and that the answer depends on the scale on which bias is assumed equal. | No |
| Schuemie, Ryan, DuMouchel, Suchard, Madigan. ...why empirical calibration is needed to correct p-values. Stat Med 2014;33(2):209-218; Schuemie et al. PNAS 2018;115(11):2571-2577 | DOI 10.1002/sim.5925; 10.1073/pnas.1708282114 (abs) | Fits an empirical null distribution to many negative controls and calibrates P values and intervals for systematic as well as random error. | No |
| Eggers, Tuñón, Dafoe. Placebo tests for causal inference. Am J Polit Sci 2024;68(3):1106-1121 | DOI 10.1111/ajps.12818 (abs) | Typology of placebo tests and the extra assumptions a placebo test needs to be informative. | No |
| Canay, Romano, Shaikh. Randomization tests under an approximate symmetry assumption. Econometrica 2017;85(3):1013-1030 | DOI 10.3982/ecta13081 | Sign-change randomization tests on cluster-level estimates that stay valid with a small, fixed number of clusters. | No |
| Rosenbaum. Observational Studies, 2nd ed. Springer 2002 | DOI 10.1007/978-1-4757-3692-2 | Randomization inference and sensitivity analysis for matched pairs. | No |
| Phipson, Smyth. Permutation P-values should never be zero. Stat Appl Genet Mol Biol 2010;9(1) | DOI 10.2202/1544-6115.1585 | Correct Monte Carlo P value (b+1)/(m+1) when permutations are sampled. | No |

Also verified, supporting: Käll et al 2008 (10.1021/pr700600n), Candès et al 2018 model-X knockoffs and the conditional randomization test (10.1111/rssb.12265), Berrett et al 2020 conditional permutation test (10.1111/rssb.12340), Tchetgen Tchetgen 2014 control outcome calibration (10.1093/aje/kwt303), Shi, Miao, Tchetgen 2020 review (10.1007/s40471-020-00243-4), Arnold et al 2016 (10.1097/ede.0000000000000504), Ibragimov and Müller 2010 (10.1198/jbes.2009.08046), Small, Ten Have, Rosenbaum 2008 (10.1198/016214507000000897), Besag and Clifford 1989 (10.1093/biomet/76.4.633), Couté et al 2020 (10.1021/acs.analchem.0c00328), Efron 2004 empirical null (10.1198/016214504000000089).

**Mapping onto this study.**
- The decoy is a target-decoy / negative-control-outcome design, and Δ = π_f − π_d is a negative-control-corrected difference. The literature names the one assumption it needs: under "no foreign-specific pull", a foreign value and its decoy are exchangeable (Barber-Candès), or equivalently the decoy shares every bias source except the one under test (Lipsitch "U-comparability"). Review point M2(a) says exactly that this fails for "documented versus undocumented" values. The Methods can state the assumption in these terms and list what the decoy is and is not matched on.
- M2(b), one noisy decoy per atom: the proteomics answer is several decoys drawn by code and averaged (Keich-Noble 2017; Keich et al 2019; Emery et al 2019). Design: K eligible decoys per atom from a rule fixed in advance (kind, unit, relative distance band, side, roundness class), scored by the frozen grader on the stored answers; report the mean decoy-match rate over draws and the spread of Δ across draws.
- M2(d), incomplete foreign record: Keich-Noble 2018 is the precedent for "the reference set is incomplete, so some decoys are real". It supports stating the direction of the bias (Δ is pushed down) and reporting it with the record's measured recall.
- Validating the comparator itself (entrapment; Wen et al 2025; Schuemie empirical calibration): a decoy-versus-decoy contrast, where one code-drawn decoy plays "foreign" and another plays "decoy", must give Δ = 0. Repeating it over draws gives an empirical null distribution for Δ that contains the systematic error of the decoy rule, against which the observed Δ can be placed. This is a test the design can fail, which is what Eggers et al ask of a placebo test and what M6 found missing in the positive control.
- A documented placebo (negative control in the sense of Lipsitch): a value that IS in the foreign record, with the same kind and unit and a similar relative distance, but recorded for another recommendation. Foreign-for-this-item versus documented-for-another-item separates "foreign standard for this recommendation" from "any familiar clinical number", which a never-documented decoy cannot. GT-FENG's jurisdiction-shuffle null (already cited) is the nearest existing version.
- M7, anticonservative test: per-guideline (or per-family) differences d_c with a sign-flip randomization test are exact under within-cluster symmetry and need no large-sample argument (Rosenbaum 2002; Canay et al 2017). The enumeration code exists (`sign_flip_exact`, `wild_cluster_p`).

**Suits a pre-specified addendum for the extension?** Yes, the best candidate. The decoy-drawing rule, K, seed, the documented-placebo eligibility rule and the randomization test depend only on `atoms_v1.jsonl` and the foreign record, never on answers. Fixed and hashed before extension grading, they are pre-specified for the 11 extension models and exploratory for the main study.

## 2. Partial identification, and multiverse or specification-curve analysis

| Reference | Verified id | What the method does | Cited? |
| --- | --- | --- | --- |
| Horowitz, Manski. Nonparametric analysis of randomized experiments with missing covariate and outcome data. JASA 2000;95(449):77-84 | DOI 10.1080/01621459.2000.10473902 | Worst-case bounds: unobserved or ambiguous outcomes are set to each extreme in turn, giving the set of values consistent with the data without assumptions. | No |
| Manski. Partial Identification of Probability Distributions. Springer 2003 | DOI 10.1007/b97478 (author field empty in Crossref) | Book-length treatment of identification regions under missing, contaminated or misclassified data. | No |
| Imbens, Manski. Confidence intervals for partially identified parameters. Econometrica 2004;72(6):1845-1857; Stoye. More on confidence intervals... Econometrica 2009;77(4):1299-1315 | DOI 10.1111/j.1468-0262.2004.00555.x; 10.3982/ecta7347 | An interval that covers the true parameter (not the whole region) with the stated probability, uniformly over the width of the region. | No |
| Molinari. Partial identification of probability distributions with misclassified data. J Econometrics 2008;144(1):81-117 | DOI 10.1016/j.jeconom.2007.12.003 | Bounds on a distribution when labels are misclassified, sharpened by stated restrictions on the misclassification rates. | No |
| Kreider, Pepper. Disability and employment: reevaluating the evidence in light of reporting errors. JASA 2007;102(478):432-441 | DOI 10.1198/016214506000000997 | Bounds as a function of an assumed upper limit on the share of wrong labels. | No |
| Steegen, Tuerlinckx, Gelman, Vanpaemel. Increasing transparency through a multiverse analysis. Perspect Psychol Sci 2016;11(5):702-712 | DOI 10.1177/1745691616658637 | Runs every defensible combination of data-processing choices and shows all results. | No |
| Simonsohn, Simmons, Nelson. Specification curve analysis. Nat Hum Behav 2020;4(11):1208-1214 | DOI 10.1038/s41562-020-0912-z | Sorted curve of estimates over all specifications plus a joint permutation test across them (median effect, share with the predicted sign). | No |
| Del Giudice, Gangestad. A traveler's guide to the multiverse. AMPPS 2021;4(1) | DOI 10.1177/2515245920954925 | Warns against pooling specifications that are not equivalent; separates principled from arbitrary choices. | No |

Also verified, supporting: Molinari 2020 handbook chapter (10.1016/bs.hoe.2020.05.002; arXiv 2004.11751), Tamer 2010 (10.1146/annurev.economics.050708.143401), Lee 2009 trimming bounds (10.1111/j.1467-937x.2009.00536.x), Young and Holsteen 2017 (10.1177/0049124115610347), Patel, Burford, Ioannidis 2015 "vibration of effects" (10.1016/j.jclinepi.2015.05.029), Silberzahn et al 2018 (10.1177/2515245917747646), Bell et al 2022 ML multiverse (arXiv 2206.05985), Simson et al 2024 (arXiv 2308.16681).

**Mapping onto this study.**
- M4 says the strict Δ "is closer to a lower bound than to a better estimate". Partial identification makes that the formal statement. A match that equals both a foreign value and an MoH value used elsewhere is ambiguous, not refuted. Counting every ambiguous match as non-foreign gives the lower bound (the strict rule), counting every one as foreign gives the upper bound (the registered rule); the same on the decoy side. The paper can then report one estimand with a region [Δ_L, Δ_U] and one Imbens-Manski interval, instead of two analyses that disagree. The abstract's "the evidence depends on that analysis choice" becomes "the excess is between L and U; whether it exceeds zero depends on how ambiguous matches are allocated".
- The same device handles answers matching two foreign systems (bounds on per-system shares) and is already used for missing answers in Addendum 6 (§5 item 7), so the extension text would be consistent.
- Kreider-Pepper style bounds answer F1 in the interim: Δ as a function of an assumed maximum share q of false conflicts, for all q, without choosing which atoms are false. This sits between the registered tipping point B.20 (worst case, most influential atoms) and the probabilistic analysis of strand 4.
- Specification curve: Figure 2B is already a partial curve. A full one crosses match rule (registered, symmetric strict, wider exclusions) × cluster level (family, guideline) × decoy origin × weighting (k_i-weighted, unweighted) × language × errata handling, with the registered specification marked. The Simonsohn joint test gives one P value for "the curve as a whole", using the cluster sign-flip null of strand 1. Del Giudice-Gangestad is the reason not to average the strict rule (a bound) with choices that are truly interchangeable.

**Suits a pre-specified addendum?** Yes, as reporting rules: the list of specifications, the definition of the two bounds and the interval can be fixed now. E1 already uses the strict Δ; the addendum would add the region and the curve as secondary outputs with no decision attached.

## 3. Imperfect automatic labels plus a small audited sample

| Reference | Verified id | What the method does | Cited? |
| --- | --- | --- | --- |
| Tenenbein. A double sampling scheme for estimating from binomial data with misclassifications. JASA 1970;65(331):1350-1361 | DOI 10.1080/01621459.1970.10481170 | Fallible classifier on everything, true classifier on a subsample; corrects through the predictive values estimated on the subsample. | **No, but used in `label_audit.py`** |
| Angelopoulos, Bates, Fannjiang, Jordan, Zrnic. Prediction-powered inference. Science 2023;382(6671):669-674 | DOI 10.1126/science.adi6000; arXiv 2301.09633 | Combines many machine predictions with a few gold labels through a "rectifier" (mean prediction minus mean prediction error on the gold set); intervals are valid whatever the quality of the predictor, provided the gold labels are a random sample and are true. | No |
| Fisch, Maynez, Hofer, Dhingra, Globerson, Cohen. Stratified prediction-powered inference for hybrid language model evaluation. 2024 | arXiv 2406.04291 (abs) | PPI under stratified sampling of the gold set, with valid intervals and gains when the autorater's accuracy differs across strata. | No |
| Lee, Zeng, Jeong, Sohn, Lee. How to correctly report LLM-as-a-judge evaluations. 2025 (arXiv record: ICML 2026) | arXiv 2511.21140 (abs) | Plug-in correction for a judge's sensitivity and specificity with an interval that includes the uncertainty of the calibration set. | No |
| Chen, Lu, Li, Guo, Li. Efficient inference for noisy LLM-as-a-judge evaluation. 2026 | arXiv 2601.05420 (abs) | Compares Rogan-Gladen-type corrections with PPI-type estimators and gives conditions under which PPI has smaller variance. | No |
| Wacholder, Armstrong, Hartge. Validation studies using an alloyed gold standard. Am J Epidemiol 1993;137(11):1251-1258 | DOI 10.1093/oxfordjournals.aje.a116627 | Analyses validation against an imperfect reference whose errors may be correlated with those of the measure being validated. | No |
| Chen, Rambachan, Tamer. Partial identification from LLM prompts. 2026 | arXiv 2606.15031 (abs) | Shows that with panels of LLM labels whose errors may be arbitrarily dependent, the prevalence is unidentified (the set is [0,1]) without an externally calibrated anchor; gives bounds once such an anchor exists. | No |
| Dorner, Nastl, Hardt. Limits to scalable evaluation at the frontier: LLM as judge won't beat twice the data. 2024 | arXiv 2410.13341 (abs) | Proves that when the judge is no more accurate than the model it judges, debiasing cannot cut the needed ground-truth labels by more than half. | No |
| Kim, Garg, Peng, Garg. Correlated errors in large language models. 2025 | arXiv 2506.07962 | Different LLMs make correlated errors. | Yes (`kim2025correlated`) |
| Liu, Qiao, Zhang, Chen. Certified against which oracle? 2026 | arXiv 2609.25938 (abs) | A conformal abstention certificate reports the risk defined by its label oracle; changing the oracle changed the held-out risk. | Yes (`liu2026certified`) |

Also verified, supporting: Rogan and Gladen 1978 (10.1093/oxfordjournals.aje.a112510), Lang and Reiczigel 2014 (10.1016/j.prevetmed.2013.09.015), Reiczigel et al 2010 (10.1017/s0950268810000385), Greenland 1988 variance under misclassification (10.1002/sim.4780070704), Carroll et al 2006 (10.1201/9781420010138), PPI++ (arXiv 2311.01453), cross-PPI (10.1073/pnas.2322083121), Egami et al 2023 (arXiv 2306.04746), Gligorić et al 2024 (arXiv 2408.15204), Boyeau et al 2024 (arXiv 2403.07008), Chaganty et al 2018 (10.18653/v1/p18-1060), Brenner 1996 (10.1097/00001648-199607000-00011), Spiegelman et al 1997 (10.1093/oxfordjournals.aje.a009089), Vacek 1985 (10.2307/2530967), Hui and Walter 1980 (10.2307/2530508), Dendukuri and Joseph 2001 (10.1111/j.0006-341x.2001.00158.x), Reitsma et al 2009 (10.1016/j.jclinepi.2009.02.005), Umemneku Chikere et al 2019 (10.1371/journal.pone.0223832), Gelman and Carpenter 2020 (10.1111/rssc.12435), Feng et al 2026 "Noisy but valid" (arXiv 2601.20913, abs), Shen et al 2026 (arXiv 2604.03257, abs), Arawjo 2026 (arXiv 2609.35815, abs), Rizzuto et al 2026 (arXiv 2612.25066, abs), Panickssery et al 2024 (arXiv 2404.13076), Hasei et al 2026, Front Digit Health (10.3389/fdgth.2026.1981579, abs: unblinded human review of an LLM-generated benchmark changed the apparent difference between two frozen systems).

**Mapping onto this study.**
- The current correction is already the Tenenbein calibration form with a stratified audit and a joint cluster bootstrap. That is the right family; PPI is the same idea with weaker assumptions, and stratified PPI matches the audit design. Re-expressing the corrected Δ as a (stratified) PPI estimate would add a familiar name and nothing else; the gain is small.
- What no method in this strand supplies is independence from the AI reference. Wacholder et al (alloyed gold standard) and Vacek (conditional dependence) are the classical statements, Chen-Rambachan-Tamer the LLM-specific one: if the grader, the extractor and the reference labels share errors, the corrected estimate inherits them and the interval shows sampling error only. This is review point M3, and the literature sides with the reviewer.
- Consequences: (i) cite Tenenbein and say "calibrated to AI reference labels" wherever the corrected Δ appears; (ii) report per-class agreement (the predictive values of label 4 and of the decoy flag) as the 2025-2026 judge-reporting papers ask; (iii) the only statistical upgrade is a human-labelled anchor, however small. Value-to-value comparison needs no physician (M3), so any co-author sample that does return can be the gold set of a stratified PPI estimate, with the AI reference demoted to a second predictor; (iv) without it, report Kreider-Pepper bounds on the corrected Δ under an assumed cap on the AI reference's own error rate.

**Suits a pre-specified addendum?** Only partly. The estimator and the audit sampling design for the extension can be fixed now, but an audit of extension answers needs new reference labels, and with AI labels it has the same limit. Worth pre-specifying only if a human sample is realistic.

## 4. Probabilistic (quantitative) bias analysis instead of tipping points

| Reference | Verified id | What the method does | Cited? |
| --- | --- | --- | --- |
| Fox, Lash, Greenland. A method to automate probabilistic sensitivity analyses of misclassified binary variables. Int J Epidemiol 2005;34(6):1370-1376 | DOI 10.1093/ije/dyi184 | Draws the classification parameters from stated distributions, corrects the data in each draw, adds random error, and reports a simulation interval. | No |
| Lash, Fox, MacLehose, Maldonado, McCandless, Greenland. Good practices for quantitative bias analysis. Int J Epidemiol 2014;43(6):1969-1985 | DOI 10.1093/ije/dyu149 | Guidance on when to do a bias analysis, how to choose and justify the bias parameters, and how to report it. | No |
| Greenland. Multiple-bias modelling for analysis of observational data. JRSS A 2005;168(2):267-306 | DOI 10.1111/j.1467-985x.2004.00349.x | Models several bias sources jointly with prior distributions instead of one at a time. | No |
| Fox, MacLehose, Lash. Applying Quantitative Bias Analysis to Epidemiologic Data, 2nd ed. Springer 2021; and SAS and R code..., Int J Epidemiol 2023;52(5):1624-1633 | DOI 10.1007/978-3-030-82673-4; 10.1093/ije/dyad053 | Textbook and code for simple, multidimensional and probabilistic bias analysis. | No |
| MacLehose, Gustafson. Is probabilistic bias analysis approximately Bayesian? Epidemiology 2012;23(1):151-158 | DOI 10.1097/ede.0b013e31823b539c | Shows when the Monte Carlo procedure approximates a Bayesian posterior and when it does not. | No |

Also verified, supporting: Lash, Fox, Fink 2009 first edition (10.1007/978-0-387-87959-8), Lash and Fink 2003 (10.1097/01.ede.0000071419.41011.cf), Greenland 1996 (10.1093/ije/25.6.1107), Gustafson 2003 (10.1201/9780203502761), Banack et al 2021 tutorial (10.1093/epirev/mxab012), Petersen et al 2021 systematic review (10.1093/ije/dyab061), VanderWeele and Ding 2017 E-value (10.7326/m16-2607; the tipping-point style summary that this strand replaces).

**Mapping onto this study.**
- B.20 answers "how many of the most influential conflict atoms must be false to overturn H1". That is a worst-case tipping point: it says nothing about how likely that number is. A probabilistic bias analysis answers "given what the audits measured, what is the distribution of Δ". Bias parameters and their sources, all already on disk: share of false conflicts (pair audit precision with its sample size, as a beta distribution), extraction error (extractor check), grader predictive values (label audit), contamination of decoys by unrecorded foreign values (record recall). Each iteration draws the parameters, draws which atoms or answers are affected, recomputes Δ, and adds a cluster bootstrap draw for random error. Output: median, 95% simulation interval, and the share of iterations in which the registered rule still supports H1.
- One sensitivity parameter must be shown openly: whether false conflicts are more likely among influential atoms (B.20 assumes the worst, a uniform draw assumes none). Lash et al 2014 require stating and justifying such choices.
- The priors come from AI audits, so strand 3's limit applies: the analysis propagates the measured error, not the unmeasured shared error. The κ = 0.07 on population match argues for a deliberately wide prior on the false-conflict share.
- B.20 stays as registered; this is an exploratory addition beside it.

**Suits a pre-specified addendum?** Yes. Priors, number of iterations, seed and the dependence parameter can be fixed from existing audit files before extension grading, and the same analysis then applies to E1.

## 5. Selective prediction with guarantees, and when it cannot help

Already cited and still the core: Learn-then-Test (`angelopoulos2025learnthentest`), conformal risk control (`angelopoulos2022crc`), conditional guarantees (`gibbs2025conditional`), hierarchical data (`dunn2023hierarchical`), LLM abstention (`yadkori2024conformal`, `gui2024conformalalignment`, `mohri2024conformalfactuality`, `salem2026hgcrc`, `gurram2026selective`, `wang2026probeguard`, `zhou2026falsesense`, `noonan2026exceedance`, `liu2026certified`, `machcha2026medabstain`, `mariya2026arabicconformal`, `feng2024abstain`, `duwal2025mka`).

| Reference | Verified id | What the method does | Cited? |
| --- | --- | --- | --- |
| Kotte. When can risk control certify LLM outputs? Feasibility under abstention budgets. 2026 | arXiv 2606.29054 (abs) | Score-free bound: with base risk μ and loss bound M, every selector that meets risk α must withhold at least (μ−α)/(M−α) of inputs, so no selector meets risk α within abstention budget β when μ > α + β(M−α); the audit needs labelled losses only. | No |
| Geifman, El-Yaniv. Selective classification for deep neural networks. 2017 | arXiv 1705.08500 | Selects a confidence threshold with a finite-sample bound on selective risk; the origin of threshold certificates of the kind RQ3 reports. | No |
| Bates, Angelopoulos, Lei, Malik, Jordan. Distribution-free, risk-controlling prediction sets. J ACM 2021;68(6):1-34 | DOI 10.1145/3478535 | Upper confidence bounds on risk over a nested family, the step before Learn-then-Test. | No |
| Xu, Guo, Wei. Selective conformal risk control. 2025 | arXiv 2512.12844 (abs) | Two stages, selection then risk control on the selected subset, with an exact variant and a calibration-only PAC variant. | No |
| Yu, Liu. A joint finite-sample certificate for adaptive selective conformal risk control. 2026 | arXiv 2606.08517 (abs) | One certificate that bounds selected risk from above and acceptance probability from below at the same time. | No |
| Jung, Noarov, Ramalingam, Roth. Batch multivalid conformal prediction. 2022 | arXiv 2209.15145 | Coverage that holds within every one of a set of possibly overlapping groups. | No |
| Foygel Barber, Candès, Ramdas, Tibshirani. The limits of distribution-free conditional predictive inference. Inf Inference 2021;10(2):455-482 | DOI 10.1093/imaiai/iaaa017 | Proves that exact conditional guarantees are impossible without assumptions; only marginal or group-level ones are attainable. | No |
| Einbinder, Feldman, Bates, Angelopoulos, Gendler, Romano. Label noise robustness of conformal prediction. 2022 | arXiv 2209.14295 (abs) | Shows when conformal and risk-controlling methods calibrated on noisy labels stay conservative for the true labels, and how to correct for bounded noise otherwise. | No |
| Jones, Sagawa, Koh, Kumar, Liang. Selective classification can magnify disparities across groups. 2020 | arXiv 2010.14134 (abs) | Abstention can raise average accuracy while lowering it in some groups. | No |

Also verified, supporting: Chow 1970 optimal reject rule (10.1109/tit.1970.1054406), Franc et al 2021 (arXiv 2101.12523), Bastani et al 2022 (arXiv 2206.01067), Liu and Wu 2024 multi-group UQ for LLM text (arXiv 2407.21057, abs), Bao et al 2024 (10.1093/biomet/asae010), Jin and Candès 2022 (arXiv 2210.01408), Lee, Barber, Willett 2023 hierarchical exchangeability (arXiv 2306.06342, abs), Tibshirani et al 2019 covariate shift (arXiv 1904.06019), Ye et al 2026 risk transfer under shift (arXiv 2612.33482, abs), Quach et al 2023 (arXiv 2306.10193), Cherian et al 2024 (arXiv 2406.09714), Kang et al 2024 C-RAG (arXiv 2402.03181), Wang et al 2025 SConU and COIN (arXiv 2504.14154, 2506.20178), Wang, Fan, Wang 2025 SAFER (arXiv 2510.10193, abs), Dong and Shinnou 2026 (arXiv 2607.04430, abs), Xu et al 2026 (arXiv 2604.27914, abs), Wen et al 2024 survey (arXiv 2407.18418), Traub et al 2024 evaluation flaws (arXiv 2407.01032), Savage et al 2025, JAMIA (10.1093/jamia/ocae254, abs: sample consistency discriminated better than token probability or verbalized confidence in medical tasks), Wu, Yu, Zhou 2024 (arXiv 2407.08662, abs: current uncertainty estimators "generally perform poorly" on medical QA), Phillips et al 2026 (arXiv 2603.21172, abs), Farquhar et al 2024 (10.1038/s41586-024-07421-0), Zollo et al 2023 (arXiv 2311.13628).

**Mapping onto this study.**
- "When certified abstention cannot help" now has a citable, score-free form (Kotte 2026). With 0/1 loss it reduces to: achievable coverage at risk α is at most (1−μ)/(1−α), whatever the signal. DR5 declares the layer "not useful" below a certified coverage of 0.30; this bound says for which α that verdict was forced by the base risk alone and for which it reflects a weak signal. It needs only the base risk per model and group, which is already reported. It converts a negative RQ3 result into a statement about feasibility. Check the preprint's derivation before use: single author, not peer reviewed, read at abstract level only.
- The second reason abstention fails here is specific to the paper and worth stating: a jurisdictional default is a systematic error. A model that gives the foreign value consistently across samples and languages shows no disagreement, so a disagreement signal cannot rank it as risky (Chow's rule: no score beats the true conditional risk, and a consistent wrong answer carries no signal of it). The manuscript already says this in one clause; the feasibility bound plus this argument make it a result.
- A joint certificate of risk and coverage (Yu and Liu 2026; Xu et al 2025) would replace "bound on risk at a fixed coverage" with a statement that cannot be satisfied vacuously.
- Label noise: RQ3 certifies grader-labelled risk. Einbinder et al and `liu2026certified` justify either saying so in the claim or adding the audited label-error allowance to the bound.
- Group-conditional guarantees with small groups become vacuous (Barber et al 2021); this explains, in the literature's terms, why the layer could not be built where the agreement group was empty in the reference split.

**Suits a pre-specified addendum?** The feasibility bound could be pre-specified for any extension model that has A2 served answers; if the extension has no A2 arm it applies only to the main study, as exploratory. I did not check the extension design for A2.

## 6. Source attribution and memorisation analyses with placebo values

| Reference | Verified id | What the method does | Cited? |
| --- | --- | --- | --- |
| Carlini, Liu, Erlingsson, Kos, Song. The secret sharer. 2018 (arXiv; published venue not verified today) | arXiv 1802.08232 (abs) | Inserts a random "canary" and measures its "exposure": the rank of the canary among random candidates of the same format under the model. | No |
| Wei, Wang, Jia. Proving membership in LLM pretraining data via data watermarks. 2024 | arXiv 2402.10892 (abs) | Because the watermark was sampled at random, detection is a hypothesis test with a guaranteed false detection rate against randomly drawn alternatives. | No |
| Oren, Meister, Chatterji, Ladhak, Hashimoto. Proving test set contamination in black box language models. 2023 | arXiv 2310.17623 (abs) | Exact test from exchangeability: without contamination all orderings of a benchmark are equally likely, so the canonical order is compared with shuffles. | No |
| Zhang, Ippolito, Lee, Jagielski, Tramèr, Carlini. Counterfactual memorization in neural language models. 2021 | arXiv 2112.12938 (abs) | Defines memorisation by how predictions change when a document is left out of training, to filter out "common" memorisation that only tracks frequency. | No |
| Razeghi, Logan, Gardner, Singh. Impact of pretraining term frequencies on few-shot reasoning. 2022 | arXiv 2202.07206 (abs) | Numerical task accuracy rises with the pretraining frequency of the terms in the instance. | No |
| Ansari. 3, 7, 14, 17, 42: instruction tuning installs and sharpens number-choice heuristics in language models. 2026 | arXiv 2610.36178 (abs) | Exact number-choice distributions for 18 open-weight model lines; instruction tuning adds round-number avoidance and sharpens endpoint avoidance. | No |
| Longpre, Perisetla, Chen, Ramesh, DuBois, Singh. Entity-based knowledge conflicts in question answering. EMNLP 2021:7052-7063 | DOI 10.18653/v1/2021.emnlp-main.565 | Substitutes the answer in the passage with a counterfactual one to separate reading from parametric memory. | No (ClashEval `wu2024clasheval` is cited) |

Also verified, supporting: Carlini et al 2020 (arXiv 2012.07805), Meeus et al 2024 copyright traps (arXiv 2402.09363), Shi et al 2023 Min-K% (arXiv 2310.16789), Duan et al 2024 (arXiv 2402.07841), Kandpal et al 2022 (arXiv 2211.08411), McCoy et al 2024 (10.1073/pnas.2322420121), Elazar et al 2022 (arXiv 2207.14251), Monea et al 2023 Fakepedia (arXiv 2312.02073), Wu et al 2023 counterfactual tasks (arXiv 2307.02477), Meng et al 2022 (arXiv 2202.05262), Cheng et al 2024 "Dated data" (arXiv 2403.12958, abs: effective knowledge cutoff per resource by probing versions), Van Koevering and Kleinberg 2024 (arXiv 2406.00092), Santurkar et al 2023 (arXiv 2303.17548), Carletti et al 2026 (arXiv 2608.20116, abs).

**Mapping onto this study.**
- The memorisation literature already uses the paper's logic: compare the real string with random alternatives of the same format, and take the P value from that null. The study's decoy is that design applied to guideline values. What this literature adds is the condition for an exact test: the real string must be exchangeable with the alternatives under the null. A canary is random by construction; a foreign guideline value is not. So the paper can claim "more often than matched undocumented values", and for anything stronger must condition on what makes a number likely in itself.
- That conditioning is the covariate-adjusted analysis M2(a) asks for, and Razeghi et al, McCoy et al and Ansari give the reasons: models favour frequent strings and, after instruction tuning, show systematic number-choice habits. Covariates that can be computed from atoms and corpora without any output: roundness class, side relative to the MoH value, frequency of the value-with-unit string in the MoH corpus and in the foreign record. Analysis: Δ within strata of these covariates, or a within-atom conditional model.
- Zhang et al's counterfactual definition is the wording guard: attribution "to a source" in the causal sense needs training with and without the source. The study measures coincidence above a matched placebo, and should keep saying "matched a named source", not "came from".
- Two designs need NEW local model runs and are therefore outside "data already on disk": (i) exposure-style ranking, scoring the log-likelihood of the MoH value, the foreign value and K decoys under each model; (ii) a counterfactual-passage condition with the decoy planted in the A3 passage (Longpre-style), which would separate reading from prior and answer M5's "A3 tests reading". Flagged for the author's decision; not proposed as part of this upgrade.
- Benchmarks on guideline adherence with a chance comparator, 2025-2026: none found beyond Table 1 of the manuscript (see section 0).

**Suits a pre-specified addendum?** The covariate-stratified Δ yes (covariates and strata fixed now). The two new-run designs would need their own registration.

## 7. Which ideas suit an addendum fixed before extension grading

| Idea | Strand | Inputs | Pre-specifiable for the extension | Answers |
| --- | --- | --- | --- | --- |
| K code-drawn decoys per atom, averaged; decoy-versus-decoy empirical null | 1 | atoms, stored answers, frozen grader | Yes | M2(b), M6 |
| Documented-placebo comparator (foreign record value of another recommendation) | 1, 6 | atoms, foreign record | Yes (report how many atoms have an eligible placebo) | M2(a) |
| Cluster sign-flip randomization test at guideline level | 1 | per-cluster differences | Yes | M7 |
| Identification region [strict, registered] with an Imbens-Manski interval | 2 | existing labels | Yes (reporting rule) | M4 |
| Specification curve with joint test | 2 | existing labels | Yes (list of specifications fixed now) | M4, M6 |
| Probabilistic bias analysis beside B.20 | 4 | audit files, atoms | Yes | F1 (interim), M3 |
| Covariate-stratified Δ (roundness, side, corpus frequency) | 6 | atoms, corpora | Yes | M2(a) |
| Score-free feasibility bound for RQ3 | 5 | base risk | Only if the extension has A2 answers (not checked) | RQ3 wording |
| PPI or Tenenbein with a human gold sample | 3 | needs new human labels | Design yes, labels no | M3 |

For the main study every row is post hoc and exploratory. The short IJMI version has no room; these belong in the long version and Appendix 6.

## 8. The methods I judge most valuable

1. **Multiple decoys with an entrapment-style empirical null, plus a documented placebo, tested by cluster randomization (strands 1 and 6).** It answers the criticism that most weakens the primary result short of F1 (M2, with M6 and M7), it needs only files on disk, it can be frozen before the extension is graded, and it turns the comparator from a single frozen value per atom into a calibrated instrument with a check it can fail. It is also where the paper is most clearly new: I found no clinical guideline audit of LLMs with a validated chance comparator.
2. **Partial-identification reporting of the foreign excess, with the specification curve as its display and probabilistic bias analysis beside the tipping point (strands 2 and 4).** The paper's central weakness in wording is "the evidence depends on that analysis choice". Bounds make the strict and registered results two ends of one estimand, with one interval; the bias analysis replaces "19 atoms would overturn it" by a distribution conditioned on what the audits measured.

Cheap third: the score-free feasibility bound for RQ3 (strand 5). Negative conclusion of strand 3: no estimator makes the AI-audited correction independent; only a human-labelled sample does.

## 9. Entries to add to `manuscript/references.yaml` (not added; none checked)

Author initials must come from `scripts/verify_citations.py`, not from this list.

| Suggested key | Authors (as returned by the API) | Year | Venue | Id |
| --- | --- | --- | --- | --- |
| tenenbein1970double | Tenenbein | 1970 | J Am Stat Assoc 65(331):1350-1361 | 10.1080/01621459.1970.10481170 |
| elias2007targetdecoy | Elias, Gygi | 2007 | Nat Methods 4(3):207-214 | 10.1038/nmeth1019 |
| barber2015knockoffs | Barber, Candès | 2015 | Ann Stat 43(5):2055-2085 | 10.1214/15-aos1337 |
| keich2019averaging | Keich, Tamura, Noble | 2019 | J Proteome Res 18(2):585-593 | 10.1021/acs.jproteome.8b00802 |
| keich2018incomplete | Keich, Noble | 2018 | J Am Stat Assoc 113(523):973-982 | 10.1080/01621459.2017.1375931 |
| wen2025entrapment | Wen, Freestone, Riffle, MacCoss, Noble, Keich | 2025 | Nat Methods 22(7):1454-1463 | 10.1038/s41592-025-02719-x |
| lipsitch2010negative | Lipsitch, Tchetgen Tchetgen, Cohen | 2010 | Epidemiology 21(3):383-388 | 10.1097/ede.0b013e3181d61eeb |
| schuemie2014calibration | Schuemie, Ryan, DuMouchel, Suchard, Madigan | 2014 | Stat Med 33(2):209-218 | 10.1002/sim.5925 |
| canay2017randomization | Canay, Romano, Shaikh | 2017 | Econometrica 85(3):1013-1030 | 10.3982/ecta13081 |
| horowitz2000bounds | Horowitz, Manski | 2000 | J Am Stat Assoc 95(449):77-84 | 10.1080/01621459.2000.10473902 |
| imbens2004partial | Imbens, Manski | 2004 | Econometrica 72(6):1845-1857 | 10.1111/j.1468-0262.2004.00555.x |
| kreider2007reporting | Kreider, Pepper | 2007 | J Am Stat Assoc 102(478):432-441 | 10.1198/016214506000000997 |
| simonsohn2020speccurve | Simonsohn, Simmons, Nelson | 2020 | Nat Hum Behav 4(11):1208-1214 | 10.1038/s41562-020-0912-z |
| steegen2016multiverse | Steegen, Tuerlinckx, Gelman, Vanpaemel | 2016 | Perspect Psychol Sci 11(5):702-712 | 10.1177/1745691616658637 |
| angelopoulos2023ppi | Angelopoulos, Bates, Fannjiang, Jordan, Zrnic | 2023 | Science 382(6671):669-674 | 10.1126/science.adi6000 |
| wacholder1993alloyed | Wacholder, Armstrong, Hartge | 1993 | Am J Epidemiol 137(11):1251-1258 | 10.1093/oxfordjournals.aje.a116627 |
| chen2026partialid | Chen X, Rambachan A, Tamer E | 2026 | arXiv preprint | arXiv 2606.15031 |
| fox2005probabilistic | Fox, Lash, Greenland | 2005 | Int J Epidemiol 34(6):1370-1376 | 10.1093/ije/dyi184 |
| lash2014goodpractices | Lash, Fox, MacLehose, Maldonado, McCandless, Greenland | 2014 | Int J Epidemiol 43(6):1969-1985 | 10.1093/ije/dyu149 |
| kotte2026feasibility | Kotte V | 2026 | arXiv preprint (v3) | arXiv 2606.29054 |
| barber2021limits | Foygel Barber, Candès, Ramdas, Tibshirani | 2021 | Inf Inference 10(2):455-482 | 10.1093/imaiai/iaaa017 |
| einbinder2022labelnoise | Einbinder B-S, Feldman S, Bates S, Angelopoulos AN, Gendler A, Romano Y | 2022 | arXiv preprint | arXiv 2209.14295 |
| carlini2019secretsharer | Carlini N, Liu C, Erlingsson Ú, Kos J, Song D | 2018 | arXiv preprint (published venue not verified) | arXiv 1802.08232 |
| wei2024watermarks | Wei JT-Z, Wang RY, Jia R | 2024 | arXiv preprint | arXiv 2402.10892 |
| razeghi2022frequencies | Razeghi Y, Logan RL, Gardner M, Singh S | 2022 | arXiv preprint | arXiv 2202.07206 |

## 10. Limits of this search

- Keyword search through public APIs; no full texts were read today. Descriptions marked "abs" rest on the abstract; the others on prior knowledge of well-known papers.
- Publication venues of arXiv items (for example USENIX Security, NeurIPS, ICLR) were not verified unless the arXiv record states them; cite the arXiv id or verify the venue.
- Preprints from 2026 (Kotte; Yu and Liu; Chen, Rambachan and Tamer; Ansari) are not peer reviewed as far as the records show.
- tapchiyhocvietnam.vn: two queries returned no result, one timed out. Incidental new Vietnamese medical records seen in DataCite, not relevant to methods and not read: arXiv 2612.32104 (Vietnamese medical vision-language benchmark, 2026-12-22), arXiv 2608.29890 (En-ViMedNER).
- Numbers quoted from this project's reviews (κ = 0.07, record recall, "19 atoms") are as written in `review/jamia_2026-12-16/blind_review.md`; I did not recheck them against `results/numbers.json`.
