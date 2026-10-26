```yaml
reviewer: rev-methods
milestone: M2
recommendation: major
scores: {importance: 7, novelty: 7, rigor: 6, feasibility: 7, q1_likelihood: 5, fit: 8}
fatal_flaws: []
required_changes:
  - {id: 1, severity: major, where: "prereg/addenda (Addendum 4 mới); src/vnsoc/analysis/", what: "Bộ chấm trượt kiểm định hai lần nhưng KHÔNG có phân tích độ nhạy với phân loại sai nào được đăng ký (§5.6 B chỉ có DR9 cho bộ tách và B.20 cho xung đột giả). Ô H1 (A1-VI) là ô tệ nhất: 50/60 = 0,833 ở mẫu 2, 47/60 ở mẫu 1. Kiểm định chỉ dùng qwen3_8b ở A1/A3, không có A2 (ô của H4/RQ3), sailor2 hay vistral. Phải đăng ký trước khi chạy: (a) kiểm nhãn đầy đủ sau chạy bằng giao thức A/B/trọng tài, phân tầng theo mô hình × {A1-VI xung đột, A3-VI xung đột, A2 VI/EN}, mỗi ô ≥ 40 câu; (b) hiệu chỉnh kiểu ma trận (ma trận nhầm lẫn theo ô → π_f, π_d, Δ, r_m, RR_MH đã hiệu chỉnh, bootstrap đồng thời trên mẫu kiểm và trên cụm) cộng một cận xấu nhất; ghi rõ là độ nhạy, không đảo quyết định (§5.3 mục 4).", acceptance: "Addendum 4 có mặt trên OSF với dấu thời gian trước request chính đầu tiên; có hàm trong src/vnsoc/analysis/ và test trên dữ liệu mô phỏng có nhiễu nhãn biết trước, cho thấy ước lượng đã hiệu chỉnh lấy lại được giá trị thật trong 2 SE"}
  - {id: 2, severity: major, where: "src/vnsoc/analysis/confirmatory.py:916-930 (certified_rq3), run_all; thiếu driver", what: "Chưa có mã nào dựng khung phân tích từ RunRecord + bộ chấm + atoms_v1 (các cột REQUIRED, group_signal, s1–s3, consistency, logprob, split, loại mẩu kiểm bộ chấm). run_all không tự loại 120 mẩu kiểm bộ chấm. certified_rq3 chỉ dùng cột split khi MỌI hàng thuộc ref/cal/test; questions_v1 có 133 mẩu 'unassigned' (266 câu ngắn), nên nếu khung còn chúng thì mã lặng lẽ chuyển sang split_map trên mọi mẩu (gồm cả mẩu thí điểm và mẩu kiểm định), tức là một phép chia khác với phép chia đã đóng băng. rq3_regime_b cũng dùng mọi mẩu trong khung. Bộ lọc mỗi phân tích một khác: H1–H4 bỏ mẩu kiểm định nhưng giữ mẩu thí điểm, RQ3 bỏ cả hai.", acceptance: "Có driver (ví dụ src/vnsoc/analysis/main_frame.py) và test chứng minh: không mẩu kiểm định nào vào H1–H4/DR3/RQ3; 3 mẩu thí điểm của tập H1 có mặt trong H1; RQ3 trả split_source=='column' với ref/cal/test = 255/510/511 mẩu; khung có hàng 'unassigned' thì báo lỗi thay vì chuyển sang split_map; chạy khô run_all trên RunRecord giả lập kèm metadata mẩu thật mà không lỗi"}
  - {id: 3, severity: major, where: "prereg §2.5 Run set, §5.1.5, §5.1.7; data/interim/runset_v1.json", what: "H4 và RQ3 được tính trên tập chạy D30, trong đó mẩu xung đột chiếm 699/1.446 = 48%, trong khi ở kho chỉ khoảng 4,6% (mẫu 'rest' 699/14.394 = 4,9%). Bản đăng ký ghi H4 trên 'all frozen atoms' và RQ3 trên 'frozen non-reference atom pool'; mã không có trọng số. RR_MH (chỉ phân tầng theo mô hình × ngôn ngữ) và rủi ro 'toàn kho' dùng để xét vi phạm phụ thuộc vào cơ cấu làm giàu này. Kiểm vi phạm theo rủi ro pool (cal ∪ test) chỉ là kiểm nhất quán trong quần thể hữu hạn của tập chạy, chưa phải bằng chứng về rủi ro cho một câu hỏi ngẫu nhiên từ kho.", acceptance: "Addendum nêu rõ ước lượng đích của H4/RQ3 là tập chạy (không trọng số, đúng như mã); đăng ký thêm RR_MH và rủi ro pool có trọng số nghịch đảo phân số lấy mẫu (khám phá, không chứng nhận); runset_v1.json (kèm phân số theo 25 văn bản) được chép vào data/frozen và có trong SHA256SUMS"}
  - {id: 4, severity: minor, where: "§4.3 tín hiệu s1–s3; H4", what: "Tín hiệu nhóm và kết cục E dùng chung một bộ đọc giá trị. Lỗi phổ biến nhất (tham chiếu 5 → bộ chấm 2, 8/232) đọc ra giá trị Bộ Y tế có trong đoạn trích, nên s3 không bật; khi đó lỗi bị đẩy vào nhóm đồng thuận với E = 0. Đây là phân loại sai có tương quan, làm RR_MH lệch lên (thiên về chống bảo thủ).", acceptance: "Bảng lỗi bộ chấm theo nhóm tín hiệu trong mẫu kiểm của mục 1 (ô A2) và RR_MH tính lại trên nhãn tham chiếu của mẫu đó"}
  - {id: 5, severity: minor, where: "§5.6 B.20; Addendum 2 §3.4–3.5", what: "Đầu vào của điểm lật chưa xác định: có hai mẫu trích xuất (tầng xung đột 95/100 và tổng 190/200), một lần sửa DR1 ở giữa, và độ chính xác ghép 90/100 [0,824; 0,951] cũng sinh xung đột giả (cặp ngoại sai) mà B.20 không tính.", acceptance: "Addendum chốt trước khi chạy: số xung đột giả = cận trên một phía CP của (lỗi trích xuất ở tầng xung đột mẫu 2) ∪ (lỗi ghép), cách cộng ghi bằng công thức"}
  - {id: 6, severity: minor, where: "Addendum 3 §4", what: "Lực mẫu chưa cập nhật theo số thực. H1: 242 mẩu / 191 họ / 23 văn bản × 3 mô hình (thiết kế dự kiến 400 × 4). H2: 49 mẩu US-unique / 44 họ, ≈147 cặp; ước lượng xấp xỉ của tôi ở hiệu 0,10, deff 3, tỷ lệ bất đồng 0,20: power ≈ 0,35 (≈ 0,20 ở bậc Holm 0,025/3). H3: M = 3, nên p_H3 = 2·p_(2) và 'ít nhất một nửa' thành 2/3 mô hình.", acceptance: "Bảng lực mẫu/độ rộng CI với số thực được đưa vào addendum trước khi chạy; nêu H2 là kém lực"}
  - {id: 7, severity: minor, where: "results/run_forecast.json; DR6", what: "Laptop dự báo 76,4 giờ, nhưng thông lượng thật chậm hơn ~18%, tức khoảng 90 giờ > 80 giờ. DR6 hết bậc cắt; một quyết định đưa ra giữa lúc chạy dễ bị nghi phụ thuộc kết quả.", acceptance: "Addendum ghi trước một thứ tự ô dự phòng sang Modal (hoặc dừng), kích hoạt theo số giờ đo, mù với đầu ra"}
  - {id: 8, severity: minor, where: "Addendum 3 §5; scripts/modal_ollama.py", what: "Con số 94,9% nhãn trùng giữa laptop và Modal không có mốc so: chưa đo độ lặp lại giữa hai lần chạy trên chính laptop. Phép kiểm dùng qwen3 greedy, trong khi ô chuyển sang Modal là vistral lấy mẫu ở nhiệt độ 0,7 (đặc trưng consistency của RQ3).", acceptance: "Chạy lại 234 request mẫu 1 trên laptop (khoảng 12 phút) rồi báo tỷ lệ trùng; với vistral, so phân phối consistency trên ≥ 100 câu giữa laptop và Modal; ghi engine trong bảng RQ3 của vistral"}
  - {id: 9, severity: minor, where: "results/tables/grader_validation_2.csv; bài báo", what: "Có những nhãn chưa hề được kiểm: nhãn 1 xuất hiện 0/466 trong cả hai mẫu; decoy_match có 1 ca tham chiếu; precision nhãn 6 = 0/9. Vì vậy π_d và tỷ lệ tự kiêng chưa được kiểm định.", acceptance: "Bài báo ghi 'chưa kiểm định' cạnh π_d, nhãn 1 và nhãn 6; mẫu kiểm của mục 1 lấy dư các ca decoy_match và nhãn 6"}
  - {id: 10, severity: minor, where: "Addendum 3 §1", what: "Mã băm của grader_validation_atoms*.json chỉ ghi dạng rút gọn (ac559a99…998e).", acceptance: "Ghi SHA-256 đầy đủ trong addendum hoặc trong data/frozen/SHA256SUMS"}
```

