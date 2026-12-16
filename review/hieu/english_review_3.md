# Issue #17, mục 9: Đọc soát tiếng Anh Abstract, Results và Discussion (bản nháp sớm)

- **Bản được đọc:** `manuscript/main.md` trên `origin/main`, commit `b21d4ca` (15/12/2026, PR #18, "Manuscript results written under option A'"). Số dòng dưới đây theo bản đó. **Đây là bản nháp sớm:** issue #17 hẹn việc 9 sau khi tác giả chính báo có Kết quả (dự kiến 26–27/12). Kết quả đã có trong `main` từ 15/12, nên tôi làm trước; nếu `main.md` đổi, số dòng và một số mục sẽ lệch (phần "Cách kiểm" cuối tệp cho lệnh kiểm lại).
- **Người phụ trách:** Hiếu (`yuutosolonely`). Bản soát do Claude Code (AI) làm trên máy của Hiếu, cùng cách làm với `english_review_2.md`. Hiếu đọc lại từng mục, sửa hoặc bỏ mục không đồng ý, rồi mới gửi.
- **Cách đọc "bản render".** Phần lớn số và nhiều cụm chữ của Results nằm trong ô `{{khóa}}` của registry (`results/numbers.json`), nên câu hiển thị trên giấy khác câu trong `main.md`. Tôi thay từng ô bằng giá trị `display` (đổi dấu phẩy thập phân sang dấu chấm, đúng như kiểu `|en`) để đọc câu như người đọc bài sẽ thấy. Cột "Gốc" luôn là nguyên văn `main.md` (có ô `{{…}}`); cột "Lý do" ghi bản render khi cần. Bản render đầy đủ không đưa vào repo.
- **Không đụng:** số, ô `{{…}}`, mã (H1–H4, A0–A3, DR…, L1–L6, S1–S3, B.x, (a)–(h)), trích dẫn, nội dung khoa học, và mọi chuỗi do mã phân tích sinh ra. Không sửa `main.md`. Mục nào cần đổi một chuỗi trong registry hay một câu chứa kết luận ghi rõ **Hỏi tác giả**.
- **Mức:** **Nên sửa** = lỗi ngữ pháp, định dạng hay chỗ người đọc dễ hiểu sai; **Tùy chọn** = dễ đọc hơn; **Hỏi tác giả** = cần người viết xác nhận ý, hoặc chạm vào mã, chuỗi registry hay nội dung.
- **Không đo được bằng bản đọc này:** độ đúng của các con số (do mã phân tích và `make verify` bảo đảm; `numbers verify` còn 32 placeholder chưa có khóa, xem `reproduction_report_2.md`), và độ đúng khoa học của diễn giải (xem `reviewer2_results.md`).

## Cập nhật ngày 16/12/2026 (sau khi `main` đi tới `8db7265`)

`main` nhận thêm PR #19, #21 và #22 (Addendum 6, phụ lục, "Abstract within the 450-word limit"). Đối chiếu lại từng mục với `main.md` ở `8db7265`:

| Mục | Tình trạng mới |
| --- | --- |
| R8 | **Đã được sửa ở `main`.** Dòng 296 nay viết "By the registered checks on the decoys, H1 was robust. By the registered rule for extraction and pairing error (B.20), it was not robust: H1 would no longer be supported if the … most influential conflicts were false, and up to … of the … conflicts could be false". Còn lại hai điểm nhỏ: chuỗi `h1.robust_text` vẫn render "robust (S1 and S2 both support it)" và `b20.false_h1` vẫn có thể hiện "70.0" (kiểm lại bản render). |
| D4 | Khóa trong câu gốc đổi từ `rq1.a1_vi_conflict_pct` thành `rq1.a1_vi_concordant_pct` (dòng 393). Đề xuất vẫn đúng khi thay khóa. Ngoài ra dòng 387 (Comparison With Prior Work) nay nói rõ "consistent with missing knowledge as well as with foreign defaults", nên lưu ý trong "Lý do" của D4 đã được giải quyết một phần. |
| R10 | Câu gốc không đổi (vẫn "questions each"); Results dòng 327 thêm câu tách retrieval theo ngôn ngữ ("The split differed by language…"). Đề xuất định dạng "1,409" vẫn áp dụng. |
| Số dòng | Mọi mục từ R13 trở xuống lệch +2 dòng (R13→361, R14 và R15→365, R16→369, D1→381, D2 và D3→383). Nội dung "Gốc" không đổi. |
| A5 | **Vẫn còn.** Abstract Objective vẫn nêu certified abstention; Results và Conclusions của Abstract vẫn không báo kết quả của nó. Abstract nay có 431 từ (đếm bản render, Background đến Conclusions, thay ô bằng "x"), phù hợp với commit "within the 450-word limit". |
| R1–R7, R9, R11–R12, R17–R18, A1–A4, D1–D3 | Câu gốc không đổi; vẫn áp dụng. |

Mô tả "Cách kiểm" ở cuối tệp (27/27 câu gốc) đúng với `b21d4ca`; ở `8db7265` là **25/27** (R8 và D4 cần cập nhật như bảng trên).

## Tóm tắt

| Phần | Số mục | Nổi bật |
| --- | --- | --- |
| A. Abstract | 5 | A5: Mục tiêu hỏi "certified abstention is useful?" nhưng Results/Conclusions của Abstract không trả lời |
| R. Results | 18 | R12 (câu DR4/DR5 lủng củng), R14 (nhãn "A5.x" trùng với "Table A5.1"), R3 (đỉnh cắt cụt theo điều kiện 24.3%, bài ghi 14.0%) |
| D. Discussion | 4 | D1 (cùng cụm "depends on that analysis choice" lặp), D2 (thông điệp "inconclusive" lặp) |

Theo mức: Nên sửa **13**, Tùy chọn **10**, Hỏi tác giả **4** (tổng 27 mục).

**Chưa soát (ngoài phạm vi hay chưa có trong `main.md`):** đoạn "Sample checks by the student co-authors" ở Results (dòng 276) vẫn là khung với 8 khóa `coauthor.*` chưa có trong registry; chỉ khi có số từ HG4.13 mới soát được. Hai ô `<!-- table: … -->` (Table 2, Table 3) chỉ là chỗ giữ chỗ trong `main.md`.

**Điều làm tốt (giữ):** câu "Under an explicit MoH cue…" ở Abstract Conclusions nêu đúng giới hạn "depends on that analysis choice"; Results luôn nêu tập và n cho từng giả thuyết; kết quả âm tính (H2, H3) được báo thẳng; phần exploratory ghi rõ không gộp với mô hình mở.

## Chi tiết

### A1. Abstract (dòng 30) — **Tùy chọn**

- **Gốc:** Of non-MoH answers, {{h1.as|en}} matched a named source ({{h1.as_strict|en}} excluding values the MoH uses elsewhere; {{h1.as_c|en}} after chance correction).
- **Đề xuất:** Of non-concordant answers, {{h1.as|en}} matched a named foreign system or a superseded MoH version ({{h1.as_strict|en}} excluding values the MoH uses elsewhere; {{h1.as_c|en}} after chance correction).
- **Lý do:** Results dùng "non-concordant answers" (dòng 292, Table 4), Methods dòng 216 dùng "non-MoH answers". Hai thuật ngữ cho cùng một mẫu số; chọn một. "A named source" không nói rõ gồm cả bản Bộ Y tế cũ. Mẫu số của Abstract trùng với "attributable share".

### A2. Abstract (dòng 30) — **Hỏi tác giả**

- **Gốc:** H2 (more US-value matches in English) was {{h2.decision_text}};
- **Đề xuất:** H2 (more US-value matches in English) was {{h2.decision_text}};  [chuỗi registry hiện render: "not supported (inconclusive: H2 was underpowered at modest effects)"; đề xuất đổi chuỗi thành "not supported (inconclusive; underpowered for modest effects)"]
- **Lý do:** "H2" lặp ba lần trong một mệnh đề. Chuỗi nằm ở registry (`h2.decision_text`), không nằm trong `main.md`, nên chỉ tác giả đổi được; đề xuất này chạm mã nên để mức Hỏi tác giả. Cùng chuỗi hiện ở Results (dòng 298), Table 4 (ô quyết định H2) và Discussion (dòng 381), nơi nó còn lặp thêm một lần ở câu sau (xem D2).

### A3. Abstract (dòng 30) — **Tùy chọn**

- **Gốc:** at A3, foreign or superseded answers were {{h3.r_min|en}}–{{h3.r_max|en}} (H3 {{h3.decision_text}});
- **Đề xuất:** at A3, foreign or superseded answers were {{h3.r_min|en}}–{{h3.r_max|en}} per model (H3 {{h3.decision_text}});
- **Lý do:** Bản render "0.014–0.038" không nói đơn vị: đó là tỷ lệ theo từng mô hình (Results dòng 325), không phải khoảng tin cậy. Người đọc Abstract dễ hiểu là một khoảng tin cậy.

### A4. Abstract (dòng 30) — **Tùy chọn**

- **Gốc:** Claude arm Δ (exploratory; provider's default decoding; up to {{=1024}} tokens; not directly comparable with the open models' greedy answers): {{api.sonnet_a1_vi_delta|en}} (Sonnet), {{api.haiku_a1_vi_delta|en}} (Haiku).
- **Đề xuất:** In the exploratory Claude arm (provider's default decoding, up to {{=1024}} tokens, not directly comparable with the open models' greedy answers), Δ was {{api.sonnet_a1_vi_delta|en}} (Sonnet) and {{api.haiku_a1_vi_delta|en}} (Haiku).
- **Lý do:** Một câu không có động từ, với dấu ngoặc dài hơn nội dung. Đề xuất giữ đủ ô `{{…}}` và các hằng số.

### A5. Abstract (dòng 26) — **Hỏi tác giả**

- **Gốc:** **Objective:** To measure how often small open-weight models give non-MoH values where MoH and foreign guidance differ, whether these match foreign values more often than a decoy value and persist given the exact MoH passage, and whether certified abstention is useful.
- **Đề xuất:** (không đổi câu; xem lý do)
- **Lý do:** Mục tiêu nêu "whether certified abstention is useful", nhưng phần Results và Conclusions của Abstract không trả lời câu đó: Results chỉ nêu risk ratio 3.98 (H4); Conclusions không nhắc abstention. Kết quả thật (Results dòng 345) là âm tính một phần: lớp chứng nhận tính được cho 2/3 mô hình, Learn-then-Test không chứng nhận độ phủ nào, DR5 áp dụng. Đây là chỗ thiếu của Abstract chứ không chỉ là câu chữ; thêm một câu là thay đổi nội dung nên chuyển tác giả. Cách khác: sửa Objective cho khớp với những gì Abstract báo cáo.

### R1. Results, Data Quality (dòng 274) — **Nên sửa**

- **Gốc:** The answer extractor erred on {{grader.extractor_err_pct|en}} ({{grader.extractor_err_ci|en}}) of {{=500}} checked responses
- **Đề xuất:** (giữ câu; sửa định dạng ô trong registry để cả hai số cùng số chữ số thập phân)
- **Lý do:** Bản render là "5.4% (3.588%–7.760%)": điểm một chữ số thập phân, khoảng ba chữ số. Mọi nơi khác trong bài dùng cùng độ chính xác cho điểm và khoảng ("0.905 (0.848–0.946)"). Nên là "5.4% (3.6%–7.8%)". Hiển thị do `grader.extractor_err_ci` quyết định (mã phân tích).

### R2. Results, Model Runs (dòng 280) — **Tùy chọn**

- **Gốc:** The main runs produced {{runs.n_records|en}} records for the {{frozen.n_requests|en}} planned requests over {{runs.cloud_hours|en}} cloud GPU hours
- **Đề xuất:** The main runs produced {{runs.n_records|en}} records for the {{frozen.n_requests|en}} planned requests in {{runs.cloud_hours|en}} cloud GPU hours
- **Lý do:** "over" trước khoảng thời gian dễ đọc thành "hơn"; "in" rõ hơn. Bản render "78,360 records for the 78,360 planned requests" lặp cùng một số; nếu hai số luôn bằng nhau thì có thể viết "all {{frozen.n_requests|en}} planned requests were answered" (nội dung giữ nguyên, nhưng chỉ đúng khi hai khóa bằng nhau).

### R3. Results, Model Runs (dòng 280) — **Hỏi tác giả**

- **Gốc:** and truncation of short answers from {{runs.truncated_min_pct|en}} to {{runs.truncated_max_pct|en}}
- **Đề xuất:** (giữ câu; thêm "averaged over conditions" nếu đúng)
- **Lý do:** Khóa `runs.truncated_max_pct` (14.0%) được tính theo ô mô hình × ngôn ngữ (`runs_compliance` trong `results_main.py`), gộp mọi điều kiện. Bảng `results/tables/run_qa.csv` theo từng điều kiện cho thấy câu ngắn bị cắt đến 24.3% ở Sailor2-8B A2 tiếng Anh (28.2% ở định dạng `short_sampled`, cũng A2 tiếng Anh) và 17.4% ở A0 tiếng Anh. Hai con số không mâu thuẫn, nhưng người đọc câu "from 0.3% to 14.0%" sẽ không biết đỉnh theo điều kiện cao gần gấp đôi. Tác giả nên nêu cách tính hoặc báo đỉnh theo ô.

### R4. Results, RQ1 (dòng 288) — **Hỏi tác giả**

- **Gốc:** On conflict atoms in Vietnamese, pooled over the open models, {{rq1.a1_vi_concordant_pct|en}} of answers were concordant (L1 or L2), {{rq1.a1_vi_l3_pct|en}} matched a superseded version, {{rq1.a1_vi_l4_pct|en}} matched a foreign value,
- **Đề xuất:** (giữ câu; nêu rõ tập)
- **Lý do:** Đoạn này báo L4 = 22.4% còn đoạn H1 ngay dưới báo π_f = 0.186. Hai số này khác tập (mọi mẩu xung đột có nhãn so với 242 mẩu của tập H1 có mồi) nhưng văn bản không nói. Người đọc sẽ tưởng một trong hai sai. Thêm "(the DR3 set)" hoặc con số n cho từng tập.

### R5. Results, RQ1 (H1) (dòng 290) — **Nên sửa**

- **Gốc:** Foreign matches came from {{h1.systems_text}}, and per model, Δ ranged from {{h1.delta_model_min|en}} to {{h1.delta_model_max|en}}.
- **Đề xuất:** Foreign matches came from {{h1.systems_text}}. Per model, Δ ranged from {{h1.delta_model_min|en}} to {{h1.delta_model_max|en}}.
- **Lý do:** Hai ý không liên quan nối bằng ", and". Bản render của `h1.systems_text` là "WHO (global) (60.0% of L4 answers), US (31.1%), OTHER (20.7%), Europe/UK (20.0%), WHO Western Pacific (5.2%)": hai cặp ngoặc liền nhau, mã "OTHER" viết hoa, và các tỷ lệ cộng lại 137% mà văn bản không giải thích (ghi chú trong registry nói một câu có thể trùng nhiều hệ). Nên thêm "(an answer can match several systems)" vào chuỗi.

### R6. Results, RQ1 (H1) (dòng 290) — **Tùy chọn**

- **Gốc:** The grader failed its held-out validation twice.
- **Đề xuất:** The grader missed its registered validation threshold twice (Data Quality).
- **Lý do:** "Failed" là từ nặng hơn điều Data Quality nói (độ chính xác 0.905, cận dưới dưới 0.85). Dùng lại cách diễn đạt đã dùng ở Data Quality ("missed its threshold") để hai phần khớp nhau.

### R7. Results, RQ1 (reporting rule) (dòng 294) — **Nên sửa**

- **Gốc:** the result is therefore described as {{h1.report_rule_text}}.
- **Đề xuất:** (sửa chuỗi `h1.report_rule_text`: "…the registered rule rejected the null hypothesis, but the symmetric strict L4 had a lower limit of Δ at or below zero")
- **Lý do:** Bản render "the registered rule rejected, but …" thiếu tân ngữ. Tương tự: "Δ was 0.102 at N1, 0.030 with the same parameter, …" dùng nhãn "N1" và "the same parameter" chưa được định nghĩa trong Results; "with the same parameter" thực ra là L4 đối xứng nghiêm ngặt (0.030 trùng giá trị ở Abstract). Nên dùng một tên cho một bậc của thang, ví dụ "N1 (registered L4), strict L4 (same parameter), …".

### R8. Results, RQ1 (robustness) (dòng 296) — **Nên sửa**

- **Gốc:** By the registered checks S1 and S2, H1 was {{h1.robust_text}}, and the tipping point was {{h1.tipping_point|en}} atoms against a plausible number of false conflicts of {{b20.false_h1|en}};
- **Đề xuất:** By the registered checks S1 and S2, H1 was {{h1.robust_text}}, and the tipping point was {{h1.tipping_point|en}} atoms against a plausible number of false conflicts of {{b20.false_h1|en}};  [sửa: bỏ "(S1 and S2 both support it)" trong chuỗi `h1.robust_text`; hiển thị 70 thay vì 70.0]
- **Lý do:** Chuỗi render "robust (S1 and S2 both support it)" lặp ý của vế đầu. "70.0" là số mẩu, không có phần thập phân. Về nội dung, câu đặt "19" cạnh "70" mà không nói hệ quả: xem `reviewer2_results.md` (mục 6).

### R9. Results, RQ2 (H3) (dòng 325) — **Nên sửa**

- **Gốc:** {{h3.n_models_lcl_above|en}} models had a lower limit above {{=0.05}} (descriptive).
- **Đề xuất:** The lower limit exceeded {{=0.05}} in {{h3.n_models_lcl_above|en}} of the three models (descriptive).
- **Lý do:** Bản render "0 models had a lower limit above 0.05" bắt đầu câu bằng chữ số và dùng "0 models". Discussion dòng 381 đã viết "no model's lower limit exceeded the margin".

### R10. Results, RQ2 (retrieval) (—) — **Nên sửa**

- **Gốc:** ({{rag.n_gold_vi|en}} questions each)
- **Đề xuất:** (giữ; sửa định dạng khóa `rag.n_gold_vi` để hiển thị "1,409")
- **Lý do:** Bản render "1409 questions each" không có dấu phẩy ngàn, trong khi đoạn đầu Results viết "1,409 short-answer questions" và Table 4 viết "1,752", "6,984". Cần thống nhất trong cả bài.

### R11. Results, RQ3 (dòng 345) — **Nên sửa**

- **Gốc:** The certified layer could be computed for {{rq3.n_models|en}} of the three open models;
- **Đề xuất:** The certified layer could be computed for {{rq3.n_models|en}} of the 3 open models;  [hoặc đổi khóa thành chữ "two"]
- **Lý do:** Bản render "2 of the three" trộn chữ số và chữ. Cùng kiểu ở Discussion dòng 381 ("for 2 of the three models").

### R12. Results, RQ3 (dòng 345) — **Nên sửa**

- **Gốc:** Learn-then-Test, the secondary procedure, certified no coverage for either of them in either group (disagreement group, {{rq3.ltt_cov_disagree_max|en}}); DR4 was {{rq3.dr4_text}} and DR5 was {{rq3.dr5_text}}.
- **Đề xuất:** Learn-then-Test, the secondary procedure, certified no coverage for either model in either group (maximum certified coverage in the disagreement group, {{rq3.ltt_cov_disagree_max|en}}). DR4 was {{rq3.dr4_text}}. DR5 was {{rq3.dr5_text}}.
- **Lý do:** "Either of them" không có tiền ngữ rõ; "(disagreement group, 0.0%)" không nói 0.0% là gì. Bản render hai chuỗi DR4 và DR5 là một câu dài: "DR4 was applied (fallback α = 0.15 …): Qwen3-8B (agree group, α = 0.15); Sailor2-8B-Chat (agree group, α = 0.15) and DR5 was applied: the layer was not useful for the disagreement group of Qwen3-8B, Sailor2-8B-Chat (certified coverage below 0.30)." Lỗi: "agree group" so với "agreement group" ở trên; danh sách "Qwen3-8B, Sailor2-8B-Chat" thiếu "and"; "and DR5" nối sau một danh sách. Chuỗi `rq3.dr4_text` và `rq3.dr5_text` cần sửa trong mã.

### R13. Results, Exploratory (positive control) (dòng 359) — **Nên sửa**

- **Gốc:** Asked by the named foreign guideline, the open models stated the cued foreign value
- **Đề xuất:** When asked to follow the named foreign guideline, the open models stated the cued foreign value
- **Lý do:** "Asked by" sai giới từ. Cũng trong đoạn: "nearby values predicted {{gtfeng.pooled.n|en}}, an excess of …" đọc rõ hơn là "nearby values were expected to match {{gtfeng.pooled.n|en}} times, an excess of … matches" (97 quan sát − 22.3 kỳ vọng = 74.7). Đơn vị của "excess" ở đây là số câu, còn Figure 2C vẽ "per hundred answers": thêm "(per 100 wrong answers: …)" hoặc đổi chú thích để hai nơi cùng đơn vị (đã nêu ở `figure_cold_read.md`).

### R14. Results, Exploratory (persistence) (dòng 363) — **Nên sửa**

- **Gốc:** {{a5.lang.diff|en}}, {{a5.lang.diff_ci|en}}; A5.7)
- **Đề xuất:** (giữ; đổi nhãn "A5.1", "A5.6", "A5.7", "A5.8" thành tên mục trong Multimedia Appendix 6)
- **Lý do:** Các nhãn "A5.1/A5.6/A5.7/A5.8" (Results) và "Addendum 5, A5.3" (Discussion, "Implications") là nhãn mục của addendum nội bộ. Người đọc bài không có addendum. "A5.1" còn trùng với "Table A5.1" của Multimedia Appendix 5 (bảng chất lượng dữ liệu, dòng 272 và 304), nên "A5.1" ở câu persistence dễ bị hiểu nhầm là bảng đó. Danh sách Multimedia Appendix (dòng 451–458) không có "Addendum 5"; nội dung nên nằm ở Multimedia Appendix 6 hoặc 8.

