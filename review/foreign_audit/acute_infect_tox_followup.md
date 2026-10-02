# Kho acute_infect_tox — việc tiếp theo do agent xét cặp ghi nhận (2/10/2026)

Nhóm đã ĐẠT kiểm độc lập (review/foreign_audit/acute_infect_tox.md); các mục dưới đây do các lô xét cặp
`foreign__r2_acute_infect_tox__06/07` và `foreign__r6_acute_infect_tox__01` ghi nhận. Đầu vào cho một lần cập nhật
kho (prompt chuẩn `scripts/workflows/prompts/foreign_store_update.md`); kiểm lại với nguồn đã băm trước khi sửa; giữ
record_id cũ.

| # | Bản ghi / mẩu | Ghi nhận | Việc đề xuất | Lô báo |
|---|---|---|---|---|
| 1 | F-acute_infect_tox-040 | Gộp liều mg/kg và liều trần mg trong một bản ghi nên mã chặn cặp thật với A-…-p100-136/-137 | Tách liều theo cân nặng và liều tối đa thành hai bản ghi | r6 acute 01 |
| 2 | F-acute_infect_tox-199 ↔ A-…-p100-122 | Cặp thật bị chặn ở bộ lọc thuốc (agent ghi 'HTKN ≠ prednisolon') | Kiểm topic/thuốc của bản ghi; sửa topic nếu ghi nhầm thuốc | r6 acute 01 |
| 3 | F-acute_infect_tox-173 (succimer) | Liều theo mg/m² không ghép được với mẩu theo mg/kg | Nếu nguồn nêu cả mg/kg, thêm bản ghi mg/kg; không quy đổi mg/m² ↔ mg/kg | r2 acute 06 |
| 4 | F-acute_infect_tox-222, -223, -230 | Bản ghi chỉ mã hóa một phần (gộp nhiều ô trong một bản ghi, như F-040) nên mã ghép theo kiểu/đơn vị với mẩu khác ô | Tách mỗi ô (liều, khoảng cách, thời gian, mốc) một bản ghi; bản cũ ghi note "đã tách thành F-…" | r5 acute 01 |
| 5 | Viêm màng não/nhiễm khuẩn (5642/2015) | Kho thiếu bản ghi cho ceftazidim, penicillin G, rifampicin, vancomycin; thời điểm dùng dexamethason; dự phòng Hib; thời gian kháng sinh theo tác nhân (tụ cầu, Gram âm, kị khí) | Thu thập có đích (vòng 2) hoặc cập nhật kho: mỗi ô một bản ghi, chỉ ô có mẩu Bộ Y tế tương ứng | r5 acute 02 |
