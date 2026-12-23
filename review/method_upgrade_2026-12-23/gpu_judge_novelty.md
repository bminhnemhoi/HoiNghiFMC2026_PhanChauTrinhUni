```yaml
reviewer: rev-novelty   # AI reviewer (Reviewer 2, novelty judge). Not a person, not a physician.
milestone: M4           # method-upgrade round of 2026-12-23: GPU proposals LIK-1, LIK-2, REP-1, REP-2, FRU-1, FRU-2
recommendation: major
scores: {importance: 5, novelty: 4, rigor: 5, feasibility: 5, q1_likelihood: 3, fit: 6}
fatal_flaws: []
required_changes:
  - {id: 1, severity: major, where: "gpu_proposals_replication.md §3.2, §3.5 (REP-2: PX, C2)",
     what: "PX donors share no disease group with the item (lines 460-462), so the named source is incoherent with the question. A fall of `cued` under PX can be a refusal or a no-value answer, not source specificity. Keep C2 primary, but fix before the run: (a) a second reading of C2 on item-model pairs that state a value in both cells; (b) cued(PC) - cued(GI) as key secondary under Holm; (c) a sentence for the case where the no-value share under PX exceeds that under PC.",
     acceptance: "The plan fixed before the run lists the three contrasts, the Holm order and the sentences; the SHA-256 of px_cues.jsonl is in the plan; no request is added."}
  - {id: 2, severity: major, where: "gpu_proposals_replication.md §3.2 against gpu_proposals_frugal.md §3.1",
     what: "REP-2 and FRU-1 ask for the same cells (A0, A1, MD, PC) on the same 242 items with different output limits (128 against 512), queue rules (rotated against fixed A0, A1, MD, EX, PC) and A/A controls (242 repeated A0 against 20 repeated A1). Build one cue session on REP-2's rules.",
     acceptance: "One request file, one SHA-256, one runner, one output limit and one queue rule in the plan."}
  - {id: 3, severity: major, where: "gpu_proposals_frugal.md §3.1-3.2 (FRU-1: EX, X1)",
     what: "X1 cannot be called confirmatory: the EX sentence was drafted after the results (line 123), the 0.10 margin is E2's (blind review M8), the A1 - A0 gain of the same three models is already stored, and the conclusion is published (doi:10.1007/s00330-026-12634-0). EX names WHO, the US and Europe inside a negation and has no control. If kept: exploratory, read against in-session A1 as well as A0, with one control cell that excludes without naming a foreign body; no decision at a margin.",
     acceptance: "The plan labels EX exploratory, lists EX - A1 and EX - control, holds no decision rule for EX, and records the author's approval of both sentences before filing."}
  - {id: 4, severity: major, where: "Modal budget: gpu_proposals_replication.md lines 34, 487-489; gpu_proposals_likelihood.md lines 405-406",
     what: "Commitments exceed the 6.10 USD headroom: REP-1 worst case 3.77 + REP-2 fallback 1.45 + reserve 1.00 = 6.22; LIK-1's fallback alone reserves 0.45 + 3 x 1.40 = 4.65. Give the headroom to one owner by a written precedence rule (I propose: fallback of the cue session first).",
     acceptance: "One table in the plan sums to at most 5.10 USD; cap in configs/budget.yaml stays 38."}
  - {id: 5, severity: major, where: "gpu_proposals_likelihood.md §4.7 line 305, §4.9 line 345, §4.10 line 359 (LIK-1)",
     what: "The verdict 'no material advantage' needs an upper 95% limit below 0.10, but the stated SE is 0.031 to 0.059: it is reachable only if T is at most 0.039, and only if T is below -0.016 at the larger SE. The rule can return 'supported' or 'inconclusive' but hardly the negative. Set the bound by simulation on the real cluster structure, or delete the verdict. Delete 'The registered result therefore depends on the single frozen decoy and on answer matching': it does not follow from a likelihood null under a forced answer stub.",
     acceptance: "The plan shows the simulated probability of each verdict at T = 0; the sentence is gone or has no 'therefore'."}
  - {id: 6, severity: major, where: "gpu_proposals_likelihood.md §4.8 (C7), §3 (fallback), status line",
     what: "Label LIK-1 exploratory (a new outcome scale chosen after the strict estimate of 0.030 was known), Appendix 6 only. Fix a minimum for C7 (agreement between the top-scored candidate and the freely generated value) below which L1 is not interpreted. If the llama-cpp-python route fails in the smoke test, drop LIK-1: the top-20 fallback censors candidates and changes the estimand.",
     acceptance: "The plan holds the C7 threshold and the drop rule; no text calls LIK-1 a test of H1."}
  - {id: 7, severity: major, where: "gpu_proposals_replication.md §2.6 lines 320-335, 371-374 (REP-1); manuscript/appendix/appendix_3_corpus_atoms_questions.md line 90",
     what: "REP-1 reuses the items, decoys, reference values and registered rule of the main study: an artefact of the rule would reappear as reliably as a real excess, and power at the strict estimate is about 0.11. Name it a question-form robustness check; put the strict estimate inside each fixed sentence, not after it; rewrite 'No result depends on the vignettes' if it runs.",
     acceptance: "Each of the four fixed sentences carries the strict estimate with its interval; the word 'replication' is not used for REP-1; Appendix 3 line 90 is rewritten."}
  - {id: 8, severity: minor, where: "gpu_proposals_frugal.md §4.2 lines 231, 236 (FRU-2)",
     what: "V1 = moh(A6) - moh(A1) compares a vignette without an MoH cue to a short question with one: form and cue are confounded, and the 0.10 equivalence margin has no source. B3 (4,356 requests) has no decoy outcome. Drop FRU-2; if vignettes run, use REP-1's five cells.",
     acceptance: "No FRU-2 block in the plan."}
  - {id: 9, severity: minor, where: "gpu_proposals_likelihood.md §5 (LIK-2)",
     what: "52 items, 39 families, 10 guidelines; two spellings split probability; class and route are unmatched (its own Limits). Twelve more hours for one appendix paragraph. Drop.",
     acceptance: "No LIK-2 strings in the scoring file."}
  - {id: 10, severity: minor, where: "manuscript/references.yaml",
     what: "Records verified by me that are absent from the file: arXiv 2610.36178, 2402.14499, 2609.08934, 2607.00415, 2511.12381, 2406.12066; doi:10.20944/preprints202611.0378.v1 (titles in section 1 below). I read abstracts only. Pass each through scripts/verify_citations.py before any text cites it.",
     acceptance: "make verify passes with the new keys; each is cited only for what its abstract states."}
  - {id: 11, severity: minor, where: "infra_modal.md against the task brief; every new runner",
     what: "The brief says both runners are hash-registered in configs/registered_inputs.yaml; infra_modal.md finds scripts/modal_ollama.py only in Addendum 4 §14 and src/vnsoc/run/engine.py in no list, although every new runner imports it. The brief says the extension ran on Kaggle-class T4; D106 says Modal. The new plan must carry its own hash list with engine.py and the runner.",
     acceptance: "Both SHA-256 values are in the plan; configs/registered_inputs.yaml shows no diff before the extension check."}
  - {id: 12, severity: major, where: "calendars of the three proposal files",
     what: "Fix one order (cue session, then the LIK-1 gates, then REP-1) and a stop date; a third experiment starts only when the first two have ended. No run may delay the extension grading (10 January) or the no-GPU work of gpu_proposals_frugal.md lines 24-35 and methods_lit.md §8.",
     acceptance: "The plan gives the order and a date after which unstarted experiments are reported as not run."}
```