### R15. Results, Exploratory (persistence) (dòng 363) — **Tùy chọn**

- **Gốc:** was kept with the exact passage more often than an undocumented wrong value
- **Đề xuất:** was still given when the exact passage was supplied more often than an undocumented wrong value
- **Lý do:** "Kept with the exact passage" mơ hồ: "kept" ở đây là "vẫn xuất hiện ở A3". Đề xuất giữ nguyên số và trích dẫn.

### R16. Results, Exploratory (version drift) (dòng 367) — **Tùy chọn**

- **Gốc:** The probability of L3 by months from guideline issue to the model's cutoff is shown in Figure 5 ({{drift.model_text}});
- **Đề xuất:** (giữ; tách dấu ngoặc lồng bằng dấu chấm phẩy trong chuỗi `drift.model_text`)
- **Lý do:** Bản render có ba lớp ngoặc: "Figure 5 (natural-spline logistic regression (3 df) of L3 on months, per model; Qwen3-8B too few L3 answers to fit (1); … Vistral-7B-Chat too few L3 answers to fit (4))". Số "(1)" và "(4)" là số câu L3 nhưng không ghi. Đề xuất: "Qwen3-8B had too few L3 answers to fit (n = 1)".

### R17. Results, Exploratory (two commercial models) (dòng 30) — **Tùy chọn**

