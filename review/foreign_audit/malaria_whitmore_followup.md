# Kho sốt rét / Whitmore — việc tiếp theo do agent xét cặp ghi nhận (2/10/2026)

Nguồn: báo cáo trả về của lô `foreign__r5_malaria_whitmore__03` (agent AI). Đầu vào cho lần cập nhật kho tiếp theo của
nhóm `malaria_whitmore`; mỗi mục phải kiểm lại với nguồn đã băm. Giữ record_id cũ.

| # | Bản ghi / mẩu | Ghi nhận | Việc đề xuất | Lô báo |
|---|---|---|---|---|
| 1 | A-…-189 ↔ F-026 (mg/kg/tuần ≠ mg/kg); A-…-221 ↔ F-072, F-074 và A-…-232 ↔ F-068 (mg/kg/lần ≠ mg/kg/ngày) | Đối ứng thật nhưng đơn vị không quy đổi được nên mã chặn | Nếu nguồn nêu liều theo đúng đơn vị của mẩu (mỗi lần/mỗi ngày), thêm bản ghi đơn vị đó; không tự quy đổi khi cần giả định số lần | r5 malaria 03 |
| 2 | Primaquin cho nhóm G6PD bán thiếu (A-…-193) và không xét nghiệm G6PD (A-…-196, -197) | Kho chưa có bản ghi thời gian điều trị cho hai nhóm này | Thu thập (WHO malaria guidelines, CDC) nếu nguồn nêu | r5 malaria 03 |
| 3 | A-…-237 ↔ F-067 (CDC 100 mg × 2 lần/ngày) | Nghi concordant giả vì mã so theo liều mỗi lần | Kiểm ở bước kiểm kép (ô `intervention`: liều mỗi lần ↔ liều/ngày) | r5 malaria 03 |