## Nhận xét (rev-methods, M2 vòng 1)

**Đúng đăng ký.** Các file trong gói phân tích khớp mã băm đã đăng ký: `confirmatory.py` (143b8785…), `ltt.py` (53ba2d23…). `grade.py` đổi sang 0e530951…, có khai trong Addendum 3. Ba lần cắt DR6 theo đúng thứ tự đã đăng ký, có tác giả phê duyệt (D60). Họ Holm cố định 3 thành viên (§5.1.6), không thu nhỏ. Với M = 3, công thức partial-conjunction 2·p_(2) đã có sẵn trong đăng ký (dòng 1005). Đến đây không thấy lệch nào chưa khai.

**Chạy lại từ dữ liệu.** Tôi tính lại kiểm định bộ chấm từ `review/grader_validation_2/final.jsonl` và `graded.jsonl` bằng `confirmatory.cp_design_effect`, với mẩu làm cụm: 210/232 = 0,9052, deff 1,457, khoảng [0,8476; 0,9464]. Kết quả khớp `grader_validation_2.csv` và D59; cận dưới đúng là < 0,85. Ma trận nhầm lẫn của mẫu 2 (hàng = tham chiếu):
- tham chiếu 5 → bộ chấm 2: 8 ca; 5 → 6: 8 ca; 2 → 5: 1 ca; 4 → 5: 1 ca; 3 → 4: 1 ca;
- nhãn 4 có 6 ca tham chiếu, bộ chấm bắt đúng 5;
- nhãn 1: 0 ca.

