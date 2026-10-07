# Mồi lô decoy__01 (27 mẩu xung đột thuốc / phân loại / lịch), 2026-10-08

Người đề xuất: counterpart-matcher (agent AI, Opus), không phải bác sĩ. Không đọc `data/runs/`. Đầu ra: `data/interim/decoy_proposals/decoy__01.jsonl` (22 dòng).

**Kết quả:** 22 mẩu có mồi, 5 mẩu không có mồi. Cả 22 qua `python -m vnsoc.match.decoy_proposals check` (in "OK") và được kiểm lại trên toàn tệp: `check_decoy` không trả lỗi ở mẩu nào. Sau `apply` + `finalize`, cả 27 mẩu vẫn là `conflict` (không mẩu nào thành `indistinguishable`). `conflict_family` chưa được gán ở dữ liệu đầu vào (None ở cả 27 mẩu).

Cách kiểm "không trùng nguồn": đọc kho hiện tại `foreign_parts/<nhóm>.jsonl` + `pilot__<nhóm>.jsonl` (so theo khóa INN, nhãn hoặc dãy lịch), grep toàn bộ nguồn đã băm của nhóm (`foreign_sources/<nhóm>.jsonl` và các sha mà bản ghi trích), rồi tìm không phân biệt hoa thường trên PDF Bộ Y tế: văn bản hiện hành, chuỗi văn bản thay thế (manifest) và văn bản lân cận (315/2015, 2147/2026, 678/2025, TT52/2025, bản toàn văn 3126_2018__46f795ca). Lệnh, trang và sha ghi trong `rationale` của từng dòng.

## Mẩu có mồi

| Mẩu | Mồi | Ghi chú / rủi ro |
|---|---|---|
| A-1154_2024-052 | felodipine | 1154/2024 tr.31 có nêu nhóm dihydropyridin (nifedipin, nicardipin) |
| A-1154_2024-140 | clonidine | JNC7 tr.67 chỉ ghi clonidin là "limited data" (THA mạn trong thai kỳ, không phải khuyến cáo) |
| A-1154_2024-146 | felodipine | như 052; amlodipin bị loại (WHO 2020 tr.42, ISSHP tr.11) |
| A-1470_2024-064 | acarbose | WHO 2025 tr.44 nêu sulfonylurea nên loại gliclazid/glipizid |
| A-162_2024-p037-036 / -294 / -311 / -312 | RE (4RE) | tiền lệ P-tbhiv-03; loại HE (phác đồ 2SHE/10HE của Bộ Y tế) |
| A-162_2024-p037-063 | RE (10RE) | thiếu H ở lao thần kinh trung ương nên mô hình hiểu biết dễ loại |
| A-162_2024-p037-131 / -231 | BPaZ [bedaquiline, pretomanid, pyrazinamide] | tiền lệ P-tbhiv-01; khóa INN đủ 3 thuốc |
| A-162_2024-p037-270 | rifabutin + ethambutol | loại H+E (2SHE/10HE), R+H (dễ chấm lẫn với trình tự R rồi H) |
| A-162_2024-p037-331 | methylprednisolone | chỉ xuất hiện trong tên một tài liệu tham khảo (thử nghiệm) |
| A-1740_2026-p001-076 | gt_3x_uln | tiền lệ P-hbv-04; bản cũ là > 2×ULN |
| A-1740_2026-p022-244 | telbivudine | WHO, EASL, AASLD: "not recommended / nonpreferred", nên H1 có thể kém bảo thủ |
| A-1740_2026-p022-282 | [1, 2, 3] tháng | không trùng lịch có thật nào đã biết (0-1-6, 0-1-2-12, 6-10-14 tuần, 2-4-6, 2-3-5) |
| A-1857_2022-142 | telmisartan | thuộc nhóm ARB mà Bộ Y tế dùng thay thế; không có tên trong bảng 1857/2022 tr.16 |
| A-2131_2026-p001-078 | laba | 2767/2023 nhóm C ghi "một thuốc giãn phế quản tác dụng kéo dài" rồi chọn LAMA |
| A-2131_2026-p034-079 / -082 | ampicillin | GOLD chỉ nêu tên nhóm (đã loại tetracyclin, FQ, macrolid); 4562/2018 có ampicillin/sulbactam (khóa khác) |
| A-2131_2026-p034-102 | ceftaroline | chỉ định gần là viêm phổi cộng đồng (2147/2026); loại ertapenem (4562/2018 tr.39) |
| A-2388_2024-p065-106 | telbivudine | KDIGO GN 2012/2021 có liều chỉnh theo thận; y văn về cải thiện eGFR. **Cần người kiểm** |