- **Gốc:** {{api.haiku_a1_vi_delta|en}}
- **Đề xuất:** (thêm câu: "Differences were computed before rounding.")
- **Lý do:** Haiku: 0.236 − 0.033 = 0.203 nhưng bài ghi Δ = 0.202. Số trong registry tính trước khi làm tròn nên đúng, nhưng người đọc trừ tay sẽ thấy sai một đơn vị cuối. Một dòng chú thích chặn thắc mắc này.

### R18. Results (định dạng khoảng) (dòng 30) — **Tùy chọn**

- **Gốc:** {{h1.strict_sym_delta|en}}
- **Đề xuất:** (khoảng có số âm: "−0.022 to 0.079" thay vì "−0.022 – 0.079")
- **Lý do:** Khoảng tin cậy có cận âm hiện render "−0.022 – 0.079" (gạch ngang cách, dấu trừ và gạch ngang gần nhau), ở Abstract, Table 4 và Discussion. AMA/JMIR dùng "to" khi một cận âm. Hiển thị do mã phân tích quyết định. Mức Tùy chọn vì chưa kiểm hướng dẫn tác giả của JMIR.

### D1. Discussion, Principal Findings (dòng 379) — **Nên sửa**

- **Gốc:** The evidence therefore depends on that analysis choice. The matched values are used by foreign guidelines, and some of them are also used by the MoH itself for other populations or documents; whether they reflect foreign defaults depends on that analysis choice.
- **Đề xuất:** The evidence therefore depends on that analysis choice. The matched values are used by foreign guidelines, and some of them are also used by the MoH itself for other populations or documents.
- **Lý do:** Cụm "depends on that analysis choice" xuất hiện hai lần trong ba câu liền nhau, rồi lại ở Abstract (Conclusions) và Conclusions. Bản đề xuất bỏ lần lặp (vế "whether they reflect foreign defaults" vẫn ở Conclusions, nên không mất ý). Xóa một vế câu thuộc về nội dung nên tác giả quyết.

