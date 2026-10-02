# Kho CKD — việc tiếp theo do agent xét cặp ghi nhận (2/10/2026)

Nguồn: báo cáo trả về của các lô xét cặp `foreign__r2_ckd__10…22` và `foreign__r6_ckd__01` (agent AI). Đây là đầu vào
cho lần cập nhật kho thứ hai của nhóm `ckd` (prompt chuẩn `scripts/workflows/prompts/foreign_store_update.md`); mỗi mục
phải kiểm lại với nguồn đã băm trước khi sửa. Giữ record_id cũ (quyết định ghép đang trỏ tới).

| # | Bản ghi / mẩu | Ghi nhận | Việc đề xuất | Lô báo |
|---|---|---|---|---|
| 1 | F-ckd-101, F-ckd-083 | Một bản ghi gộp hai đại lượng (ferritin và TSAT, hai đơn vị) nên mã không ghép được với mẩu p033-137/-138 | Tách mỗi đại lượng một bản ghi mới; bản cũ ghi note "đã tách thành F-…" | r6 ckd 01 |
| 2 | F-ckd-230, F-ckd-423 (UKKA, MRA, eGFR < 30) | Đơn vị ghi 'ml/min' trong khi ngưỡng là eGFR | Nếu nguồn nêu eGFR (mL/min/1.73 m²) thì sửa đơn vị thành 'mL/min/1.73m2'; nếu là CrCl thì giữ và ghi rõ trong topic | r2 ckd 14 |
| 3 | F-ckd-326, F-ckd-332, F-ckd-333 | Chỉ mã hóa liều; khoảng cách giữa các liều nằm trong text nên mẩu p161-098/106/108/110 (khoảng cách) không ghép được | Thêm bản ghi riêng cho khoảng cách (num, đơn vị thời gian) từ cùng nguồn/vị trí | r2 ckd 21 |
| 4 | FSGS (KDIGO GN) | Kho thiếu ô prednisolon 2 mg/kg cách ngày và tối đa 80 mg/ngày | Thêm bản ghi nếu nguồn KDIGO hiện hành nêu | r2 ckd 20 |
| 5 | Chỉnh liều kháng sinh theo CrCl (25+ mẩu 2388/2024 tr.120–123) | Kho không có bản ghi nào cho slot này | Tìm nguồn chính thức mở (không vượt tường phí); không có thì ghi khoảng trống trong báo cáo | r2 ckd 15, 16 |
| 6 | Mẩu A-2388_2024-p129-140 | Bộ Y tế ghi g/kg, bản ghi mg/kg (nghi lỗi in ở một phía) | Kiểm lại giá trị và đơn vị của bản ghi với nguồn; KHÔNG sửa mẩu Bộ Y tế | r2 ckd 19 |
| 7 | F-ckd-032 (KDIGO 2012) | Ấn bản cũ | Bảo đảm note 'bị thay bởi …' và có bản ghi ấn bản hiện hành cho cùng câu hỏi | r2 ckd 10 |
| 8 | F-ckd-243, F-ckd-244 | Mã hóa điểm cuối khác (đào tạo, đánh giá trưởng thành) so với topic | Kiểm topic/giá trị với nguồn; sửa topic cho đúng | r2 ckd 11 |
| 9 | Mẩu HA kiểu num (A-2388_2024-p033-023/024/029/030) | Đối ứng thật là bản ghi kiểu bp nên mã không ghép | Nếu nguồn nêu riêng ngưỡng tâm thu, thêm bản ghi num mmHg cho đúng đại lượng | r6 ckd 01 |
| 10 | A-2388_2024-p033-349, -368 ↔ F-ckd-416 (canxi TM: mẩu 1 g ≈ 10 ml gluconat 10%, bản ghi 30 ml gluconat 10%) | Không quy đổi g ↔ ml vì mẩu thiếu `mg_per_ml` trong context | Nếu đoạn trích Bộ Y tế nêu nồng độ (gluconat canxi 10%), bổ sung `context.mg_per_ml` = 100 cho mẩu bằng bước sửa có kiểm span, rồi xét lại cặp; không tự quy đổi | r5 ckd 01 |
| 11 | A-2388_2024-p033-122 ↔ F-ckd-437 (Hb "mỗi 3 tháng" ↔ "≥ 2 lần/năm") | Khoảng cách (tháng) và tần suất (lần/năm) chưa có đường quy đổi trong bộ đọc | Lỗ hổng chung của kiểu lịch; cân nhắc quy tắc quy đổi khoảng cách ↔ tần suất trong bộ chấm (ghi DECISIONS, trước đóng băng bộ chấm) — chưa làm | r5 ckd 01 |
