# Kho HIV/PLTMC — việc tiếp theo do agent xét cặp ghi nhận (2/10/2026)

Nguồn: báo cáo trả về của các lô xét cặp `foreign__r2_hiv_pmtct__*` (agent AI). Đây là đầu vào cho lần cập nhật kho
tiếp theo của nhóm `hiv_pmtct` (prompt chuẩn `scripts/workflows/prompts/foreign_store_update.md`); mỗi mục phải kiểm
lại với nguồn đã băm trước khi sửa. Giữ record_id cũ (quyết định ghép đang trỏ tới).

| # | Bản ghi / mẩu | Ghi nhận | Việc đề xuất | Lô báo |
|---|---|---|---|---|
| 1 | F-hiv_pmtct-195 (PSA 1–2 năm), F-hiv_pmtct-223 (CD4 ≥ 200, ≥ 5 tuổi) | Giá trị chỉ nằm trong `text`, chưa mã hóa thành mục số nên mã không ghép được | Mã hóa giá trị số (num, đơn vị chuẩn) từ cùng nguồn/vị trí nếu nguồn nêu đúng như vậy | r2 hiv 12 |
| 2 | Bản ghi mới F-hiv_pmtct-111 … -464 (cập nhật kho 2/10) | Chưa nằm trong ứng viên của vòng r2 | Vòng ứng viên mới (r7) sau khi mọi kho cập nhật xong | r2 hiv 12 |
| 3 | Mẩu STI của QĐ 5968/2021 tr.133–138 (giang mai, lậu, chlamydia, herpes; 56 mẩu) | Kho không có bản ghi thuốc đầu tay/liều/thời gian cho lậu, chlamydia, herpes (giang mai chỉ có liều BPG, erythromycin, ceftriaxon thai kỳ) nên các mẩu này không có đối ứng | Thu thập có đích (prompt `foreign_targeted_collect.md`) từ nguồn chính thức mở: hướng dẫn STI của WHO (US/WHO_global), CDC STI Treatment Guidelines (US); mỗi ô một bản ghi, chỉ ô có mẩu Bộ Y tế tương ứng | r2 hiv 13 |