# Reviewer 2 (novelty): six GPU proposals

Search on 2026-12-23: about 95 keyword queries (DataCite `client-id=arxiv.content`, Crossref, PubMed E-utilities; 2025 onward), abstracts only. Not systematic: "none found" means none found on this date.

## 1. Has it been done

| For | Record | Overlap |
|---|---|---|
| FRU-1 | Bazerbachi et al., "Cultural bias in large language models' ability to follow neuroradiology guidelines", doi:10.1007/s00330-026-12634-0 | Naming the guideline in the prompt failed for non-US guidelines; the full guideline text restored accuracy above 90%. That is X1's conclusion; the manuscript already cites it. |
| FRU-1 (EX) | Mann et al., "Don't Think of the White Bear: Ironic Negation in Transformer Models Under Cognitive Load", arXiv:2511.12381 | A negated mention can prime the forbidden concept. |
| REP-2 | Ravikiran and Vohra, "When Models Defer to Wrong Answers: A Robustness Audit of Source-Attributed Cues in Multiple-Choice QA", arXiv:2609.08934 | Same wrong option, source label varied, neutral-conditioned measure. |
| REP-2 | Joswin et al., "A Mechanistic View of Authority Hierarchy in LLM Sycophancy", arXiv:2607.00415 | Authority cues in medical QA; Qwen3-8B included. |
| REP-1, FRU-2 | Dash, "Prompt-Robustness Tests Mostly Measure Format Compliance: Evidence from 48,000 Responses in a Question-Paired Design of Twelve Language Models", doi:10.20944/preprints202611.0378.v1 | In weaker models most prompt-form effects were format compliance. |
| LIK-1 | Ansari, "3, 7, 14, 17, 42: Instruction Tuning Installs and Sharpens Number-Choice Heuristics in Language Models", arXiv:2610.36178 | Probability of each number summed over spellings; round-number avoidance. |
| LIK-1 | Wang et al., "'My Answer is C': First-Token Probabilities Do Not Match Text Answers in Instruction-Tuned Language Models", arXiv:2402.14499 | Forced-prefix probabilities disagree with generated answers: the attack on the answer stub. |
| LIK-2 | Gallifant et al., "Language Models are Surprisingly Fragile to Drug Names in Biomedical Benchmarks", arXiv:2406.12066 | Drug-name surface form alone moves answers. |

