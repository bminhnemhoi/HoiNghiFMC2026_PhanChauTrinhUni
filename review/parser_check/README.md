# Parser (answer-extractor) check sample — T6.1

`sample.csv` is a byte-identical copy of `review/extractor_check/sample.csv`, kept here because the
implementation plan (task T6.1) names this path. The sample itself was drawn under Addendum 4 §14
(seed 20261128, 500 open-model answers) and audited there: AI passes A and B plus an AI referee, verdicts
in `review/extractor_check/verdicts.csv` (D89). This is an AI audit, not a human check (HG6.2 was assigned to
automated audit by the author's solo/laptop decision of 26/09/2026).

Results: 27/500 extractor errors (5.4%), which triggered DR9 a second time; see D89–D90 and
`review/dr9_needs_llm_2026-12-14.md`.
