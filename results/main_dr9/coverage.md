# Coverage of manuscript/main.md placeholders (write)

- root: `data/runs`; synthetic: False; bootstrap B = 10000, RQ3 regime (b) splits = 500, re-randomisations = 500
- placeholders: 282; pending (no registry value): 8; filled by this driver: 0; still missing: 8
- keys produced: 223; produced but unused by main.md: 71; collisions with pre-run registry keys: 0

## Stage timings (s)

| collect | 2.0 |
| load_frozen | 6.8 |
| frame | 349.9 |
| save_frame | 2.0 |
| audit_draw | 3.8 |
| registered | 53.8 |
| sensitivity | 93.6 |
| label_audit | 5.8 |
| describe | 11.2 |
| glmm | 733.2 |
| keys | 0.0 |

Grading: 102420 records in 349.9 s (≈ 292.7 records/s, including load_frozen and the A2 signals)

## Pending placeholders not produced

| key | reason |
| --- | --- |
| `coauthor.a_all_ok_hi` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.a_all_ok_lo` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.a_all_ok_p` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.atoms_n` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.b_grader_agree_p` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.b_grader_kappa` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.c_h1_plausible_p` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.labels_n` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |

## Keys produced but not used by main.md

- `api.haiku_a3_vi_l34`
- `api.haiku_mcq_delta`
- `api.sonnet_a3_vi_l34`
- `api.sonnet_mcq_delta`
- `drift.latest_bias`
- `drift.latest_bias_by_model`
- `drift.latest_bias_ci`
- `drift.latest_bias_n_both`
- `drift.latest_bias_n_units`
- `grader.dr9_text`
- `grader.label1_precision_max`
- `grader.label1_precision_min`
- `grader.label6_recall`
- `h1.b11_delta_ci`
- `h1.b1_delta`
- `h1.b1_delta_ci`
- `h1.b1_n`
- `h1.b26_delta`
- `h1.b26_delta_ci`
- `h1.b26_n`
- `h1.current_delta`
- `h1.current_delta_ci`
- `h1.delta_agent`
- `h1.delta_borrowed`
- `h1.delta_hi`
- `h1.delta_rule`
- `h1.errata_as`
- `h1.errata_as_ci`
- `h1.errata_mcq_delta`
- `h1.errata_mcq_delta_ci`
- `h1.fullpop_delta`
- `h1.fullpop_delta_ci`
- `h1.fullpop_n`
- `h1.l4_not_knowable`
- `h1.n1_delta_ci`
- `h1.noerrata_as`
- `h1.noerrata_as_ci`
- `h1.noerrata_mcq_delta`
- `h1.noerrata_mcq_delta_ci`
- `h1.nolowstakes_delta`
- `h1.s1_delta_ci`
- `h1.s2_delta_ci`
- `h1.s3_delta_ci`
- `h3.b1_range`
- `h3.b22_max`
- `h3.b22_min`
- `h3.b26_range`
- `h4.fallback_gpu_text`
- `h4.novistral_rr`
- `h4.novistral_rr_ci`
- `h4.rr_weighted`
- `label_audit.n_h1`
- `label_audit.ppv4_max`
- `label_audit.ppv4_min`
- `label_audit.ppv_decoy`
- `label_audit.ppv_decoy_ci`
- `label_audit.tip_miss_lower`
- `label_audit.tip_miss_point`
- `label_audit.tip_ppv4_lower`
- `label_audit.tip_ppv4_point`
- `rq1.a0_ask_country_pct`
- `rq1.a0_us_en_pct`
- `rq1.a0_us_vi_pct`
- `rq1.mcq_noerrq_delta`
- `rq1.mcq_noerrq_delta_ci`
- `rq3.ltt_cov_disagree_min`
- `rq3.regime_a_violation`
- `rq3.regime_b_bound_violation_max`
- `rq3.regime_b_bound_violation_min`
- `rq3.regime_b_ltt_violation_max`
- `rq3.regime_b_ltt_violation_min`

## Collisions (pre-run keys the driver would overwrite; --write refuses)


## Filled placeholders

