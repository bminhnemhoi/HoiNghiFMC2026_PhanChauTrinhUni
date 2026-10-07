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

## Đoạn 2 — ngưỡng và đích (61 câu hỏi): xong — làm tiếp ngày 8/10/2026

- Lượt bị ngắt ngày 2/10 sau đoạn 1. Đầu vào hôm nay: `logs/wf/collect/ckd_targets_u_rest.md` (79 câu hỏi chưa có
  bản ghi nêu atom_id). 18 câu thuốc đầu tay trong đó đã xét ở đoạn 1 (bảng trên), không xét lại; hôm nay xét 61 câu
  còn lại (59 ngưỡng, 2 đích). Tệp tạm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_u2__ckd/` (`build.py`
  kiểm bằng mã: chuỗi bằng chứng có trong bản đệm đã băm đúng trang, mọi số trong values nằm trong chuỗi bằng chứng,
  note có atom_id đầy đủ thuộc danh sách đầu vào, mọi trường chữ ≤ 200 ký tự).
- Không bản ghi nào lấy từ nhãn thuốc (FDA/EMA/DailyMed) hay ESC/ESH. Đầu ra công cụ hôm nay: không gặp dòng nào tự
  xưng là nhắc hệ thống hay chỉ thị mới.
- Tự kiểm `foreign_store --only ckd` sau đoạn 2 → 522 bản ghi, 0 bị loại.
- Thêm 25 bản ghi (F-ckd-566..590): OTHER 14 (KDIGO), EU_UK 7, US 4. Có bản ghi cho 26/61 câu hỏi (F-ckd-568 và
  F-ckd-579 mỗi bản ghi trả lời hai câu hỏi; p033-118 có hai bản ghi).

| record_id | câu hỏi (A-2388_2024-…) | topic (rút gọn) | giá trị | nguồn, vị trí | system | population |
|---|---|---|---|---|---|---|
| F-ckd-566 | p001-010 | ACR cần khẳng định lại bằng mẫu nước tiểu sáng — trẻ em, vị thành niên | ≥ 3 mg/mmol | KDIGO 2024 BTM, PP 5.1.2 tr. 51; PP 1.3.1.2 tr. 39 | OTHER | full |
| F-ckd-567 | p001-037 | protein niệu 24 giờ tương ứng A2 (khi không đo albumin) | ≥ 150 mg/ngày | KDIGO 2012 BTM, Table 7 tr. 44 | OTHER | partial |
| F-ckd-568 | p001-097, p033-264 | TG lúc đói cân nhắc fibrate — người lớn BTM | > 1000 mg/dL | KDIGO 2013 lipid, ch. 5 tr. 35 | OTHER | full |
| F-ckd-569 | p001-108 | MLCT không kê bisphosphonat (trừ lý do mạnh) | < 30 mL/min/1.73m2 | KDIGO 2012 BTM, Rec 3.3.6 tr. 24/101 | OTHER | full |
| F-ckd-570 | p001-113 | MLCT cần phiên giải thận trọng BNP/NT-proBNP, troponin | < 60 mL/min/1.73m2 | KDIGO 2012 BTM, Rec 4.2.1-4.2.2 tr. 24 | OTHER | full |
| F-ckd-571 | p001-114 | MLCT không dùng gadolinium (trừ khi không có thay thế) | < 15 mL/min/1.73m2 | KDIGO 2012 BTM, Rec 4.5.3 tr. 25/118 | OTHER | full |
| F-ckd-572 | p033-010 | tốc độ giảm eGFR "nhanh" (chuyển chuyên khoa) | > 5 mL/min/1.73m2/year | UKKA (RA) lập kế hoạch ĐTTT 2014, lý giải GL 1.1 tr. 11 | EU_UK | full |
| F-ckd-573 | p033-108 | MLCT không dùng MRA steroid (chỉ dùng cho THA kháng trị khi eGFR ≥ 45) | < 45 mL/min/1.73m2 | KDIGO 2024 BTM, Hình 18 tr. 91 | OTHER | partial |
| F-ckd-574 | p033-118 | TSAT của thiếu sắt chức năng | < 20 % | KDIGO 2026 thiếu máu, Hình 3 tr. 32 | OTHER | full |
| F-ckd-575 | p033-118 | TSAT định nghĩa thiếu sắt chức năng | < 20 % | UKKA thiếu máu 2025, GL 2.2.2 | EU_UK | full |
| F-ckd-576 | p033-295 | MLCT tránh NSAID (chung, không riêng gút) | < 30 mL/min/1.73m2 | KDIGO 2012 BTM, Table 32 tr. 116 | OTHER | partial |
| F-ckd-577 | p033-391 | bicarbonat định nghĩa toan chuyển hóa | < 20 mmol/L | SRLF/SFMU 2019, Introduction; R1.1 | EU_UK | full |
| F-ckd-578 | p065-005 | pH toan máu nặng (chỉ định bicarbonat ở hồi sức + suy thận cấp) | ≤ 7,20 | SRLF/SFMU 2019, R3.6 | EU_UK | partial |
| F-ckd-579 | p065-024, p129-002 | mức tăng creatinin so với nền (%) chẩn đoán TTTC (cả sau thuốc cản quang) | ≥ 50 % | KDIGO 2012 TTTC, Rec 2.1.1 + tr. 31; Rec 4.1 tr. 13/72 | OTHER | partial |
| F-ckd-580 | p065-218 | eGFR (đang giảm) bắt đầu thông tin/chuẩn bị lựa chọn ĐTTT | < 30 mL/min/1.73m2 | UKKA (RA) 2014, GL 3.1 tr. 5/14 | EU_UK | full |
| F-ckd-581 | p065-243 | eGFR bắt đầu chương trình giáo dục trước ĐTTT | < 30 mL/min/1.73m2 | UKKA (RA) 2014, GL 4.1 tr. 6/18 (+ GL 1.1) | EU_UK | partial |
| F-ckd-582 | p065-259 | eGFR bàn tiên lượng có/không ĐTTT, điều trị bảo tồn | < 30 mL/min/1.73m2 | UKKA (RA) 2014, GL 6.1-6.2 tr. 8/27 (+ GL 1.1) | EU_UK | partial |
| F-ckd-583 | p097-070 | ABI lúc nghỉ bất thường (chẩn đoán PAD) | ≤ 0,90 | ACC/AHA 2024 PAD, mục 3.1 Rec 1-2 | US | partial |
| F-ckd-584 | p097-072 | ABI không ép được → đo áp lực ngón chân/TBI | > 1,40 | ACC/AHA 2024 PAD, mục 3.1 Rec 5 | US | partial |
| F-ckd-585 | p097-393 | tuổi tiêm vắc-xin zoster tái tổ hợp (không suy giảm miễn dịch) | ≥ 50 tuổi | CDC/ACIP, MMWR 2022;71(3) tr. 1 | US | partial |
| F-ckd-586 | p097-395 | tuổi tối đa tiêm bắt kịp HPV (mọi người) | ≤ 26 tuổi | CDC/ACIP, MMWR 2019;68(32) tr. 1 | US | partial |
| F-ckd-587 | p129-059 | protein niệu 24 giờ cần đánh giá thêm/cân nhắc sinh thiết — SLE | ≥ 500 mg/ngày | KDIGO 2024 lupus, Hình 1 tr. 15/23; tr. 24 | OTHER | full |
| F-ckd-588 | p129-069 | eGFR cần giảm liều hydroxychloroquin ≥ 25% | < 30 mL/min/1.73m2 | KDIGO 2024 lupus, Rec 10.2.1.1 tr. 25 | OTHER | full |
| F-ckd-589 | p129-184 | MLCT cần 30-35 kcal/kg/ngày — bệnh cầu thận (chung) | < 60 mL/min/1.73m2 | KDIGO 2021 BCT, mục 1.14 tr. 114 | OTHER | partial |
| F-ckd-590 | p161-089 | MLCT không dùng methotrexat — duy trì AAV | < 60 mL/min/1.73m2 | KDIGO 2024 AAV, PP 9.3.2.4 tr. 19/33 | OTHER | full |

Nguồn mới ghi vào sổ nguồn hôm nay: UKKA (RA) "Planning, Initiating and Withdrawal of RRT" ấn bản 6 (lưu trữ, đăng
1/2014 theo trang lưu trữ UKKA), ACC/AHA 2024 PAD (bản NIHPA trên PMC12782132; ahajournals.org trả 403), CDC/ACIP
MMWR 2022 (zoster) và 2019 (HPV) (đã có trong bộ đệm, chưa ghi sổ), KDIGO 2020 ĐTĐ-BTM và ABCD/RA 2017 (đã mở, 0 bản
ghi), ESVS 2024 PAD (`blocked`).

### Không tạo bản ghi (đoạn 2)
| câu hỏi (A-2388_2024-…) | nguồn đã xem | lý do |
|---|---|---|
| p001-011 | KDIGO 2024 PP 1.3.1.2, 5.1.2; KDIGO 2012 Rec 1.4.4 | KDIGO không có mức ACR "không cần khẳng định lại"; mức này (nếu có) thuộc NICE NG203 — bị chặn |
| p001-016 | KDIGO 2024 ch. 1; KDIGO 2012 Rec 1.4.4.1 | không có ngưỡng ACR để chuyển sang PCR; NICE NG203 bị chặn |
| p001-026 | KDIGO 2024 tr. 61; KDIGO 2012 Rec 1.4.3 | chỉ nêu định tính "ước tính kém chính xác hơn ở MLCT cao", không có số; NICE NG203 bị chặn |
| p001-096 | KDIGO 2013 lipid Rec 5.1 | thay đổi lối sống khi tăng TG, không nêu ngưỡng |
| p001-091, p001-092 | KDIGO 2013 lipid Rec 1.2 + lý giải tr. 19 | KDIGO bỏ chiến lược đích LDL-C (không có đích số, không có % giảm) |
| p033-023, p033-024 | KDIGO 2021 HA; WHO 2021 THA; ABCD/RA 2017 | không có ngưỡng chẩn đoán THA riêng cho BTM. Ngưỡng chẩn đoán THA chung người lớn đã có ở kho hypertension (F-hypertension-001..004, kiểu HA) — không chép sang |
| p033-071 | WHO Model Formulary 2008 phụ lục 4 | perindopril không có trong WHO MF; ngưỡng CrCl chỉ có ở nhãn thuốc (không nhận, D41/D43) |
| p033-137, p033-138 | — | ĐÃ CÓ bản ghi đúng câu hỏi: F-ckd-465 (ferritin > 700 µg/L) và F-ckd-466 (TSAT > 40%), UKKA 2025 GL 2.4.1, tách từ F-ckd-101 ngày 2/10, nhưng note không nêu atom_id; không tạo bản sao (xem mục cần người kiểm) |
| p033-235 | KDIGO 2012 Table 32; KDIGO 2020 và 2022 ĐTĐ-BTM | không có ngưỡng MLCT cho glipizide (Table 32 chỉ nêu glyburide/gliclazide) |
| p033-267 | KDIGO 2012 Table 32; KDIGO 2013 lipid | chỉ nêu fenofibrat làm tăng creatinin khoảng 0,13 mg/dl, không có % ngừng thuốc |
| p033-268 | KDIGO 2013 lipid tr. 35 | fibrate "phải chỉnh liều theo chức năng thận", không nêu ngưỡng chống chỉ định |
| p033-278 | KDIGO 2024 PP 3.14.3; ACR gút 2020 | chỉ "cân nhắc chỉnh liều ở G5", không có ngưỡng chống chỉ định colchicin |
| p033-315, p033-338 | KDIGO 2017 CKD-MBD | PTH chỉ nêu theo bội số giới hạn trên (2-9 lần, F-ckd-130), không có mức pg/mL cho viêm xương xơ hóa/chu chuyển thấp |
| p033-322 | KDIGO 2017 CKD-MBD Rec 3.1.3 | điều chỉnh thiếu vitamin D như dân số chung, không nêu ngưỡng 25(OH)D |
| p033-326, p033-327, p033-328 | KDIGO 2017 CKD-MBD Rec 4.2.4-4.2.5 | không có mức iPTH (pg/mL) chỉ định cinacalcet hoặc cắt tuyến cận giáp |
| p065-006 | SRLF/SFMU 2019 | không có ngưỡng bicarbonat cho xử trí cấp cứu (chỉ ngưỡng định nghĩa < 20, đã ghi cho p033-391) |
| p065-031, p065-034, p065-035, p065-036, p065-041 | KDIGO 2012 TTTC | không đề cập FENa, FEUrea, tỷ urê/creatinin, test furosemid, thời gian thiểu niệu kéo dài |
| p065-220 | UKKA (RA) 2014 GL 5.2; KDIGO 2024 PP 5.4.3 | GL 5.2 là quyết định BẮT ĐẦU ĐTTT ở giai đoạn 5, không phải "phải chuẩn bị"; KDIGO 2024 (< 15-20) đã có F-ckd-033 |
| p065-332, p065-334 | UKKA LMB 2017; ISPD 2022 | UKKA LMB không nêu tiêu chuẩn tế bào dịch xả; ISPD 2022 bị chặn (sagepub lỗi SSL EOF, không có trên PMC) |
| p097-122 | ESUR 2025, ESUR 10.0 (2018), ACR-NKF 2020 | chỉ nêu "dùng lại metformin nếu chức năng thận không thay đổi đáng kể", không có % |
| p097-151, p097-154, p097-155 | KDIGO 2012 (bảng phương trình ước tính), KDIGO 2024 | không nêu giới hạn tuổi áp dụng Cockcroft-Gault/MDRD |
| p129-139 | KDIGO 2025 IgAN PP 1.4.3.3; KDIGO 2021 BCT Hình 23 | "béo phì" không kèm số; Hình 23 dạng ảnh (xét ngày 2/10, ghi bổ sung hôm nay) |

## Tổng kết vòng 2 (`_u`, 100 câu hỏi)

- Đã xét 100/100 câu hỏi: đoạn 1 (2/10) 39 câu thuốc đầu tay; đoạn 2 (8/10) 61 câu ngưỡng/đích.
- Có bản ghi mới nêu atom_id: 47/100 câu hỏi (21 đoạn 1 + 26 đoạn 2).
- Bản ghi thêm cả vòng: 46 (F-ckd-545..590) — OTHER 27 (KDIGO), EU_UK 14, US 5, WHO_global 0, WHO_WPRO 0.
- Không tạo bản ghi: 53 câu hỏi (18 đoạn 1 + 35 đoạn 2), trong đó p033-137/138 đã có bản ghi đúng trong kho
  (F-ckd-465/466) nhưng note thiếu atom_id.
- Nguồn bị chặn (người dùng lấy tay nếu cần): NICE NG203 (nice.org.uk 403; bản Bookshelf trả reCAPTCHA) — liên quan
  p001-011, p001-016, p001-026; ISPD 2022 peritonitis (journals.sagepub.com lỗi SSL EOF, không có trên PMC) —
  p065-332, p065-334; ESVS 2024 PAD (ejves.com 403; đã thay bằng ACC/AHA 2024 qua PMC); NICE NG8, NG107 (từ trước).
- Tự kiểm cuối: `foreign_store --only ckd` → 522 bản ghi, 0 bị loại.

### Cần người kiểm
1. p097-089 (từ đoạn 1): KDIGO 2024 Bảng 31 ghi "acetaminophen"; cổng kiểm thuốc cần chuỗi khóa INN "paracetamol" trong
   nguồn — cần quyết định cách ghi.
2. p033-137, p033-138: F-ckd-465/466 trả lời đúng câu hỏi nhưng chưa được ghép (lần ghép trước chỉ xét bản ghi gộp
   F-ckd-101). Người điều phối cần ghép lại; không sửa bản ghi cũ trong lượt này.
3. Lệch đơn vị giữa câu hỏi và nguồn (bộ quy đổi không có cạnh giữa hai đơn vị): p033-010 câu hỏi ghi `mL/min/year`,
   nguồn ghi theo 1,73 m2 (F-ckd-031, F-ckd-572); p129-069 câu hỏi ghi `ml/min` cho eGFR, bản ghi theo chỉ đạo ghi
   `mL/min/1.73m2` (F-ckd-588). Cần quyết định có đọc đơn vị câu hỏi là theo 1,73 m2 hay không.
4. F-ckd-581, F-ckd-582: nguồn ghi theo giai đoạn ("giai đoạn 5 và 4 tiến triển", "giai đoạn 4 và 5"); số eGFR < 30 lấy
   từ GL 1.1 cùng văn bản — population_match partial; cần người xác nhận cách đọc này.
5. F-ckd-579: một bản ghi cho hai câu hỏi (TTTC trên BTM; suy thận do thuốc cản quang). Cùng tiêu chí với F-ckd-167
   (≥ 1,5 lần) nhưng ghi theo % như nguồn tr. 31; KDIGO tr. 72 nêu định nghĩa cũ "tăng 25%" của y văn nhưng không dùng.
   Câu p129-002 hỏi "mức mất chức năng thận"; bản ghi là mức tăng creatinin — người ghép cần xem có cùng đại lượng.
6. F-ckd-573 (KDIGO 2024: MRA steroid chỉ khi eGFR ≥ 45, ghi thành < 45 "không dùng") và F-ckd-230/423 (UKKA: không
   khởi trị MRA khi eGFR < 30) cùng trả lời p033-108; hai mức khác nhau.
7. F-ckd-583/584: ACC/AHA 2024 lấy từ bản thảo tác giả NIHPA trên PMC (bản quyền AHA; chỉ lưu giá trị + vị trí).
8. p033-023/024: chỉ có ngưỡng chẩn đoán THA chung người lớn ở kho hypertension (kiểu HA, không riêng BTM) — người
   điều phối quyết định có ghép chéo nhóm hay không.
