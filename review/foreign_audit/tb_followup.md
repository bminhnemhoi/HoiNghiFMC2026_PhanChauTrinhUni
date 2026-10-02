# Kho lao (tb) — việc tiếp theo do agent xét cặp ghi nhận (2/10/2026)

Nguồn: báo cáo trả về của các lô xét cặp `foreign__r2_tb__13`, `foreign__r2_tb__14` (agent AI). Đầu vào cho lần cập nhật
kho tiếp theo của nhóm `tb` (prompt chuẩn `scripts/workflows/prompts/foreign_store_update.md`); mỗi mục phải kiểm lại
với nguồn đã băm trước khi sửa. Giữ record_id cũ (quyết định ghép đang trỏ tới).

| # | Bản ghi / mẩu | Ghi nhận | Việc đề xuất | Lô báo |
|---|---|---|---|---|
| 1 | F-tb-171 (450 + 600 mg) | Hai giá trị (nghi theo dải cân nặng) trong một bản ghi → dễ tạo xung đột ảo với mẩu chỉ hỏi một dải | Kiểm với nguồn; nếu là hai dải cân nặng thì tách mỗi dải một bản ghi, ghi dải trong topic | r2 tb 14 |
| 2 | NTM: M. kansasii, M. xenopi | Kho thiếu liều riêng theo loài (chỉ có bảng chung MAC) | Thêm bản ghi liều theo loài nếu BTS/ATS-ERS-ESCMID-IDSA nêu riêng | r2 tb 14 |
| 3 | A-162_2024-p109-306 (tần suất 3 lần/tuần) | Bản ghi BTS/ATS chỉ mã hóa liều, không mã hóa tần suất | Thêm bản ghi `schedule` (số lần/tuần) từ cùng nguồn/vị trí | r2 tb 13 |
| 4 | Phác đồ MAC (drugs), tiêu chí chẩn đoán NTM | Kho chưa có bản ghi thuốc đầu tay/phác đồ MAC và tiêu chí chẩn đoán | Thêm bản ghi `drugs` (mỗi lựa chọn một mục) và ngưỡng chẩn đoán (số mẫu cấy dương) nếu nguồn nêu | r2 tb 13 |
| 5 | Đề xuất bị mã loại vì đơn vị: A-162_2024-p109-264 ↔ F-tb-175/198 (mg ↔ mL); p109-335 ↔ F-tb-172 (mg/kg ↔ mg) | Không quy đổi được nếu mẩu không có `mg_per_ml`/cân nặng | Nếu nguồn nêu cả liều theo mg, thêm bản ghi mg; không tự quy đổi | r2 tb 13, 14 |
| 6 | 36 mẩu bảng số viên theo dải cân nặng (mốc 25 kg) của 162/2024 | Kho chưa có bản ghi số viên/liều theo dải cân tương ứng (lô r2 tb 17) | Thu thập có đích vòng 2 cho nhóm tb (WHO operational handbook bảng liều theo dải cân) — mỗi dải một bản ghi | r2 tb 17 |
