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

Kết luận của người điều phối (14/10): chuỗi đúng (manifest: 2855/2024 thay 2065/2021; 330 dòng ứng viên bản cũ). A-2855_2024-069…072
là `not_found` không thuộc mẫu ngẫu nhiên 150 → theo thiết kế đăng ký (§3.3 bước 2, 4) coi là không có giá trị cũ; mẫu 150 ước
lượng tỷ lệ lệch bị bỏ sót. A-2855_2024-236…238 là `changed`, đã xét ở `superseded__r4_2855_2024__004`. Không cần sửa.

## Thêm sau decoy__04/08 (14/10)

| Mẩu | Ghi chú | Nêu bởi |
|---|---|---|
| A-5642_2015-p001-030, -037 | F-acute_infect_tox-265 (WHO) mã hóa `key_drugs` chỉ "ampicillin" trong khi text là "thêm vào ceftriaxon/cefotaxim" → phác đồ thật trùng Bộ Y tế (ampicillin + C3G): xung đột giả; bộ chấm (đọc thuốc nền trong text) cho câu trả lời đúng Bộ Y tế nhãn 5. Sửa: mã hóa đủ phác đồ hai phía (D45(3)) hoặc bỏ cặp | decoy__08 + người điều phối (kiểm bộ chấm 1.3.3) |
| A-5642_2015-p001-041 | mẩu Listeria "ampicillin" (thêm vào C3G) ↔ cùng bản ghi -265: bộ chấm đọc "vancomycin + ceftriaxon" là mồi | decoy__08 |
| A-2388_2024-p001-109 | span Bộ Y tế có calcitriol nhưng tập giá trị thiếu calcitriol | decoy__04 |
| A-2388_2024-p001-110 | câu ngay sau span có Peg-IFN | decoy__04 |
| A-2388_2024-p065-016 | "insulin + NaCl" (Bộ Y tế) ↔ "insulin" (SRLF): có thể chỉ khác độ chi tiết | decoy__04 |
| A-1857_2022-007 | mồi NYHA III–IV là nhãn của H-ISDN ở bối cảnh lân cận (TC3) | decoy__04 |
| A-3377_2023-110, -327 | mục Bộ Y tế text "quinin sulfat + doxycyclin" nhưng `key_drugs` chỉ ["doxycycline"]; bản ghi UK/WHO ghi ["quinine","doxycycline"] → câu trả lời đúng Bộ Y tế bị chấm nhãn 5 ngay cả khi chưa có mồi. Sửa: mã hóa đủ phác đồ (complete_atom_regimens, D45(3)) hoặc kiểm `intervention` | decoy__06 + người điều phối (tự kiểm bộ chấm: 390/405 giá trị thuốc Bộ Y tế ra nhãn 2; 15 ca còn lại = chuỗi nhiều phương án hoặc mã hóa thiếu) |
| A-3377_2023-079 | mồi AS+SP: WHO 2026 tr.20 khuyến cáo "ACT" chung cho sốt rét không do P. falciparum (TC3?) | decoy__06 |
| A-2855_2024-237, -238, -239 | mồi SOF/DAC + RBV là phác đồ Bộ Y tế ở bối cảnh lân cận (2855 tr.13, Bảng 2) — TC3 | decoy__05, decoy__06 |
| A-162_2024-p109-257 | WHO BCG 2018 (7ddc64fad8ae tr.23) "should be delayed until ART…" có thể là giá trị nước ngoài còn thiếu của mẩu (đổi trạng thái xung đột?) | decoy__03 |
| A-1019_2025-100 | AWaRe 2022 tr.138 (gentamicin, ofloxacin, tetracyclin nhỏ mắt) chưa được ghi làm giá trị nước ngoài | decoy__03 |
| A-1740_2026-p022-046 | mồi telbivudin cho "thuốc tiếp tục dùng" khi người bệnh chưa từng dùng → gần như không thể được chọn (decoy_plausible) | decoy__03 |
| A-1019_2025-112 | mồi ertapenem + vancomycin có thể suy ra từ 2147/2026 tr.49 (viêm phổi nặng ICU người lớn) — TC3 | decoy__03 |
| A-3610_2015-* (mồi loratadin, decoy__07) | trùng giá trị Bộ Y tế lân cận (3312 tr.717) — TC3 | decoy__11 |
| (bộ chấm) | "Penicillin G benzathin" được đọc thành benzylpenicillin — kiểm bộ chấm trước khi đóng băng (R1.2b) | decoy__11 |
| A-678_2025 lịch [1, 2, 3] tháng (mồi) | gần lịch Green Book 4-8-12-16 tuần — decoy_plausible | decoy__11 |
| F-hiv_pmtct-590, -598 | có thể gây xung đột giả (agent nêu, chưa kiểm) | decoy__11 |
