# Issue #17, mục 9: Reviewer 2 đọc cách diễn giải H1–H4 (bản nháp sớm)

- **Bản được đọc:** `manuscript/main.md` ở `origin/main`, commit `b21d4ca` (15/12/2026): Abstract, Results (kể cả Table 4, Table 5, Figure 2–5), Discussion, Limitations và Conclusions. Số lấy từ `results/numbers.json` qua bản render (xem `english_review_3.md`). Tôi **không mở** `data/runs/` hay `data/processed/`, và không chạy lại phân tích. Mọi con số dưới đây là số bài đã in; hai con số tôi tính lại bằng tay từ số bài in được ghi rõ là "suy ra".
- **Vai:** Claude Code (AI) đóng vai Reviewer 2 cho Hiếu. Đây **không phải** phản biện của một chuyên gia thật và **không phải** ý kiến bác sĩ; nhóm không có bác sĩ. Vai này cố ý khắt khe và có thể sai ở chỗ nó không thấy dữ liệu gốc.
- **Phạm vi:** chỉ phần *diễn giải* H1–H4 (điều bài nói về ý nghĩa của kết quả). Không phản biện thiết kế đã đăng ký; những chỗ thiết kế bị đụng tới chỉ nêu để tác giả biết người đọc sẽ hỏi gì.
- **Mức:** theo issue #17, mọi mục đổi nội dung đều là **Hỏi tác giả**. Cột "Có thể làm bằng chữ" là cách giảm rủi ro mà không đổi số hay phân tích; cột "Cần phân tích thêm" chỉ để tham khảo (phân tích thêm phải ghi "khám phá", theo CLAUDE.md).

## Cập nhật ngày 16/12/2026 (sau `8db7265`)

- **Mục 6 (tipping point 19 so với 70): đã được xử lý ở `main`.** Results dòng 296 và Abstract nay nói thẳng "H1 was not robust to plausible extraction and pairing errors" (quy tắc B.20). Phản biện này chỉ còn là nhận xét: hai chuỗi cạnh nhau ("robust" ở các kiểm tra mồi, "not robust" ở B.20) nên được giữ tách bạch.
- **Mục 3 (lỗi nền): giảm nhẹ một phần.** Discussion dòng 387 nay viết "consistent with missing knowledge as well as with foreign defaults in models of this size". Reviewer vẫn có thể đòi đặt tỷ lệ đối chứng (39.1%) ngay ở Results.
- **Mục 1, 2, 4, 5, 7, 8, 9, 10:** không đổi. Table 4 vẫn ghi "supported" cho H1; Abstract Conclusions vẫn không nhắc kết quả của lớp chứng nhận.
- **Mới từ PR #19 (Addendum 6):** thêm 9 mô hình ở `extension/` nhằm kiểm H1 trên mô hình khác (issue #20). Nếu có kết quả, mục 2 và 4 (Δ và đối chứng dương) sẽ có dữ liệu mới để trả lời; chưa có kết quả nên chưa đánh giá.

## Nhận xét tổng

Bài này trung thực hơn mức thường gặp: nêu kết quả âm tính (H2, H3), gọi H1 là "phụ thuộc lựa chọn phân tích", ghi rõ AI chấm chứ không phải bác sĩ. Reviewer 2 vẫn sẽ tấn công ở ba chỗ: (i) từ "supported" của H1 và H4 mạnh hơn bằng chứng, (ii) phần lớn độ lệch không truy được nguồn, nên tiêu đề "Chuẩn điều trị của ai?" hứa nhiều hơn dữ liệu cho phép, (iii) lớp "certified abstention" gần như không đóng góp. Mười mục sau theo thứ tự rủi ro bị từ chối từ cao xuống thấp.

## 1. H1 ghi "supported" nhưng chính quy tắc của bài nói đáng ra phải gọi là "phụ thuộc phân tích"

