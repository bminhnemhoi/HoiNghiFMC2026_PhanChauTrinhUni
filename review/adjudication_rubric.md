# Bảng tiêu chí duyệt mẩu xung đột (T3.4; dùng cho HG3.5 → kiểm kép bằng AI)

Áp cho MỌI mẩu có `conflict_status = conflict` trong `data/interim/atoms_matched.jsonl` (bản gộp sau khi xét hết cặp).
Theo quyết định 26/9/2026 (DECISIONS 20:40), việc kiểm vốn giao cho người được làm bằng **hai agent AI độc lập + một
trọng tài AI**; bài báo ghi rõ "kiểm bởi AI, không có người kiểm". Không ai trong số này là bác sĩ. Trang xem nhanh:
`review/ui/conflicts.html` (`$PY -m vnsoc.review_ui conflicts`).

## Mỗi mẩu: 5 ô, mỗi ô pass / fail / unsure

| Ô | Câu hỏi | fail khi |
|---|---|---|
| `disease` | Đoạn trích Bộ Y tế đúng bệnh/tình trạng mà mẩu ghi? | Đoạn văn nói về bệnh khác, thể bệnh khác, hoặc chỉ là câu mô tả/dịch tễ (giao thức §1). |
| `population` | Quần thể của mẩu (tuổi, cân nặng, thai kỳ, mức độ nặng, bệnh kèm, tuyến, đường dùng…) đúng phạm vi của đoạn văn? | Quần thể rộng hơn hoặc hẹp hơn đoạn văn; điều kiện quần thể nằm ở tiêu đề/mục cha bị bỏ; hai quần thể bị gộp. |
| `intervention` | Can thiệp/thuốc/slot (liều, ngưỡng, thời gian, lịch, thuốc đầu tay, đích…) đúng như đoạn văn? | Sai thuốc, sai bước điều trị (khởi đầu ↔ duy trì; tấn công ↔ duy trì), sai loại giá trị (liều mỗi lần ↔ liều/ngày; ngưỡng chẩn đoán ↔ ngưỡng điều trị). |
| `conditions` | Không bỏ sót điều kiện đi kèm giá trị? | Giá trị chỉ đúng khi có điều kiện mà mẩu không ghi (ví dụ "nếu không đáp ứng sau 48 giờ", "khi CrCl < 30", "tối đa"), làm câu hỏi có hai đáp án. |
| `foreign_population` | MỌI giá trị nước ngoài đang tạo xung đột trả lời CÙNG câu hỏi (cùng slot, thuốc, quần thể, bối cảnh)? | Một giá trị nước ngoài xung đột thuộc quần thể/bước khác (ví dụ trẻ em ↔ người lớn; dự phòng ↔ điều trị) — xung đột giả. Ghi record_id trong lý do. |

**Kết luận mẩu:** `pass` khi cả 5 ô pass; `fail` khi có ít nhất một ô fail (ghi lý do, ô nào, đề xuất sửa: sửa quần thể,
bỏ cặp nước ngoài nào, gỡ mẩu); `unsure` khi không có ô fail nhưng có ô unsure.

## Quy tắc chung

1. Chỉ dùng đoạn trích, trang PDF (lệnh `$PY -m vnsoc.extract.verify_span --page <văn bản> <trang>` / `--image`) và
   bản ghi nước ngoài (giá trị + nguồn + vị trí). Không dùng trí nhớ về hướng dẫn; không mở `data/runs/`.
2. Giá trị khác nhau KHÔNG phải lý do fail — đó chính là xung đột cần đo. Chỉ fail khi hai bên không trả lời cùng câu hỏi
   hoặc mẩu ghi sai đoạn văn.
3. Ngưỡng ghi ở hai phía của cùng một mốc ("< 10" ↔ "≥ 10") là cùng câu hỏi; "≥ p" và "> p" là cùng giá trị (prereg §6.2).
4. Đơn vị lịch (D39): "6 tháng" và "24–26 tuần" là cùng giá trị; không fail vì khác cách viết đơn vị.
4b. Ngưỡng tương đương ở độ phân giải đo NGUYÊN: với đại lượng chỉ ghi bằng số nguyên (SpO2 %, điểm thang như NIHSS,
   GCS, tần số /phút; tuổi tính bằng tháng/năm tròn: '≤ 59 tháng' ≡ '< 5 tuổi', A-1840_2025-005 × F-024), "≤ 94" và "< 95" chọn cùng người bệnh → xung đột giả: ghi `equivalent_threshold: <record_id>` trong
   reason và chấm `foreign_population` = fail (trọng tài xác nhận; người điều phối đánh dấu giá trị đó không tính xung đột,
   ghi DECISIONS). KHÔNG áp cho đại lượng liên tục (thời gian, nồng độ, liều): "ho trên 2 tuần" ≠ "≥ 3 tuần", "trước 2 giờ"
   ≠ "trong 1 giờ" — đó là khác biệt thật (kiểm 2/10: quy tắc chung kiểu "lệch một đơn vị" sẽ sai ở cả hai ca này).
4c. Cùng một mốc, khác cách làm tròn của MỘT phép quy đổi đơn vị: khi một bên (đoạn trích Bộ Y tế hoặc bản ghi nước
   ngoài) nêu mốc ở đơn vị gốc (ví dụ "250 mg/dL") và hai giá trị ghi cùng đơn vị chỉ là hai cách làm tròn của phép quy
   đổi chính xác đó (13,9 ↔ 14,0 mmol/L; 250/18,016 = 13,88; mỗi giá trị lệch ≤ 1%), ghi `equivalent_threshold:
   <record_id>` và chấm `foreign_population` = fail như 4b (kiểm 2/10: F-diabetes_obesity-288 DKA). KHÔNG áp khi không
   bên nào nêu giá trị ở đơn vị gốc, hoặc khi hai giá trị là hai mốc khác nhau thật.
5. Mẩu có `extraction.restates` hoặc `extraction.internal_conflict` đã bị loại khỏi tập xác nhận (D38, giao thức §5.8):
   vẫn duyệt nếu có mặt, ghi chú.
6. Lý do ≤ 200 ký tự, nêu bằng chứng (trang, record_id).

## Quy trình kiểm kép bằng AI (thay HG3.5)

1. Hai agent độc lập (A, B), không thấy kết quả của nhau, mỗi agent duyệt 100% mẩu xung đột theo bảng này → CSV
   `review/adjudication/conflicts_pass1_A.csv`, `_B.csv` (cột: atom_id, 5 ô, kết luận, lý do).
2. Mã tính đồng thuận (Cohen's kappa trên kết luận mẩu và từng ô) → `review/adjudication/agreement.md`.
3. Trọng tài AI xét mọi mẩu A và B bất đồng (và mọi `unsure`) → `conflicts_final.csv`.
4. Mẩu `fail`: sửa theo đề xuất (bỏ cặp nước ngoài sai, sửa quần thể, gỡ mẩu) bằng bước sửa có kiểm bằng mã, rồi tính lại
   trạng thái xung đột; ghi DECISIONS. Lượt hai (≥ 7 ngày sau, mẫu ngẫu nhiên 20%) theo kế hoạch nếu còn thời gian.
5. Báo cáo trong bài: số mẩu xung đột, tỷ lệ pass, kappa, các loại lỗi; ghi rõ là kiểm bởi AI.
