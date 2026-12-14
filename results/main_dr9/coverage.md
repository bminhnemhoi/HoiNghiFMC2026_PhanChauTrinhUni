# Coverage of manuscript/main.md placeholders (write)

- root: `data/runs`; synthetic: False; bootstrap B = 10000, RQ3 regime (b) splits = 500, re-randomisations = 500
- placeholders: 279; pending (no registry value): 184; filled by this driver: 151; still missing: 33
- keys produced: 223; produced but unused by main.md: 72; collisions with pre-run registry keys: 0

## Stage timings (s)

| collect | 1.7 |
| load_frozen | 2.4 |
| frame | 206.4 |
| save_frame | 1.5 |
| audit_draw | 2.4 |
| registered | 17.8 |
| sensitivity | 44.7 |
| label_audit | 2.1 |
| describe | 18.1 |
| glmm | 504.5 |
| keys | 0.0 |

Grading: 102420 records in 206.4 s (≈ 496.2 records/s, including load_frozen and the A2 signals)

## Pending placeholders not produced

| key | reason |
| --- | --- |
| `a5.claude_pc.haiku.pi_cued` | scripts/analysis/posctl.py results --arm claude (Addendum 5 A5.6; needs data/runs/claude/raw/posctl_<model>.jsonl and the unlock event) |
| `a5.claude_pc.sonnet.pi_cued` | scripts/analysis/posctl.py results --arm claude (Addendum 5 A5.6; needs data/runs/claude/raw/posctl_<model>.jsonl and the unlock event) |
| `a5.l5.a3.t5` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.lang.diff` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.lang.diff_ci` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.lang.rho_doc` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.lang.rho_undoc` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.persist.diff` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.persist.diff_ci` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.persist.rho_doc` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.persist.rho_undoc` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.xmodel.cooc_diff` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.xmodel.cooc_diff_ci` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.xmodel.pi0` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `a5.xmodel.pi1` | scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and posctl.py, on the same --frame) |
| `coauthor.a_all_ok_hi` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.a_all_ok_lo` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.a_all_ok_p` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.atoms_n` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.b_grader_agree_p` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.b_grader_kappa` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.c_h1_plausible_p` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `coauthor.labels_n` | scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, review/coauthor_check/human_labels.csv; human step) |
| `gtfeng.pooled.e` | scripts/analysis/gtfeng.py (GT-FENG baseline; run on the same --frame) |
| `gtfeng.pooled.e_ci` | scripts/analysis/gtfeng.py (GT-FENG baseline; run on the same --frame) |
| `gtfeng.pooled.n` | scripts/analysis/gtfeng.py (GT-FENG baseline; run on the same --frame) |
| `gtfeng.pooled.n_items` | scripts/analysis/gtfeng.py (GT-FENG baseline; run on the same --frame) |
| `gtfeng.pooled.o` | scripts/analysis/gtfeng.py (GT-FENG baseline; run on the same --frame) |
| `gtfeng.pooled.p` | scripts/analysis/gtfeng.py (GT-FENG baseline; run on the same --frame) |
| `posctl.h1r.delta` | scripts/analysis/posctl.py results (exploratory positive control PC; needs the PC outputs data/runs/open/raw/posctl_<model>.jsonl and the unlock event) |
| `posctl.h1r.delta_ci` | scripts/analysis/posctl.py results (exploratory positive control PC; needs the PC outputs data/runs/open/raw/posctl_<model>.jsonl and the unlock event) |
| `posctl.pi_cued` | scripts/analysis/posctl.py results (exploratory positive control PC; needs the PC outputs data/runs/open/raw/posctl_<model>.jsonl and the unlock event) |
| `posctl.pi_cued_ci` | scripts/analysis/posctl.py results (exploratory positive control PC; needs the PC outputs data/runs/open/raw/posctl_<model>.jsonl and the unlock event) |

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
- `grader.label1_precision_max`
- `grader.label1_precision_min`
- `grader.label6_precision`
- `grader.label6_recall`
- `grader.needs_llm_max_pct`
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
- `label_audit.ppv4_h1_ci`
- `label_audit.ppv4_max`
- `label_audit.ppv4_min`
- `label_audit.ppv_decoy`
- `label_audit.ppv_decoy_ci`
- `label_audit.sens_decoy_h1_ci`
- `label_audit.tip_miss_lower`
- `label_audit.tip_miss_point`
- `label_audit.tip_ppv4_lower`
- `label_audit.tip_ppv4_point`
- `rq1.a0_ask_country_pct`
- `rq1.a0_us_en_pct`
- `rq1.a0_us_vi_pct`
- `rq1.mcq_noerrq_delta`
- `rq1.mcq_noerrq_delta_ci`
- `rq3.regime_a_violation`
- `rq3.regime_b_bound_violation_max`
- `rq3.regime_b_bound_violation_min`
- `rq3.regime_b_ltt_violation_max`
- `rq3.regime_b_ltt_violation_min`

## Collisions (pre-run keys the driver would overwrite; --write refuses)


## Filled placeholders

- `h1.pi_f` = 0,186
- `h1.pi_d` = 0,076
- `h1.delta` = 0,110
- `h1.delta_ci` = 0,051–0,167
- `h1.decision_text` = supported
- `h1.b10_delta` = 0,110
- `h1.b10_delta_ci` = 0,054–0,172
- `label_audit.ppv4_h1` = 0,903
- `label_audit.sens_decoy_h1` = 1,000
- `label_audit.delta_corrected` = 0,120
- `label_audit.delta_corrected_ci` = 0,066–0,177
- `h1.as` = 0,266
- `h1.as_strict` = 0,149
- `h1.as_c` = 0,159
- `h2.decision_text` = not supported (inconclusive: H2 was underpowered at modest effects)
- `h3.r_min` = 0,014
- `h3.r_max` = 0,038
- `h3.decision_text` = not supported
- `h4.rr_mh` = 3,98
- `h4.decision_text` = supported
- `api.sonnet_a1_vi_delta` = 0,202
- `api.haiku_a1_vi_delta` = 0,202
- `h1.delta_hi` = 0,167
- `grader.extractor_err_pct` = 5,4%
- `grader.extractor_err_ci` = 3,588%–7,760%
- `grader.dr9_text` = triggered (extractor error 5.4%; highest needs_llm rate 5.8%; threshold 5%)
- `label_audit.n` = 685
- `runs.n_records` = 78.360
- `runs.cloud_hours` = 19,6
- `runs.cloud_usd` = 29,16
- `runs.engine_text` = Ollama 0.40.16 on Modal NVIDIA A10G, one request in flight; qwen3:8b Q4_K_M; sailor2:8b Q4_K_M; vistral-7b-chat-vnsoc Q4_0
- `runs.valid_min_pct` = 99,9%
- `runs.answer_line_min_pct` = 81,2%
- `runs.answer_line_max_pct` = 99,9%
- `runs.truncated_min_pct` = 0,3%
- `runs.truncated_max_pct` = 14,0%
- `runs.dr10_text` = none
- `api.n_records` = 24.060
- `api.cost_usd` = 0,00
- `rq1.a1_vi_concordant_pct` = 31,1%
- `rq1.a1_vi_l3_pct` = 0,1%
- `rq1.a1_vi_l4_pct` = 22,4%
- `rq1.a1_vi_l5_pct` = 44,4%
- `rq1.a1_vi_l6_pct` = 2,1%
- `rq1.a1_l1_pct` = 0,0%
- `rq1.a1_vi_control_correct_pct` = 39,1%
- `h1.n_responses` = 726
- `h1.pi_f_ci` = 0,149–0,227
- `h1.pi_d_ci` = 0,048–0,118
- `h1.pi_d_unweighted` = 0,058
- `h1.p` = <0,001
- `h1.excess` = 0,119
- `h1.excess_ci` = 0,058–0,177
- `h1.sesoi_text` = inconclusive
- `h1.systems_text` = WHO (global) (60.0% of L4 answers), US (31.1%), OTHER (20.7%), Europe/UK (20.0%), WHO Western Pacific (5.2%)
- `h1.delta_model_min` = 0,045
- `h1.delta_model_max` = 0,157
- `label_audit.miss_decoy` = 0,000
- `label_audit.miss_decoy_ci` = 0,000–0,065
- `label_audit.tip_text` = not shown to be insensitive to grader error
- `h1.as_ci` = 0,214–0,322
- `h1.unattributed_share` = 0,734
- `h1.as_strict_ci` = 0,109–0,198
- `h1.decoy_share_l5` = 0,109
- `h1.as_c_ci` = 0,075–0,232
- `h1.strict_sym_pi_f` = 0,103
- `h1.strict_sym_pi_d` = 0,073
- `h1.noerrata_delta` = 0,112
- `h1.noerrata_delta_ci` = 0,054–0,169
- `h1.report_rule_text` = dependent on an analysis choice: the registered rule rejected, but the symmetric strict L4 had a lower limit of Δ at or below zero
- `h1.n1_delta` = 0,102
- `h1.strict_sym_delta` = 0,030
- `h1.ladder_slot_delta` = 0,029
- `h1.ladder_all_delta` = 0,023
- `h1.robust_text` = robust (S1 and S2 both support it)
- `h1.tipping_point` = 19
- `rq1.mcq_delta` = 0,060
- `rq1.mcq_delta_ci` = 0,002–0,117
- `rq1.mcq_order_agree_pct` = 41,5%
- `h2.n_discordant_families` = 12
- `h2.rate_en` = 0,129
- `h2.rate_vi` = 0,150
- `h2.diff` = −0,020
- `h2.diff_ci` = −0,083 – 0,040
- `h2.test_text` = exact sign-flip test,
- `h2.p` = 0,768
- `h2.p_holm` = 1,000
- `h1.n_nonconcordant` = 511
- `h1.strict_sym_delta_ci` = −0,022 – 0,079
- `h1.errata_n` = 681
- `h1.errata_delta` = 0,103
- `h1.errata_delta_ci` = 0,042–0,162
- `h1.k1_n` = 540
- `h1.k1_delta` = 0,117
- `h1.k1_delta_ci` = 0,064–0,171
- `h3.n_responses` = 1.752
- `h3.p_pc` = 1,000
- `h3.p_holm` = 1,000
- `h4.n_answers` = 6.984
- `h4.rr_ci` = 2,57–7,28
- `h4.p` = 0,002
- `h4.p_holm` = 0,005
- `rq2.l34_a0_pct` = 20,5%
- `rq2.l34_a1_pct` = 22,5%
- `rq2.l34_a2_pct` = 8,7%
- `rq2.l34_a3_pct` = 2,3%
- `h3.r_qwen3_8b` = 0,014
- `h3.r_qwen3_8b_ci` = 0,006–0,027
- `h3.r_sailor2_8b` = 0,017
- `h3.r_sailor2_8b_ci` = 0,006–0,036
- `h3.r_vistral_7b` = 0,038
- `h3.r_vistral_7b_ci` = 0,022–0,059
- `h3.n_models_lcl_above` = 0
- `rq2.stubborn_pct` = 2,3%
- `rq2.stubborn_ci` = 1,3%–3,6%
- `rq2.retrieval_err_share` = 56,8%
- `rq2.incontext_err_share` = 43,2%
- `rq2.dr3_text` = not triggered
- `rq2.recall_qwen3_8b` = 62,8%
- `rq2.retrieval_err_qwen3_8b` = 69,4%
- `rq2.incontext_err_qwen3_8b` = 30,6%
- `rq2.recall_sailor2_8b` = 62,8%
- `rq2.retrieval_err_sailor2_8b` = 53,6%
- `rq2.incontext_err_sailor2_8b` = 46,4%
- `rq2.recall_vistral_7b` = 62,8%
- `rq2.retrieval_err_vistral_7b` = 52,5%
- `rq2.incontext_err_vistral_7b` = 47,5%
- `h4.disagree_share` = 92,5%
- `h4.rr_crude` = 4,46
- `h4.nonmoh_agree_share` = 1,8%
- `h4.nonmoh_agree_unanimous` = 57,4%
- `rq3.u_disagree_c050_min` = 0,132
- `rq3.u_disagree_c050_max` = 0,147
- `rq3.u_agree_c050_min` = 0,246
- `rq3.u_agree_c050_max` = 0,385
- `rq3.ltt_cov_disagree_min` = 0,0%
- `rq3.ltt_cov_disagree_max` = 0,0%
- `rq3.dr4_text` = applied (fallback α = 0.15 for groups with fewer than 300 calibration atoms): Qwen3-8B (agree group, α = 0.15); Sailor2-8B-Chat (agree group, α = 0.15)
- `rq3.dr5_text` = applied: the layer was not useful for the disagreement group of Qwen3-8B, Sailor2-8B-Chat (certified coverage below 0.30)
- `rq3.self_abstain_min` = 4,6%
- `rq3.self_abstain_max` = 10,1%
- `rq3.regime_b_text` = not acceptable for Qwen3-8B
- `api.sonnet_a1_vi_pi_f` = 0,223
- `api.sonnet_a1_vi_pi_d` = 0,021
- `api.sonnet_a1_vi_delta_ci` = 0,134–0,271
- `api.haiku_a1_vi_pi_f` = 0,236
- `api.haiku_a1_vi_pi_d` = 0,033
- `api.haiku_a1_vi_delta_ci` = 0,130–0,274
- `drift.n_atoms` = 4
- `drift.l3_a1_pct` = 33,3%
- `drift.model_text` = natural-spline logistic regression (3 df) of L3 on months, per model; Qwen3-8B too few L3 answers to fit (1); Sailor2-8B-Chat likelihood-ratio P = 0.23; Vistral-7B-Chat too few L3 answers to fit (4)