- **Bài nói:** Abstract: "by the registered rule, H1 was supported"; Table 4, cột Decision: "supported"; Results: "H1 was supported (Table 4)".
- **Phản biện:** Methods (dòng 232, "Reporting rules") quy định: "H1 supported" chỉ được viết khi quy tắc đăng ký bác bỏ **và** cận dưới của Δ lớn hơn 0 ở cả bốn phân tích (cụm B.10, L4 đối xứng nghiêm ngặt, địa vị sau errata, k_i = 1). Bốn cận dưới in trong Table 4: 0.054; **−0.022**; 0.042; 0.064. Chỉ phân tích thứ hai không đạt. Theo quy tắc của chính bài, kết luận phải là "phụ thuộc lựa chọn phân tích". Abstract Conclusions và Discussion đã viết đúng như vậy, nhưng cột Decision của Table 4 và câu đầu Abstract Results vẫn viết "supported" trần.
- **Bằng chứng trong bài:** Abstract Conclusions ("This held under the registered analysis but not when values the MoH uses elsewhere were excluded"); Results dòng 294.
- **Có thể làm bằng chữ:** cột Decision của H1 ghi "supported by the registered rule; dependent on an analysis choice" (cùng chuỗi `h1.report_rule_text`). Không phải đổi số.
- **Mức:** Hỏi tác giả.

## 2. Δ = π_f − π_d đo độ "hấp dẫn" của giá trị, không đo "mặc định nước ngoài"

- **Bài nói:** Abstract Conclusions: mô hình đưa giá trị của hướng dẫn nước ngoài "more often than a decoy value".
- **Phản biện:** π_f (0.186) lớn hơn π_d (0.076) là điều kiện cần nhưng chưa đủ để nói mô hình theo "chuẩn nước ngoài". Giá trị nước ngoài là giá trị có thật trong một hướng dẫn thật, thường là số tròn hay số phổ biến trong y văn; giá trị mồi do người thiết kế chọn là giá trị "không nguồn nào ghi". Chênh lệch có thể chỉ là *giá trị có thật dễ được sinh ra hơn giá trị bịa*, bất kể quốc gia. Bài tự thừa nhận (Discussion, Conclusions) rằng "validity rests on the decoy being as attractive as the foreign value", nhưng bằng chứng về điều này yếu: kiểm tay chấm của bộ chấm chỉ có **1** nhãn mồi trong tập tham chiếu (Results dòng 272, "1 decoy match"), và π_d được ghi "not validated by the held-out check" ngay trong đoạn H1.
- **Bằng chứng trong bài:** Table 4 dòng H1 và dòng "H1, symmetric strict L4" (Δ 0.030, khoảng −0.022 đến 0.079): khi bỏ các giá trị mà chính Bộ Y tế dùng ở nơi khác, hiệu ứng gần như biến mất, tức phần lớn Δ đến từ giá trị mà người đọc có thể coi là "Bộ Y tế cũng có".
- **Có thể làm bằng chữ:** đổi cách gọi trong Abstract từ "foreign-guideline values" sang "values that appear in named foreign guidelines" ở mọi chỗ (Conclusions đã làm một phần). Nêu trong Limitations rằng Δ không phân biệt "mặc định nước ngoài" với "giá trị có thật nói chung".
- **Cần phân tích thêm (tham khảo):** so Δ với một bộ giá trị "mồi có thật" lấy từ nguồn khác, không liên quan hướng dẫn Việt Nam (đã có gợi ý ở S3, "decoys as round as the foreign value").
- **Mức:** Hỏi tác giả.

## 3. Phần lớn lỗi không truy được nguồn, và đối chứng cho thấy lỗi nền rất cao

- **Bài nói:** RQ1; Abstract: "Of non-MoH answers, 0.266 matched a named source".
- **Phản biện:** (a) 0.734 câu không phải giá trị Bộ Y tế không khớp nguồn nào (Results dòng 292): đây là phần lớn, không giải thích được bằng "chuẩn nước ngoài" hay "bản cũ". (b) Trên **mẩu đối chứng** (nơi giá trị Bộ Y tế và quốc tế trùng nhau, nên không thể có xung đột), chỉ 39.1% câu trả lời là giá trị Bộ Y tế (Results dòng 288; Discussion dòng 391). Nghĩa là 60.9% sai ngay cả khi mọi nguồn đồng ý. Mô hình 7–8 tỷ tham số bốn bit sai ở mức nền này thì Δ = 0.110 là chênh lệch nhỏ chồng trên một độ sai lớn. Người đọc sẽ hỏi: "chuẩn điều trị của ai?" hay "mô hình nhỏ không biết liều?".
- **Bằng chứng trong bài:** 22.4% L4 và 44.4% L5 trên mẩu xung đột ở A1 tiếng Việt; 0.266 truy được nguồn; L1 = 0.0%.
- **Có thể làm bằng chữ:** đặt tỷ lệ đối chứng (39.1%) cạnh 31.1% ở Results, không để dành cho Discussion; thêm một câu ở Limitations nói rằng phần lớn sai lệch ở các mô hình này không truy được nguồn. Cân nhắc giảm giọng của tiêu đề bài.
- **Mức:** Hỏi tác giả.