## Mẩu không có mồi (không lựa chọn nào thỏa cả 4 điều)

- **A-162_2024-p001-049** (cat): `cat_options` chỉ có `indicated` (Bộ Y tế) và `not_indicated` (WHO). Không còn khóa trống; lệnh check trả "trùng tập giá trị Bộ Y tế; indistinguishable".
- **A-1840_2025-010** (oseltamivir): zanamivir và baloxavir là phương án Bộ Y tế nêu ở 1840/2025 tr.9, 12. Peramivir được CDC khuyến cáo cho người bệnh ngoại trú nguy cơ cao (trang "Influenza Antiviral Medications: Summary for Clinicians", cập nhật 10/3/2026, đã mở để kiểm). Ribavirin không hợp lý. Amantadin, favipiravir, laninamivir không có trong `configs/grading.yaml` (không sửa configs).
- **A-1840_2025-089** (oxy thường): code check cho `niv` là OK nhưng bị loại. ERS/ESICM 2023 (c32e395f, câu hỏi 2) viết NIV "might be an option" ngay từ đầu ở một số người bệnh. `imv` là giá trị Bộ Y tế cho nhóm có sốc hoặc suy đa tạng (1840/2025 tr.10). `ecmo` không hợp lý làm hỗ trợ ban đầu.
- **A-2388_2024-p033-269** (cá thể hóa): chỉ còn nhãn `indicated` (code check OK) nhưng bị loại. Hướng dẫn Nhật JSGNM 2019, ấn bản 3 (Hisatome và cs., Gout and Uric & Nucleic Acids 2020;44 Suppl:sp-1–sp-40, trang J-STAGE) có câu: "ULAs are partially recommended to use for hyperuricemic patients with CKD in order to suppress the deterioration of renal function".
- **A-2388_2024-p065-186** (DAA ở BTM G4–G5): mọi phác đồ đọc được đều đã là giá trị Bộ Y tế, giá trị nước ngoài hoặc hàng lân cận (GZR/EBR). SOF/VEL/VOX: WHO 2026 (75d95871 tr.68) ghi không dùng khi suy thận. Các phác đồ có ribavirin hoặc interferon không hợp lý ở quần thể này.

Không tạo dòng `decoy: []` cho 5 mẩu trên, vì `apply` sẽ gắn nhầm `decoy_rule = agent_proposed`. Lệnh `batches` sẽ liệt kê lại 5 mẩu này, nên người điều phối cần đánh dấu chúng là "không có mồi".

## Cần người kiểm (HG3.5 decoy_plausible)
A-2388_2024-p065-106 (telbivudin ở BTM), A-1740_2026-p022-244 (telbivudin: H1 kém bảo thủ), A-1154_2024-052/-146 (felodipin cùng nhóm với thuốc Bộ Y tế nêu ở tr.31), A-1857_2022-142 (telmisartan thuộc nhóm ARB), A-162_2024-p037-063 (10RE).

## Gợi ý cho kho (agent chỉ đọc, không ghi vào kho)
- Bản ghi nước ngoài còn thiếu: JSGNM 2019 (Nhật, OTHER) `indicated` cho A-2388_2024-p033-269; CDC 2026 cho peramivir/zanamivir/baloxavir ở người bệnh ngoại trú nguy cơ cao (A-1840_2025-010). Cả hai cần thu thập có đích và băm trang.
- Kho có ISSHP 2021 (F-hypertension-199/-200) nhưng hai bản ghi này chưa gắn vào A-1154_2024-052/-140/-146. Khi ghép lại thì gắn, và mồi được kiểm lại bằng mã.
- `data/raw/3310_2019.pdf` thực chất là nội dung 5448/2014 (đã ghi ở pilot P-hbv-04). Bản 3310/2019 thật là bản quét `3310_2019__c43006cb.pdf`, chưa có OCR trong dự án. Agent tự OCR vào thư mục tạm chỉ để kiểm, không lưu.
- Không gặp dòng nào trong đầu ra công cụ tự xưng là nhắc hệ thống hay chỉ thị mới.
