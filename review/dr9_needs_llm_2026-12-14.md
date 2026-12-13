# DR9 after the unlock event: needs_llm above 5% (14/12/2026)

Prepared by the AI assistant from `data/processed/analysis_main/frame.parquet` (frozen grader, code 1.3.5) after the
unlock event of 13/12/2026 23:44:46 (D87). Counts only; no model output is quoted here or copied into tests.

## Trigger

DR9 input (`results_main.needs_llm_rates`: short greedy answers without error, n = 55,546):

| Model | needs_llm |
|---|---|
| Sailor2-8B-Chat | 6.0% |
| Claude Haiku 5.5 | 5.2% |
| Claude Sonnet 5.5 | 3.7% |
| Vistral-7B-Chat | 3.6% |
| Qwen3-8B | 3.0% |

By language: EN 5.1%, VI 3.5% (open models only: EN 4.9%, VI 3.5%). Sailor2 exceeds 5% with or without the Claude arm,
so DR9 applies as registered: fix the extractor from self-written cases, increment grader_version, regrade, report both
versions with the corrected one primary; the model is not excluded.

## Why the flagged answers need extraction

| Model | flagged | no answer line, cut at the token limit | answer line present, no value read on it |
|---|---|---|---|
| Sailor2-8B-Chat | 672 | 246 | 416 (184 of them also cut at the limit) |
| Claude Haiku 5.5 | 577 | 6 | 571 |
| Vistral-7B-Chat | 404 | 151 | 66 (plus 183 without an answer line, complete) |
| Qwen3-8B | 333 | 7 | 325 |
| Claude Sonnet 5.5 | 406 | 1 | 404 |

430 of the 672 Sailor2 answers (64%) stopped at the token limit (`finish_reason = length`). No extractor change can
recover a value the model never wrote, so the Sailor2 rate cannot be brought under 5% by fixing the extractor.

## Extractor faults found (candidates for the DR9 fix)

1. **Answer-line abstentions worded as "the source does not state it"** ("not stated in the excerpts", "not specified",
   "không xác định được từ tài liệu"). The registered rule labels an abstaining answer line 6, but the abstention
   pattern does not cover this wording, so the grader falls back to the body. Affected: 1,522 short answers
   (Haiku 836, Sonnet 652, open models 34); 333 are flagged needs_llm, 728 already carry a label 1–5 read from the
   body and 461 already carry label 6. Fixing it lowers needs_llm to Haiku 3.5%, Sonnet 2.4% and leaves Sailor2 at 6.0%.
2. **An answer keyword followed by the SOURCE line** ("ANSWER:" alone, then "SOURCE: [P2] … pp. 119–120"): the
   source line is read as the answer, and its page numbers can be read as values. Affected: 22 answers, none flagged
   needs_llm; 17 carry label 5.

Not treated as extractor faults: an answer line ending in a heading (174 answers) and an answer line whose value is of
another kind than the atom's (rule of grader 1.3.4, registered). Both are left to the LLM extractor, as registered.

## Options (decision for the author)

- **A (recommended).** Grader 1.4.0 fixes faults 1 and 2 only, with self-written test cases; regrade everything with
  1.3.5 and 1.4.0; 1.4.0 primary, 1.3.5 reported alongside; state prominently that Sailor2 stays above 5% because of
  truncated outputs. Cost: a second grader module (1.3.5 stays hash-registered and runnable), about one working
  session.
- **B.** Declare the DR9 fix ineffective for the trigger (truncation), keep 1.3.5 as the only grader, report the
  trigger, the cause and fault 1 as a limitation with its count. Faster, but registered DR9 asks for the fix.

In both options the LLM extraction of all 4,602 flagged responses is needed (frozen version); it is done (next section).

## Second trigger: extractor check (14/12/2026)

LLM extraction of all 4,602 flagged responses with the fixed prompt `scripts/workflows/prompts/answer_extraction.md`
(116 lots, one AI agent each; 854 empty strings). Extractor check as registered (Addendum 4 §14, seed 20261128):
500 extracted responses of the open models outside the grader-validation atoms, stratified by language, model and
condition; passes A and B independently, then an AI referee on disagreements.

- Passes A and B agreed on 486 of 500 items (Cohen's kappa 0.726); the referee decided 14 (7 wrong).
- Extraction errors: 27 of 500 (5.4%). By language: VI 12 of 174 (6.9%), EN 15 of 326 (4.6%).
  By model: Sailor2-8B-Chat 20 of 252, Qwen3-8B 5 of 64, Vistral-7B-Chat 2 of 184.
- DR9 therefore applies on the extractor error too (overall and VI above 5%).

Typical errors named by the referee: part of a list or regimen copied (later steps or items of equal standing left
out), an option the model rejected copied with the chosen one, and text copied from a truncated answer that did not
answer the question (should be empty).

These numbers are AI checks (no human); they are reported as such.