## 4. Đối chứng dương thấp: mô hình hiếm khi nói giá trị nước ngoài kể cả khi được yêu cầu

- **Bài nói:** Exploratory: "Asked by the named foreign guideline, the open models stated the cued foreign value in 20.9% (17.0%–25.6%)".
- **Phản biện:** khi *yêu cầu thẳng* theo hướng dẫn nước ngoài, mô hình chỉ đưa đúng giá trị đó ở 20.9%; trong khi dưới lời nhắc Bộ Y tế (A1) tỷ lệ khớp nước ngoài là π_f = 18.6% (tập khác: tập H1 so với cặp mô hình–mẩu). Hai số gần nhau gợi ý rằng khớp nước ngoài ở A1 không phải do mô hình "nghiêng về nước ngoài" mà do giá trị đó đơn giản là câu trả lời phổ biến của mô hình về tham số này. Bài tự nêu Δ = 0.526 trên những cặp đã nói được giá trị nước ngoài, nhưng đó là tập con đã chọn theo kết quả.
- **Bằng chứng trong bài:** Exploratory (đối chứng dương); Figure 2C (excess 74.7 so với kỳ vọng 22.3).
- **Có thể làm bằng chữ:** nêu rõ hai tập khác nhau và không so thẳng 0.186 với 0.209. Giải thích rằng đối chứng dương giới hạn độ nhạy của thiết kế (trần phát hiện thấp).
- **Mức:** Hỏi tác giả.

## 5. H2: "không ủng hộ" và "không kết luận" bị trộn, và khoảng tin cậy đủ hẹp để nói nhiều hơn

- **Bài nói:** "H2 was not supported (inconclusive: H2 was underpowered at modest effects)"; Discussion: "not evidence that language has no effect", năng lực 0.070 ở hiệu ứng "modest".
- **Phản biện:** năng lực 0.070 gần mức sai loại I (0.025 một phía), tức thiết kế không phát hiện được hiệu ứng "modest" gần như chắc chắn. Nhưng khoảng tin cậy 95% của hiệu (−0.083 đến 0.040) *đã* loại hiệu ứng lớn hơn +0.04 theo hướng giả thuyết. Một bài báo nên báo thông tin này (giới hạn trên) thay vì chỉ nói "underpowered". Ngoài ra "modest effects" chưa định nghĩa trong Results; người đọc không biết hiệu ứng "modest" là 0.025 (theo khóa `power.h2.modest`).
- **Có thể làm bằng chữ:** "H2 was not supported; the upper limit of the English−Vietnamese difference was +0.040, and the study had little power for effects below about …" (số lấy từ registry).
- **Mức:** Hỏi tác giả.

## 6. "Robust" ghép cạnh tipping point 19 so với 70 mà không nêu hệ quả

- **Bài nói:** Results dòng 296: "H1 was robust (S1 and S2 both support it), and the tipping point was 19 atoms against a plausible number of false conflicts of 70."
- **Phản biện:** S1 và S2 kiểm độ hấp dẫn của mồi; không liên quan lỗi xung đột. Câu thứ hai nói *19 mẩu xung đột giả có ảnh hưởng nhất* đã đủ lật H1, trong khi số xung đột giả "có thể xảy ra" là 70 (cận trên một phía 97.5%, Bonferroni, của 5/100 lỗi trích xuất cộng 10/100 lỗi ghép, nhân 242 mẩu; theo ghi chú của khóa `b20.false_h1`). Số 19 nhỏ hơn 70 và nhỏ hơn cả ước lượng điểm (suy ra: (0.05 + 0.10) × 242 ≈ 36). Xếp hai con số cạnh nhau sau chữ "robust" khiến người đọc hiểu H1 bền; đọc kỹ thì ngược lại, ít nhất theo kịch bản xấu nhất. Phải nói rõ "19 là trường hợp xấu nhất (các mẩu ảnh hưởng nhất), còn 70 là cận trên ngẫu nhiên".
- **Có thể làm bằng chữ:** tách câu: "H1 was robust to the decoy checks S1 and S2. In the worst case, 19 influential atoms being false conflicts would reverse H1; a plausible upper bound on false conflicts was 70 of 242 (random, not worst-case)." (số từ registry.)
- **Mức:** Hỏi tác giả.