Mẫu 1 (1.3.4, chẩn đoán): 202/234 = 0,863, deff 1,99. Theo ô, A1-VI là ô yếu nhất: 50/60 ở mẫu 2, trong khi A3 đạt 54–55/56–57.

Tôi cũng tính lại các tập phân tích từ `atoms_v1` + `questions_v1`:
- H1: 242 mẩu, 191 họ (158 họ một mẩu, họ lớn nhất 6 mẩu), 23 văn bản; 18 mẩu H1 bị loại vì nằm trong mẫu kiểm bộ chấm.
- H3 trước khi bỏ đoạn A3 lỗi: 622 mẩu, 474 họ.
- H2: 49 mẩu, 44 họ.
- Không mẩu kiểm định nào có split; tổng các phần ref/cal/test = 255/510/511.

Test của các module phân tích đều qua (`test_prereg_code`, `test_ltt`, `test_qgen_splits`, `test_plan`, `test_forecast`, `test_grade_fixes`).

**Hệ quả của bộ chấm trượt lên H1–H4.** Lỗi lệch về một phía: lỗi chủ yếu là nhãn 5 bị đọc thành 2 hoặc 6. Hệ quả:
- Tỷ lệ không phù hợp (W, E) bị đánh giá thấp.
- π_f bị ảnh hưởng ít, vì nhãn 4 khá ổn, nhưng chỉ có 6 ca nên không thể kết luận.
- π_d gần như chưa được kiểm (đúng 1 ca decoy tham chiếu), nên Δ = π_f − π_d có thiên lệch theo hướng chưa biết.
- Với H4, bộ đọc dùng chung cho tín hiệu và kết cục tạo ra phân loại sai có tương quan (mục 4).