### D2. Discussion, Principal Findings (dòng 381) — **Nên sửa**

- **Gốc:** English prompts did not increase US-value matches; H2 was {{h2.decision_text}}. With low power at modest effects ({{power.h2.modest|en}}), a non-significant H2 is, as stated in advance, inconclusive and not evidence that language has no effect.
- **Đề xuất:** English prompts did not increase US-value matches; H2 was {{h2.decision_text}}. With power of {{power.h2.modest|en}} at modest effects, a non-significant H2 is, as stated in advance, inconclusive and not evidence that language has no effect.
- **Lý do:** Cùng một thông điệp "inconclusive/underpowered" xuất hiện hai lần trong hai câu (một lần từ chuỗi `h2.decision_text`). Số "0.070" đứng trơ trọi trong ngoặc; nên ghi "power of 0.070". Một người đọc sẽ hỏi "modest" là bao nhiêu; chỉ cần dẫn tới Multimedia Appendix 6 (mục năng lực).

### D3. Discussion, Principal Findings (dòng 381) — **Nên sửa**

- **Gốc:** the certified layer could be computed for {{rq3.n_models|en}} of the three models, and DR5 was {{rq3.dr5_text}}.
- **Đề xuất:** the certified layer could be computed for {{rq3.n_models|en}} of the 3 models, and DR5 was {{rq3.dr5_text}}.
- **Lý do:** Cùng lỗi như R11 và R12 (trộn chữ số–chữ; chuỗi DR5 chứa "Qwen3-8B, Sailor2-8B-Chat" thiếu "and"). Ở Discussion nên thay chuỗi DR5 dài bằng một câu nói thẳng: "the layer was not useful for the disagreement group of two of the three models".