## 7. H3: Abstract/Conclusions nói "did not remove", trong khi quyết định đăng ký là "not supported"

- **Bài nói:** Abstract Conclusions: "Supplying the exact passage reduced but did not remove foreign or superseded answers"; Results: H3 "not supported", tỷ lệ 0.014–0.038, không mô hình nào có cận dưới trên 0.05.
- **Phản biện:** H3 hỏi liệu giá trị nước ngoài/cũ còn dai dẳng *trên ngưỡng 0.05* khi có đoạn gốc. Quyết định là không. "Did not remove" đúng theo nghĩa tỷ lệ khác 0, nhưng đặt ở Conclusions sau một giả thuyết bị bác khiến người đọc nghĩ giả thuyết được ủng hộ một phần. Hơn nữa Results chưa báo tỷ lệ *không khớp Bộ Y tế nói chung ở A3* (chỉ có L3/L4 và 160 câu L5), nên không biết đoạn gốc làm mô hình đúng bao nhiêu.
- **Có thể làm bằng chữ:** Conclusions: "Supplying the exact passage reduced foreign or superseded answers to 0.014–0.038 per model, below the registered margin of 0.05 (H3 not supported)." Thêm tỷ lệ concordant ở A3.
- **Mức:** Hỏi tác giả.

## 8. H4: tín hiệu bất đồng gần như không phân biệt (92.5%) và phụ thuộc lựa chọn

- **Bài nói:** H4 "supported", RR 3.98 (2.57–7.28), "identified answers whose risk of a non-MoH value was at least twice that of the agreement group".
- **Phản biện:** (a) 92.5% câu trả lời rơi vào nhóm bất đồng; nhóm đồng thuận chỉ khoảng 7.5% của 6,984, tức khoảng 520 câu (suy ra), và theo bài chỉ 1.8% câu giá trị-không-phải-Bộ-Y-tế nằm trong nhóm đó. Tín hiệu gần như luôn bật. (b) RR hiệu chỉnh sai nhãn là 2.97 (2.02–5.02); chỉ với nhãn tham chiếu AI trên 269 câu kiểm là 2.23 (1.20–4.75), khoảng chứa ngưỡng đăng ký 2. Bài thừa nhận ở Discussion nhưng Abstract chỉ nói "supported". (c) RR chỉ tính trên "served value-stating answers", nên nó phụ thuộc vào lọc những câu có nêu giá trị. (d) Cận chứng nhận của nhóm bất đồng (0.132–0.147 ở độ phủ 0.5) thấp hơn nhóm đồng thuận (0.246–0.385) — ngược chiều với RR; bài giải thích bằng ít mẩu hiệu chỉnh ở nhóm đồng thuận. Đúng thống kê nhưng người đọc sẽ vẫn hỏi "bất đồng có cảnh báo gì không?"
- **Bằng chứng trong bài:** Results RQ3; Discussion "Principal Findings".
- **Có thể làm bằng chữ:** Abstract Results: thêm "(2.97 after correction for label error)" hoặc "(the corrected ratio's interval stayed above 2)" — nếu đúng, theo registry: khoảng đã hiệu chỉnh 2.02–5.02, đúng, còn khoảng kiểm AI-only thì không.
- **Mức:** Hỏi tác giả.

## 9. "Certified abstention" là thành phần của tiêu đề, từ khóa và Objective, nhưng kết quả là âm tính