Đăng ký chỉ hứa "báo nổi bật" cùng DR9, và DR9 chỉ áp cho bộ tách LLM (needs_llm), không phải cho các quy tắc. Vì thế cần một độ nhạy định lượng được đăng ký **trước khi chạy** (mục 1). Không có nó, người phản biện Q1 sẽ đọc mọi con số chính là "phụ thuộc bộ chấm có độ chính xác chưa đạt". Việc này làm được trong ngân sách hiện có: kiểm toán AI không tốn tiền.

**Cụm.** Họ xung đột gần như không nhóm được gì: 158/191 họ chỉ có một mẩu, nên bootstrap theo họ gần với bootstrap theo mẩu. Phụ thuộc thật nằm ở cấp văn bản (23 văn bản; một văn bản chiếm tới 20,2% tập H1). Độ nhạy B.10 (cụm theo văn bản) vì thế không chỉ là phụ. Câu cảnh báo đã viết sẵn ở §5.3 cần được giữ nguyên văn nếu hai cách cụm cho kết quả khác nhau.

**RQ3: giả định trao đổi được.** Phép chia ngẫu nhiên theo mẩu chỉ bảo đảm trao đổi được trong quần thể hữu hạn của tập chạy. Các mẩu cùng văn bản nằm ở cả cal lẫn test. Chế độ (b) mới là phép thử chuyển giao thực sự. Kiểm vi phạm theo "rủi ro pool" có tính cả chính phần cal: chỉ số vi phạm này là một Bernoulli duy nhất và tương quan với U. 500 lần chia lại chỉ kiểm cài đặt, đúng như đăng ký tự nói. Vấn đề còn thiếu là cơ cấu tập chạy (mục 3): mẩu xung đột chiếm 48% trong tập chạy so với khoảng 4,6% trong kho. Vì vậy "rủi ro toàn kho" trong mã không phải rủi ro của kho.

**Rò rỉ.** Mẫu kiểm 1 và 2 tách rời nhau và đều nằm ngoài split. Bộ chấm 1.3.4 được sửa từ đầu ra của mẫu 1, nhưng mẫu 1 đã bị loại khỏi phân tích. Một nguồn rò còn sót: mẩu thí điểm `P-anaphylaxis_ocr-04` không tìm lại được, nên mẩu chính tương ứng (nếu có) không mang cờ `pilot`. Ảnh hưởng nhỏ, nhưng nên ghi lại. Rò rỉ lớn hơn nằm ở mã chứ không ở dữ liệu: cơ chế lặng lẽ chuyển sang split_map (mục 2).

**Phần cứng.** Gán phần cứng theo nguyên ô giữ cho mọi so sánh trong ô và mọi kiểm định H1–H4 (đều greedy, chạy trên laptop) không bị nhiễu bởi phần cứng. Ô duy nhất chạy trên Modal chỉ đi vào đặc trưng consistency của RQ3 cho vistral, nên vẫn ước lượng được và không thiên lệch cho các giả thuyết xác nhận. Tuy vậy, con số 94,9% cần một mốc so (mục 8).

**Lỗi trích xuất và nhóm xung đột.** Mẩu có giá trị Bộ Y tế bị ghi sai, trong khi giá trị đúng trùng với giá trị nước ngoài, sẽ thổi phồng π_f. Điểm lật B.20 xử lý được trường hợp này, nhưng đầu vào của nó chưa được chốt (mục 5). κ của bước kiểm ngữ cảnh chỉ 0,44 (Addendum 2 §3.2), nên lỗi ghép cặp ngoại cũng phải được tính vào.

**Kết luận.** Không có lỗi chết người. Cần một Addendum 4 trước khi chạy chính, gồm các mục 1, 3, 5, 6, 7, cùng driver đã có test (mục 2).