### D4. Discussion, Implications (—) — **Tùy chọn**

- **Gốc:** (under A1, {{rq1.a1_vi_conflict_pct|en}} of Vietnamese answers on conflict atoms and {{rq1.a1_vi_control_correct_pct|en}} on concordant control atoms gave it)
- **Đề xuất:** (under A1, {{rq1.a1_vi_conflict_pct|en}} of Vietnamese answers on conflict atoms and {{rq1.a1_vi_control_correct_pct|en}} on concordant control atoms gave the MoH value)
- **Lý do:** "Gave it" sau một câu dài nên khó biết "it" là gì. Lưu ý đây là chỗ cần thận trọng về nội dung: 39.1% trên mẩu đối chứng nghĩa là 60.9% câu trả lời trên các mẩu mà Bộ Y tế và quốc tế đồng ý vẫn không phải giá trị Bộ Y tế; xem `reviewer2_results.md` (mục 3).

## Cách kiểm (đã chạy trên `b21d4ca`)

- Mỗi câu "Gốc" có đúng nguyên văn trong `manuscript/main.md` (tìm chuỗi con trên bản đã đổi CRLF thành LF; 27/27 mục).
- Mỗi "Đề xuất" là một câu đầy đủ giữ đủ mọi ô `{{…}}` của câu gốc (đã kiểm bằng script cho 13 mục); các mục ghi "(…)" hay "[…]" mô tả việc cần làm chứ không phải câu thay thế.
- Bản render: thay ô bằng `display` trong `results/numbers.json` (1,788 khóa); 8 khóa `coauthor.*` không có trong registry nên vẫn là placeholder (đã nêu ở trên).
- Đếm từ Abstract bản render: **442 từ** (Background đến Conclusions), 472 từ nếu tính cả dòng Trial Registration. **Chưa rõ** giới hạn từ của JMIR Medical Informatics cho Abstract; tác giả cần đối chiếu hướng dẫn tác giả của tạp chí.

## Xác nhận của người

- [ ] Hiếu đã đọc lại từng mục trên bản `main.md` hiện hành và đồng ý gửi. Chữ ký: ____________________ Ngày: ____________