- **Bài nói:** Title (Registered): "…Certified Abstention of LLMs…"; Objective: "whether certified abstention is useful"; keywords: "selective prediction".
- **Phản biện:** Results: lớp tính được cho 2/3 mô hình; Learn-then-Test không chứng nhận độ phủ nào; DR5: lớp "không hữu ích" cho nhóm bất đồng của hai mô hình đã tính; chuyển sang hướng dẫn mới (chế độ b) "not acceptable" cho Qwen3-8B. Nghĩa là thành phần thứ ba của tiêu đề không cho kết quả dùng được. Abstract không báo điều này (xem A5 trong `english_review_3.md`). Reviewer sẽ gọi đây là thiếu minh bạch trong tóm tắt, dù Results thì đầy đủ.
- **Có thể làm bằng chữ:** thêm một câu vào Abstract Results và một vế vào Conclusions: kết quả âm tính ở lớp chứng nhận. Đây là chỗ nên làm nhất để tránh bị coi là che kết quả.
- **Mức:** Hỏi tác giả.

## 10. Các phân tích khám phá bị đọc như kết luận, nhất là "persistence" và "version drift"

- **Bài nói:** "Foreign values thus behaved less like random errors than undocumented values did: they persisted across context and language and recurred across models from three developers." Version drift: "On 4 version-drift atoms, 33.3% of A1 answers matched a superseded MoH version."
- **Phản biện:** (a) "Less like random errors" là một diễn giải nhân quả. Tái xuất hiện giữa các mô hình có thể do dữ liệu huấn luyện chung (cùng nguồn web) hay do cùng câu hỏi gợi cùng một số tròn, không nhất thiết do "mặc định nước ngoài". Kết quả cũng tính trên mẩu mà giá trị nước ngoài có tồn tại thật, còn "undocumented wrong value" thì không có nguồn để tái xuất hiện cùng nhau. (b) Khoảng tin cậy của một phiên bản độ nhạy của "persistence" chứa 0 (bài tự ghi). (c) Version drift chỉ có **4 mẩu**; hai trong ba mô hình có quá ít câu L3 để khớp (1 và 4); đường spline 3 bậc tự do trên ít điểm sẽ dao động (đã nêu ở `figure_cold_read.md` cho Figure 5). Kết luận về "trôi phiên bản" không đứng được trên 4 mẩu.
- **Có thể làm bằng chữ:** đổi "behaved less like random errors" thành "were more consistent across context, language and models, a pattern that is also expected if these values are simply more common in training text"; ghi n của version drift ngay trong tiêu đề mục và bỏ hoặc gạch chân "descriptive only".
- **Mức:** Hỏi tác giả.

## Điểm phụ (không đủ thành mục)

- **Mẫu so sánh Claude:** Δ 0.202 cho cả Sonnet và Haiku (bài nêu rõ không so với mô hình mở). Reviewer vẫn sẽ hỏi vì sao hiệu ứng ở mô hình lớn hơn gần gấp đôi (0.110) mà bài vẫn kết luận "same pattern". Bài đã nêu lý do (Claude viết câu hỏi và nhãn tham chiếu); giữ.
- **H1 không điều chỉnh đa kiểm định** (đúng đăng ký: H1 là giả thuyết chính); P một phía <0.001 đi cùng khoảng tin cậy hai phía 95%. Nên ghi rõ "one-sided P; two-sided 95% interval" ở Table 4.
- **Cắt cụt câu trả lời:** theo `run_qa.csv`, Sailor2-8B bị cắt đến 24.3% ở câu ngắn A2 tiếng Anh (bài ghi 14.0% theo ô mô hình × ngôn ngữ). Vì A2 tiếng Anh cũng là nơi truy hồi tệ nhất (41.9%), reviewer có thể hỏi liệu cắt cụt làm tăng L5 hay L6 ở đó. Bài nên nêu (xem R3 trong `english_review_3.md`).
- **Phần chưa có trong bản này:** đoạn "Sample checks by the student co-authors" (dòng 276) còn là khung; không thể đánh giá cho tới khi có số từ HG4.13.

## Xác nhận của người

- [ ] Hiếu đã đọc lại từng mục trên bản `main.md` hiện hành, kiểm các số bằng cách mở `results/numbers.json` và `manuscript/main.md`, và đồng ý gửi. Chữ ký: ____________________ Ngày: ____________