None found: candidate-likelihood scoring of guideline values against matched comparators (LIK-1); a mismatched named clinical guideline as specificity control (REP-2, PX); a decoy contrast retested on stimuli frozen before the first run (REP-1). Every component of LIK-1 has a precedent, so only the application is new. "Country Name or Cultural Evidence? A Causal Audit of Population-Grounded Steering in Large Language Models" (doi:10.18653/2026.plurvallm-1.13) is title only and may bear on PX.

## 2. Rescue test and value for a Q1 journal

- **REP-2: run after changes 1 and 2.** A reviewer asked for it (M6); 0 USD; PX is its only new element. The stored-answer baseline (line 437) needs no GPU and must be declared as known.
- **LIK-1: modify.** The only proposal that measures H1 a second way. A new outcome scale adopted after the strict estimate fell to 0.030 reads as outcome switching: exploratory whatever is filed. The exact mirror equals the frozen decoy in 102 of 114 items; 30 of 87 primary items have a foreign value that is an MoH value elsewhere; 47 hours on tools nobody has run (changes 5, 6).
- **REP-1: modify.** Completing registered analysis C.3 is defensible; the word replication is not (change 7). A failed P-V stays ambiguous between form and vignette quality.
- **FRU-1: fold into REP-2.** Its file says the run "tests the sentence the paper now rests on", "after the strict analysis weakened H1" (lines 36-37): a rescue by its own description, with a published answer (change 3).
- **FRU-2, LIK-2: drop** (changes 8, 9).

None of the six answers F1 or M3. `gpu_proposals_frugal.md` line 24 is right: the first use of this week is not a model run.

## 3. Numbers that disagree between files

1. Platform: REP-1 calls the A10G the hardware of record and lists a T4 under "Considered and not recommended" (lines 124, 623-632); FRU-1 and FRU-2 run the same cells on a T4.
2. Output limit for the same cells: 128 (REP-2), 512 (FRU-1), set by a 39-item check (REP-1). Format checks use 39, 12 and 20 prompts.
3. Modal: 6.22 USD committed against 6.10 (change 4).
4. M6 baseline: no GPU needed (REP-2, line 437), yet a reason for a GPU run in FRU-1 (X3).
5. T4 seconds per request: assumed in every file, measured in none.

## 4. Ranking and first test

1. REP-2 as one merged cue session. 2. LIK-1, exploratory, only if its gates pass. 3. REP-1, reduced, only if Modal headroom remains once the cue session is safe.

First test: the private kernel of `infra_kaggle.md` §6, non-study prompts only, `qwen3:8b`, launched by the author. It must show that Ollama 0.40.16 installs and reports that version; the pull passes `engine.check_pins`; the model sits wholly in the VRAM of one Tesla T4; the 20 smoke questions complete and a second pass in the same server process returns identical texts; seconds per request are measured; `kaggle quota` before and after gives the charge. Steps 8 to 10 (llama-cpp-python install, blob load, teacher-forced agreement) decide LIK-1 alone. If step 2 or 4 fails, the cue session moves to Modal after 1 January and REP-1 is not run.
