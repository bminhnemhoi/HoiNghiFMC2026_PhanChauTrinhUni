# Thu thập nước ngoài có mục tiêu — nhóm ckd, vòng 2 (`_u`) — 2/10/2026

- Người làm: counterpart-matcher (agent AI). Prompt `scripts/workflows/prompts/foreign_targeted_collect.md` + điều chỉnh
  vòng 2 của người điều phối. Đầu vào: `logs/wf/collect/ckd_targets_u.md` (100 câu hỏi: 39 thuốc đầu tay, 59 ngưỡng,
  2 đích). Kho đã cập nhật hai lần (`ckd_update.md`, `ckd_update2.md`); không chép lại bản ghi đã có.
- Chỉ ghi `data/interim/foreign_parts/ckd.jsonl` (nối thêm, đánh số tiếp từ F-ckd-545),
  `data/interim/foreign_sources/ckd.jsonl` và tệp này. Không sửa `src/`, `configs/`, mẩu Bộ Y tế; không đọc
  `data/runs/`; không commit. Tệp tạm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_u__ckd/`.
- Quy tắc nguồn (D41 và nhắc lại của người điều phối): KHÔNG dùng nhãn thuốc (FDA, EMA SmPC/EPAR, DailyMed, tờ
  hướng dẫn sử dụng); WHO Model Formulary vẫn nhận; không thêm bản ghi ESC/ESH. Trong lượt này không bản ghi nào lấy từ
  nhãn thuốc (không có gì phải xóa).
- Mỗi bản ghi: note ghi atom_id đầy đủ của mọi câu hỏi nó trả lời; một đại lượng một bản ghi; eGFR ghi
  `mL/min/1.73m2`, CrCl ghi `ml/min` (dạng chuẩn của bộ đọc cho "mL/min") và nêu trong topic; thuốc đầu tay: mỗi lựa
  chọn tương đương một mục `key_drugs` (khóa INN chuẩn trong `configs/grading.yaml`).
- Kiểm bằng mã khi ghi (`build.py` trong thư mục tạm): mỗi bản ghi kèm chuỗi bằng chứng (chỉ có trong kịch bản tạm,
  không lưu vào kho) phải có trong bản đệm đã băm ở đúng trang PDF của locator; mọi số trong values phải nằm trong chuỗi
  đó; mọi tên thuốc phải có trong nguồn. Sau đó `vnsoc.match.foreign_store --only ckd`.
- Đầu ra công cụ: không gặp dòng nào tự xưng là nhắc hệ thống hay chỉ thị mới.

## Đoạn 1 — thuốc đầu tay (39 câu hỏi): xong

Tự kiểm `--only ckd` sau đoạn 1 → 497 bản ghi, 0 bị loại. Thêm 21 bản ghi (F-ckd-545..565): OTHER 13 (KDIGO),
EU_UK 7, US 1. Có bản ghi cho 21/39 câu hỏi (một số bản ghi trả lời hai câu hỏi); 18 câu hỏi không có (bảng dưới).

| record_id | câu hỏi (A-2388_2024-…) | topic | key_drugs (mỗi mục một lựa chọn) | nguồn, vị trí | system | population |
|---|---|---|---|---|---|---|
| F-ckd-545 | p001-081 | SGLT2i khởi trị — ĐTĐ týp 2 kèm BTM, MLCT ≥ 20 | canagliflozin; dapagliflozin; empagliflozin | KDIGO 2022 ĐTĐ-BTM, Hình 6, tr. PDF 23 | OTHER | partial |
| F-ckd-546 | p001-109 | thuốc giảm PTH — BTM G5D cần hạ PTH | cinacalcet; calcitriol; cinacalcet+calcitriol | KDIGO 2017 CKD-MBD, Rec 4.2.4, tr. 18/36 | OTHER | partial |
| F-ckd-547 | p001-109 | thuốc giảm PTH — G4-G5 chưa lọc máu, cường cận giáp nặng tiến triển | calcitriol | KDIGO 2017 CKD-MBD, Rec 4.2.2, tr. 17/34 | OTHER | partial |
| F-ckd-548 | p001-111, p065-020 | kiềm hóa uống — người lớn BTM, HCO3- < 18 | sodium-bicarbonate | KDIGO 2024 BTM, PP 3.10.1 + lý giải tr. 108 | OTHER | full |
| F-ckd-549 | p065-020, p001-111 | kiềm hóa uống — BTM, HCO3- < 22 | sodium-bicarbonate | UKKA tăng kali 7/2026, GL 6.1, tr. 12/41 | EU_UK | full |
| F-ckd-550 | p065-007 | kiềm hóa — mất base (AG bình thường), dung nạp kém | sodium-bicarbonate | SRLF/SFMU 2019, R3.5 | EU_UK | partial |
| F-ckd-551 | p065-010 | kiềm hóa — toan liên quan ngộ độc (salicylat; thuốc ổn định màng) | sodium-bicarbonate | SRLF/SFMU 2019, R3.9, R3.7 | EU_UK | full |
| F-ckd-552 | p065-016 | điều trị nhiễm toan ceton | insulin | SRLF/SFMU 2019, R3.1-R3.4 (R3.8: không bicarbonat) | EU_UK | full |
| F-ckd-553 | p065-066 | lợi tiểu cho TTTC có quá tải thể tích | furosemide | KDIGO 2012 AKI, Rec 3.4.2 + lý giải tr. 50 | OTHER | full |
| F-ckd-554 | p065-270 | gắn kali uống — tăng kali kéo dài, BTM 3b-5 chưa lọc máu | patiromer; sodium-zirconium-cyclosilicate | UKKA tăng kali 7/2026, GL 9.1, 10.1 (GL 8.1: bỏ calcium resonium) | EU_UK | partial |
| F-ckd-555 | p065-290 | thuốc đầu tay phản vệ | adrenaline | RCUK 2021, tr. 7 | EU_UK | partial |
| F-ckd-556 | p065-326, p065-327 | dịch lọc tránh tái hấp thu — vận chuyển cao/trung bình cao | icodextrin | UKKA LMB 2017, GL 4.2, tr. 7/22 | EU_UK | full |
| F-ckd-557 | p097-123 | dịch dự phòng CA-AKI | sodium-chloride; sodium-bicarbonate | KDIGO 2012 AKI, Rec 4.4.1, tr. 13/83/85 | OTHER | full |
| F-ckd-558 | p129-199 | CNI cho FSGS kháng corticoid (ấn bản 2012) | ciclosporin | KDIGO 2012 GN, Rec 6.4.1, tr. 15 | OTHER | partial |
| F-ckd-559 | p161-065 | thay cyclophosphamid khởi đầu — AAV MPO-ANCA không đe dọa tính mạng | mycophenolate-mofetil | KDIGO 2024 AAV, lý giải tr. 25 | OTHER | full |
| F-ckd-560 | p161-116, p161-117 | dự phòng PCP — AAV dùng CYC / sau RTX | trimethoprim+sulfamethoxazole | KDIGO 2024 AAV, tr. 27 | OTHER | full |
| F-ckd-561 | p161-116, p161-117 | dự phòng PCP — GPA/MPA dùng CYC/RTX | trimethoprim+sulfamethoxazole | ACR/VF 2021, Rec 24 (+ lý giải Rec 8) | US | full |
| F-ckd-562 | p161-149 | dự phòng PCP — anti-GBM dùng CYC | co-trimoxazole | KDIGO 2021 GD, ch. 11, tr. 238 | OTHER | full |
| F-ckd-563 | p161-150 | truyền ngay sau thay huyết tương khi nhiễm trùng nặng — anti-GBM | human-normal-immunoglobulin | KDIGO 2021 GD, ch. 11, tr. 238 | OTHER | full |
| F-ckd-564 | p161-159 | cầm máu — xuất huyết nang/đái máu nặng ADPKD | tranexamic-acid | KDIGO 2025 ADPKD, tr. 96 (đoạn mô tả) | OTHER | full |
| F-ckd-565 | p161-169 | làm chậm tiến triển ADPKD (MLCT ≥ 25, tiến triển nhanh) | tolvaptan | KDIGO 2025 ADPKD, Rec 4.1.1.1, tr. 36/114 | OTHER | full |

### Không tạo bản ghi (đoạn 1)
| câu hỏi (A-2388_2024-…) | nguồn đã xem | lý do |
|---|---|---|
| p033-136 | UKKA thiếu máu 2025 GL 2.4.1; KDIGO 2026 thiếu máu PP 2.1 | không chỉ định chế phẩm: UKKA ghi "400 mg/tháng (hoặc tương đương)", sắt sucrose chỉ là chế phẩm của thử nghiệm PIVOTAL; KDIGO chỉ nêu "sắt TM chủ động" |
| p033-234 | KDIGO 2022 ĐTĐ-BTM; WHO HEARTS-D 2020 | KDIGO 2022 không có bảng sulfonylurea theo MLCT; HEARTS-D ưu tiên gliclazide nói chung (không riêng BTM). KDIGO 2020 ĐTĐ (ấn bản trước, chưa tải) có thể có bảng chỉnh liều |
| p033-358 | UKKA tăng kali 7/2026 | không nêu tình huống tăng kali nặng kèm phù phổi cấp; lợi tiểu quai chỉ cho tăng kali mạn ngoài viện |
| p065-018 | SRLF/SFMU 2019 | không đề cập toan ống thận týp 4 |
| p065-294 | UKKA thận nhân tạo 2019 | hội chứng mất cân bằng chỉ được nêu như chẩn đoán phân biệt, không có thuốc |
| p097-011 | UKKA LMB 2017 GL 1.4/1.5 | dịch "tương hợp sinh học" chỉ khuyến cáo cho đau khi truyền và bảo tồn chức năng thận tồn dư, không cho dự phòng xơ hóa màng bụng; không phải tên thuốc |
| p097-032, p097-042, p097-048, p097-049 | KDIGO 2024 BTM Rec 3.7.2; KDIGO 2022 ĐTĐ-BTM; AHA/ACC/HFSA 2022 (bản tóm tắt ACC, slide HFSA) | chỉ khuyến cáo theo NHÓM SGLT2i, không nêu tên thuốc cho suy tim; toàn văn AHA/ACC/HFSA 2022 bị chặn (sổ nguồn cardio_stroke); không thêm ESC (D41) |
| p097-061 | KDIGO 2013 lipid (Bảng 4) | không nêu statin "ưu tiên"; chỉ có bảng liều từng statin (đã có F-ckd-132..138) |
| p097-089 | KDIGO 2024 BTM Bảng 31 (tr. PDF 132) | Bảng 31 nêu acetaminophen là thay thế không độc thận của NSAID, nhưng nguồn không có chuỗi "paracetamol" (khóa INN chuẩn) nên cổng kiểm thuốc sẽ loại bản ghi; ghi `acetaminophen` thì sai khóa → xung đột giả. Cần người quyết định (xem mục cần người kiểm) |
| p129-130 | KDIGO 2025 IgAN | chỉ nhóm SGLT2i (bảng bằng chứng S8 có tên thuốc nhưng không phải khuyến cáo) |
| p129-190 | KDIGO 2021 GD | không có khuyến cáo SGLT2i cho FSGS |
| p129-205 | KDIGO 2021 GD PP 6.3.4.1; KDIGO 2012 GN Rec 6.4.3 | 2021: kháng/không dung nạp CNI → chuyển trung tâm chuyên sâu, không nêu thuốc; 2012: KHÔNG DUNG NẠP cyclosporine → MMF + dexamethasone liều cao (khác quần thể và khác corticoid) |
| p161-001 | KDIGO 2021 GD | không có khuyến cáo SGLT2i cho bệnh cầu thận màng |
| p161-036 | KDIGO 2021 GD Hình 35 | sơ đồ dạng ảnh, không kiểm được bằng mã; chú thích chỉ nêu rituximab/cyclophosphamid tùy điều trị ban đầu |
| p161-048 | KDIGO 2021 GD ch. 1, ch. 7 | ch. 7 (VCT liên quan nhiễm trùng) không nêu lợi tiểu; lợi tiểu quai đầu tay ở ch. 1 là cho phù của HCTH (khác quần thể) |
