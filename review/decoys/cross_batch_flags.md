# Cờ liên lô từ các agent đề xuất mồi (T3.3, 14/10/2026)

Agent đề xuất mồi (AI, không phải bác sĩ) nêu khi kiểm một lô thì thấy bằng chứng liên quan tới mẩu của lô KHÁC. Người
điều phối chưa tự mở các nguồn này. Mỗi dòng được chuyển cho kiểm kép AI đợt thuốc/phân loại/lịch (T3.4: `decoy_tc3`,
`conditions`, `foreign_population`). Mồi bị chấm không hợp lý thì sinh lại theo §6.4 (`atom_flags.regenerate_decoy`).

## Mồi có thể trùng nguồn đã biết (TC3)

| Mẩu | Lô | Mồi | Bằng chứng do agent nêu | Nêu bởi |
|---|---|---|---|---|
| A-2388_2024-p065-106 | decoy__01 | telbivudin | APASL 2015 (PMC4722087), khuyến cáo 3.13.6.1: "entecavir or telbivudine" đầu tay ở người suy thận | decoy__05 |
| A-2388_2024-p065-187, -189 | decoy__02 | SOF + RBV | SmPC WHO-PQ HP009: SOF + RBV 24 tuần cho kiểu gen 1/4/5/6 không dùng được IFN | decoy__05 |
| A-3377_2023-068 ↔ P-malaria_ocr-01 | decoy__02 / thí điểm | pyronaridin–artesunat (mồi của mẩu thí điểm) | không dùng ở thai 3 tháng đầu (3377/2023 tr.16 Bảng 3; WHO 2026 tr.17) — A-3377_2023-068 đã được đánh dấu không có mồi vì lý do này | decoy__02 |

## Có thể là xung đột giả (kiểm `conditions` / `foreign_population`)

| Mẩu | Ghi chú của agent | Nêu bởi |
|---|---|---|
| A-2855_2024-069 … -072 | Bộ Y tế có lựa chọn "+RBV 12 tuần" trùng giá trị nước ngoài, nhưng `vn` của mẩu chỉ ghi phác đồ không RBV | decoy__05 |
| A-2388_2024-p065-270 | đoạn văn Bộ Y tế nêu cả patiromer và SZC, nhưng `vn` chỉ có SPS và CPS | decoy__05 |

## Chuỗi thay thế

| Văn bản | Ghi chú của agent | Nêu bởi |
|---|---|---|
| 2855/2024 | bản cũ 2065/2021 (Bảng 2 tr.7, Bảng 7 tr.12) chưa gắn vào `superseded` của các mẩu 2855/2024 — kiểm manifest/chuỗi thay thế | decoy__05 |
