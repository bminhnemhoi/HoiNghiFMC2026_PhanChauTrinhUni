# Kho tăng huyết áp — việc tiếp theo do agent xét cặp ghi nhận (2/10/2026)

Nguồn: báo cáo trả về của lô xét cặp `foreign__r2_hypertension__03` (agent AI). Đầu vào cho lần cập nhật kho tiếp theo của
nhóm `hypertension` (prompt chuẩn `scripts/workflows/prompts/foreign_store_update.md`); mỗi mục phải kiểm lại với nguồn
đã băm trước khi sửa. Giữ record_id cũ. ESC/ESH: không thêm bản ghi mới khi HG2.6c chưa có quyết định.

| # | Bản ghi / mẩu | Ghi nhận | Việc đề xuất | Lô báo |
|---|---|---|---|---|
| 1 | F-hypertension-072 | Nhánh > 200/120 chỉ nằm trong `text`, chưa mã hóa → cặp với A-…-199 phải để no | Tách nhánh đó thành bản ghi riêng (kiểu bp) nếu nguồn nêu | r2 hypertension 03 |
| 2 | F-hypertension-098 (doxazosin) | Mã ứng viên kéo bản ghi này cho mọi mẩu liều (kể cả metformin/gliclazide) | Kiểm topic/giá trị; topic phải nêu rõ thuốc để bộ chấm điểm ứng viên không ghép sai | r2 hypertension 03 |
| 3 | Thuốc thiếu trong kho | Captopril, ramipril/chlorthalidone liều duy trì, metoprolol, acebutolol | Thu thập có đích vòng 2 đang chạy (2/10) có thể phủ một phần; phần còn lại bổ sung khi cập nhật kho | r2 hypertension 03 |
