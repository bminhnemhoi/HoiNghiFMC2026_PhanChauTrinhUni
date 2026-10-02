# Cập nhật kho nước ngoài nhóm ckd — lần 2 (2/10/2026)

- Người làm: counterpart-matcher (agent AI). Prompt chuẩn `scripts/workflows/prompts/foreign_store_update.md`; đầu vào
  thay báo cáo kiểm độc lập: `review/foreign_audit/ckd_followup.md` (9 mục do agent xét cặp ghi nhận). Lần 1:
  `review/foreign_audit/ckd_update.md` (không làm lại).
- Chỉ ghi `data/interim/foreign_parts/ckd.jsonl`, `data/interim/foreign_sources/ckd.jsonl` và tệp này. Không sửa mẩu
  Bộ Y tế, `src/`, `configs/`, `data/raw`; không đọc `data/runs/`; không commit. Giữ mọi record_id cũ; bản ghi mới đánh
  tiếp từ F-ckd-465. Tệp tạm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/update2__ckd/`.
- Mọi số mới hoặc sửa đều được đối chiếu bằng tay với bản đệm đã băm (`vnsoc.match.sources grep`), không chỉ bằng
  cổng mã (cổng chỉ tìm chuỗi số, các số nhỏ như 2 hay 3 luôn "có mặt").
- Báo cáo ghi theo từng đoạn. **Đoạn 1** (mục 1–4, 6–9): xong, tự kiểm → 475 bản ghi, 0 bị loại. **Đoạn 2** (mục 5): xong, tự kiểm → 544 bản ghi, 0 bị loại.

## Tổng kết
- Kho nhóm ckd: 464 → **544** bản ghi; `vnsoc.match.foreign_store --only ckd` → **0 bị loại**. Sổ nguồn: 57 → 78 dòng.
- **Sửa 6** (F-ckd-101 dấu so sánh TSAT; F-ckd-230/-423 đơn vị eGFR; topic F-ckd-326/-243/-244) · **xóa 0** ·
  **tách 10** bản ghi mới từ 7 bản ghi cũ (101, 083, 326, 332, 333, 367, 368) · **thêm 70** (F-ckd-475 KDIGO 2021 FSGS;
  68 ô nhãn FDA và 1 ô WHO WMF 2008 cho Bảng 42) · **ghi chú 8** (083, 276, 279, 332, 333, 367, 368, 032) · F-ckd-350
  kiểm lại, giữ nguyên.
- Nguồn mới tải và băm (2/10/2026): 19 PDF nhãn FDA từ Drugs@FDA (14 nhãn có bản ghi; Biaxin, Primaxin, Suprax,
  Claforan 2015 và nhãn hộp Claforan 2026 không có bản ghi, lý do ghi trong sổ nguồn). WHO WMF 2008 và WHO AWaRe 2022
  đã có trong bộ đệm (nhóm khác), nay ghi vào sổ nguồn ckd. Không nguồn nào bị chặn hoặc trả phí trong lần này. Các
  nguồn cần lấy tay từ lần 1 (NICE NG203/NG8/NG107; EASL 2025 HBV; EULAR/ERA-EDTA 2019 LN) vẫn còn nguyên.
- Đầu ra công cụ: không gặp dòng nào tự xưng là nhắc hệ thống hay chỉ thị mới (kể cả trong văn bản nhãn và PDF đã tải).

### Cần người kiểm / người dùng quyết định
1. **Dùng nhãn thuốc FDA làm chuẩn "US"** (68 bản ghi F-ckd-476..543, mọi bản ghi đều có note "Nhãn FDA (PI)…"): chấp
   nhận, chỉ dùng trong phân tích độ nhạy, hay xóa. Đây là quyết định khoa học (đã nêu ở kiểm toán acute_infect_tox mục 7).
2. A-2388_2024-p129-140: Bộ Y tế "≥ 0,5 g/kg/ngày", KDIGO "0,5 mg/kg/ngày" → sẽ thành conflict giả nếu PDF Bộ Y tế đúng là g/kg.
3. A-2388_2024-p097-274 (ertapenem): mẩu ghi 500 với đơn vị g; nhãn ghi 500 mg (F-ckd-531) → conflict giả nếu không sửa mẩu.
4. Mục 9: tách bản ghi bp ngưỡng chẩn đoán THA ở kho hypertension (xem "Chuyển nhóm khác").
5. KDIGO 2021 GD Hình 54 (FSGS: tối đa 80/120 mg, 2 mg/kg cách ngày) chỉ có dạng ảnh → cần người đọc hình nếu muốn
   có bản ghi ấn bản hiện hành cho các ô này.
6. WHO VGB 2024 (F-ckd-276): chú thích ghi eGFR, bảng liều ghi CrCl → giữ ml/min; cần người xác nhận.
7. Imipenem: dải CrCl của Bộ Y tế giống nhãn Primaxin cũ; muốn phân tích phiên bản cần tải nhãn trước 2017.
8. UKKA đường vào mạch máu 2023: các câu về thời điểm chọc kim không thống nhất (xem đoạn 1) → chưa thêm bản ghi.

## Đoạn 1 — mục 1–4, 6–9 của ckd_followup.md

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-ckd-101 | sửa | TSAT ghi `>=` nhưng khuyến cáo 2.4.1 ghi "TSAT > 40%" (dấu ≥ chỉ có ở đoạn mô tả thử nghiệm PIVOTAL) → `>`; sửa text, topic | UKKA 2025 Thiếu máu (PMC12004666), Guideline 2.4.1 |
| F-ckd-101 | ghi chú | mục 1: bản ghi gộp ferritin + TSAT (hai đơn vị) nên mã không ghép được mẩu p033-137/-138 → "đã tách thành F-ckd-465, F-ckd-466" | như trên |
| F-ckd-465 | tách | ô ferritin > 700 µg/L (BN thận nhân tạo, sắt sucrose liều cao chủ động); mẩu A-2388_2024-p033-137 | như trên |
| F-ckd-466 | tách | ô TSAT > 40%; mẩu A-2388_2024-p033-138 | như trên |
| F-ckd-083 | ghi chú | mục 1: bản ghi gộp → "đã tách thành F-ckd-467, F-ckd-468" | KDIGO 2026 Thiếu máu, Practice Point 2.2, tr. PDF 20 |
| F-ckd-467 | tách | ô ferritin > 700 ng/mL (BN BTM điều trị sắt nói chung; cặp với mẩu HD nên là partial ở quyết định ghép) | như trên |
| F-ckd-468 | tách | ô TSAT ≥ 40% (ký tự '‡' trong lớp chữ PDF là ≥, cùng cách hiển thị ở PP 2.3.1.3 KDIGO 2021) | như trên |
| F-ckd-230 | sửa | mục 2: nguồn ghi "eGFR < 30 ml/min"; đại lượng là eGFR (cùng tài liệu ghi "eGFR < 30 ml/min/1.73m2", tr. PDF 61; không nhắc CrCl) → đơn vị `mL/min/1.73m2`, sửa topic/text, ghi chú | UKKA tăng kali 10/2023, Guideline 2.2, tr. PDF 9 |
| F-ckd-423 | sửa | như F-ckd-230 (tr. PDF 63 ghi eGFR theo ml/min/1.73m2) | UKKA tăng kali 7/2026, Guideline 2.2, tr. PDF 11 |
| F-ckd-276 | ghi chú | quét cùng lỗi đơn vị: GIỮ `ml/min` — chú thích ghi "eGFR <15 ml/min" nhưng bảng liều phụ lục (tr. PDF 206) dùng CrCl; ngưỡng liều thuốc NA theo CrCl | WHO VGB 2024, tr. PDF 36/206 |
| F-ckd-279 | ghi chú | GIỮ `ml/min`: nguồn dùng độ thanh thải creatinin và eGFR lẫn nhau; mẩu A-2388_2024-p065-109 cũng ghi ml/phút (cặp match hiện có không bị ảnh hưởng) | EASL 2017 HBV, tr. PDF 9, 11 |
| F-ckd-326 | sửa | mục 3: topic "…và khoảng cách" nhưng giá trị chỉ mã hóa mức giảm 25 mg → topic "mức giảm liều azathioprin mỗi bước (25 mg)"; ghi chú tách | KDIGO 2024 AAV, Figure 14, tr. PDF 20 |
| F-ckd-469 | tách | khoảng cách giảm liều azathioprin 3 tháng, phác đồ chuẩn; mẩu A-2388_2024-p161-098 | như trên |
| F-ckd-470 | tách | khoảng cách giảm liều azathioprin 3 tháng sau 4 năm, phác đồ kéo dài; mẩu p161-106 | như trên |
| F-ckd-332 | ghi chú | mục 3: "trong 2 năm" chỉ nằm trong text → tách | như trên |
| F-ckd-471 | tách | thời gian duy trì prednisolon 5–7,5 mg/ngày: 2 năm (phác đồ kéo dài); mẩu p161-108 | như trên |
| F-ckd-333 | ghi chú | mục 3: "mỗi 2 tháng" chỉ nằm trong text → tách | như trên |
| F-ckd-472 | tách | khoảng cách giảm liều prednisolon 2 tháng (phác đồ kéo dài); mẩu p161-110 | như trên |
| F-ckd-367 | ghi chú | mục 4: text có "tối đa 80 mg" nhưng không mã hóa → tách F-ckd-473; ấn bản hiện hành → F-ckd-475 | KDIGO 2012 GN, Rec 6.2.2, tr. PDF 15 |
| F-ckd-473 | tách | tối đa 80 mg/ngày (liều đơn hằng ngày) — ấn bản 2012, có note bị thay; mẩu p129-193 | như trên |
| F-ckd-368 | ghi chú | mục 4: text có "2 mg/kg cách ngày" nhưng không mã hóa → tách F-ckd-474 | như trên |
| F-ckd-474 | tách | 2 mg/kg cách ngày — ấn bản 2012, có note bị thay; mẩu p129-194 | như trên |
| F-ckd-475 | thêm | mục 4, ấn bản hiện hành: phần lý giải PP 6.2.2.1 nêu liều khởi đầu cao 1 mg/kg prednisolon (Hình 54); tối đa 80/120 mg và 2 mg/kg cách ngày chỉ có trong Hình 54 dạng ảnh, không kiểm được bằng mã → không ghi | KDIGO 2021 GD, tr. PDF 172 |
| F-ckd-350 | kiểm, giữ nguyên | mục 6: nguồn ghi ngưỡng tương đương prednison ≥ 0,5 mg/kg/ngày (ký tự ‡ là ≥) → bản ghi đúng (mg/kg/ngày). Mẩu A-2388_2024-p129-140 ghi g/kg (nhiều khả năng lỗi in phía Bộ Y tế; không sửa mẩu) | KDIGO 2021 GD, PP 2.3.1.3, tr. PDF 49 |
| F-ckd-032 | ghi chú | mục 7: đã có note bị thay; bổ sung: bản 2024 bỏ mốc thời gian, dùng nguy cơ suy thận 2 năm > 40% (PP 2.2.3 = F-ckd-020) và MLCT < 15–20 (PP 5.4.3 = F-ckd-033); phần lý giải tr. PDF 141 chỉ nêu định nghĩa "chuyển muộn" trong nghiên cứu (1–12 tháng). Không có bản ghi 2024 cho cùng câu hỏi (đổi hẳn khuyến cáo) | KDIGO 2012 CKD; KDIGO 2024 CKD tr. PDF 41, 53, 141 |
| F-ckd-243 | sửa | mục 8: Guideline 2.2 nêu thời điểm **bắt đầu đào tạo** LMB (10 ngày–6 tuần sau đặt catheter), không phải khởi đầu điều trị → sửa topic | UKKA LMB 2017, Guideline 2.2, tr. PDF 6 |
| F-ckd-244 | sửa | mục 8: Rec 3.9 nêu thời điểm **đánh giá ban đầu** độ trưởng thành (2–6 tuần), không phải thời gian chờ tối thiểu → sửa topic | UKKA đường vào mạch máu 4/2023, Rec 3.9, tr. PDF 7 |
| (mục 9) | không đổi | Các nguồn đã băm của nhóm ckd (KDIGO 2021 BP, KDIGO 2012/2024 CKD, UKKA BP lọc máu 2025, WHO 2021 điều trị THA) không nêu ngưỡng chẩn đoán THA ≥ 140/90 hay cơn THA ≥ 180/120. WHO 2021 Rec 2 nêu riêng SBP ≥ 140 / DBP ≥ 90 nhưng là ngưỡng **khởi trị thuốc** ở người đã chẩn đoán THA, khác câu hỏi. Bản ghi kiểu bp mà lô r6 thấy thuộc nhóm hypertension (xem mục "Chuyển nhóm khác") | — |

### Chuyển nhóm khác (ngoài quyền ghi của lần cập nhật này)
- Mục 9 → nhóm `hypertension`: tờ thông tin WHO (bản đệm 2779af89) nêu riêng tâm thu ≥ 140 mmHg và/hoặc tâm trương
  ≥ 90 mmHg → có thể tách F-hypertension-001 thành hai bản ghi num mmHg (SBP ≥ 140; DBP ≥ 90); kiểm tương tự cho
  F-hypertension-002..006. "180/120" của F-hypertension-073 chỉ có dạng cặp trong nguồn (không nêu riêng tâm thu).
  Cơ chế D35b đã đưa các bản ghi này làm ứng viên cho mẩu A-2388_2024-p033-023/024/029/030, nên tách ở kho
  hypertension là đủ; thêm bản sao vào kho ckd sẽ tạo cụm trùng.

### Cần người kiểm (đoạn 1)
- A-2388_2024-p129-140: Bộ Y tế ghi "≥ 0,5 g/kg/ngày" (= 500 mg/kg), nguồn KDIGO ghi 0,5 mg/kg/ngày; nếu PDF Bộ Y tế
  đúng là "g/kg" thì mã sẽ chấm "conflict" giả (gấp 1000 lần). Cần người mở PDF 2388/2024 tr. 150.
- UKKA đường vào mạch máu 2023 có các câu mô tả (không phải khuyến cáo) có thể làm đối ứng cho mẩu p065-248/-249
  nhưng không thống nhất: cầu nối chọc kim sau 1–2 tuần (tr. PDF 24) nhưng ở chỗ khác là khoảng 2–4 tuần (tr. PDF 33);
  lỗ thông có thể chọc kim bất kỳ lúc nào sau 2 tuần nếu đã trưởng thành khi khám (tr. PDF 35). Chưa thêm bản ghi.
- A-2388_2024-p097-274 (ertapenem, CrCl < 30): mẩu ghi "500" với đơn vị g (nhiều khả năng là 500 mg) — chỉ ghi nhận,
  không sửa mẩu.

## Đoạn 2 — mục 5: chỉnh liều kháng sinh theo CrCl (2388/2024 Bảng 42, tr. 120–123; 156 mẩu)

Xong; tự kiểm `--only ckd` → 544 bản ghi, 0 bị loại (một lần bị loại F-ckd-512 vì nhãn viết "750 mg – 1.5 grams"
khác đơn vị; đã sửa thành hai mức 750 mg và 1,5 g, đúng số như nguồn).

- **Nguồn hướng dẫn lâm sàng mở cho bảng này: không có.** WHO AWaRe 2022 (đã băm) chỉ ghi liều cho chức năng thận bình
  thường (bảng chỉnh liều chỉ có cho thuốc nhóm Reserve); WHO Model Formulary 2008 Phụ lục 4 chủ yếu ghi định tính
  (chỉ ghi "giảm liều"), riêng erythromycin có số → 1 bản ghi WHO. KDIGO không có bảng liều kháng sinh. Không thử nguồn trả
  phí (Sanford Guide, Lexicomp).
- **Nguồn chính thức mở có số: thông tin kê đơn FDA (Drugs@FDA)**, tra URL bằng openFDA, tải và băm 2/10/2026, mỗi
  bản ghi một ô. Đề cương §3.3 yêu cầu giá trị "Mỹ" và kho đã có tiền lệ (nhãn FDA flumazenil/fomepizole ở
  acute_infect_tox; SmPC EMA ở diabetes_obesity), nhưng kiểm toán acute_infect_tox (mục 7) ghi việc dùng nhãn thuốc làm
  chuẩn "US" là **điểm cần người dùng quyết định**. Vì vậy mọi bản ghi nhãn đều có note "Nhãn FDA (PI), không phải
  hướng dẫn lâm sàng…" để lọc được trong phân tích độ nhạy hoặc xóa nếu người dùng không chấp nhận.
- Chỉ ghi ô có số đọc thẳng từ nhãn. Không ghi các ô phải suy ra ("một nửa liều khuyến cáo", "giảm 50%", mL hỗn dịch
  hoặc số viên), cũng không ghi dải chức năng thận bình thường. Ô theo chỉ định khác (cột viêm phổi bệnh viện của
  Zosyn so với "trị Pseudomonas" của Bộ Y tế; liều 1 g ổ bụng của Merrem) và dải CrCl lệch với Bộ Y tế đều để
  `population_match = partial`, note ghi rõ lệch ở đâu.
- Kiểm bằng mã khi ghi (`seg2.py` trong thư mục tạm): mỗi bản ghi kèm một chuỗi bằng chứng (chỉ có trong kịch bản tạm,
  không lưu vào kho); chuỗi phải có trong bản đệm đã băm ở đúng trang của locator, và mọi số trong values phải nằm
  trong chuỗi đó. Ngoại lệ: "daily" (= 24 giờ), "q24h" (= 1 lần/ngày), "1.5 grams" (= 1500 mg).
- Tương thích với mẩu (hàm `compatible` của dự án): 93/156 mẩu Bảng 42 có ít nhất một bản ghi cùng thuốc ghép được về
  đơn vị; cả 69 bản ghi mới đều ghép được với ít nhất một mẩu. Chọn cặp đúng dải CrCl là việc của bước xét cặp.

| record_id | việc | lý do (ô · giá trị) | nguồn |
|---|---|---|---|
| F-ckd-476 | thêm | liều piperacillin/tazobactam mỗi lần — CrCl > 40 ml/phút, mọi chỉ định trừ viêm phổi bệnh viện: 3.375 g | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-477 | thêm | khoảng cách liều piperacillin/tazobactam — CrCl > 40 ml/phút, mọi chỉ định trừ viêm phổi bệnh viện: 6 h | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-478 | thêm | liều piperacillin/tazobactam mỗi lần — CrCl > 40 ml/phút, viêm phổi bệnh viện: 4.5 g · partial | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-479 | thêm | khoảng cách liều piperacillin/tazobactam — CrCl > 40 ml/phút, viêm phổi bệnh viện: 6 h · partial | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-480 | thêm | liều piperacillin/tazobactam mỗi lần — CrCl 20-40 ml/phút, mọi chỉ định trừ viêm phổi bệnh viện: 2.25 g | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-481 | thêm | khoảng cách liều piperacillin/tazobactam — CrCl 20-40 ml/phút, mọi chỉ định trừ viêm phổi bệnh viện: 6 h | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-482 | thêm | liều piperacillin/tazobactam mỗi lần — CrCl 20-40 ml/phút, viêm phổi bệnh viện: 3.375 g · partial | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-483 | thêm | khoảng cách liều piperacillin/tazobactam — CrCl 20-40 ml/phút, viêm phổi bệnh viện: 6 h · partial | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-484 | thêm | liều piperacillin/tazobactam mỗi lần — CrCl < 20 ml/phút (không lọc máu), mọi chỉ định trừ viêm phổi bệnh viện: 2.25 g | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-485 | thêm | khoảng cách liều piperacillin/tazobactam — CrCl < 20 ml/phút (không lọc máu), mọi chỉ định trừ viêm phổi bệnh viện: 8 h | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-486 | thêm | liều piperacillin/tazobactam mỗi lần — CrCl < 20 ml/phút (không lọc máu), viêm phổi bệnh viện: 2.25 g · partial | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-487 | thêm | khoảng cách liều piperacillin/tazobactam — CrCl < 20 ml/phút (không lọc máu), viêm phổi bệnh viện: 6 h · partial | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-488 | thêm | liều piperacillin/tazobactam mỗi lần — lọc máu, mọi chỉ định trừ viêm phổi bệnh viện: 2.25 g | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-489 | thêm | khoảng cách liều piperacillin/tazobactam — lọc máu, mọi chỉ định trừ viêm phổi bệnh viện: 12 h | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-490 | thêm | liều piperacillin/tazobactam mỗi lần — lọc máu, viêm phổi bệnh viện: 2.25 g · partial | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-491 | thêm | khoảng cách liều piperacillin/tazobactam — lọc máu, viêm phổi bệnh viện: 8 h · partial | Nhãn FDA ZOSYN 12/2024, tr. PDF 4 |
| F-ckd-492 | thêm | khoảng cách liều meropenem — CrCl > 50 ml/phút (người lớn): 8 h | Nhãn FDA MERREM IV 5/2025, tr. PDF 4 |
| F-ckd-493 | thêm | liều meropenem mỗi lần — CrCl > 50 ml/phút, nhiễm khuẩn ổ bụng (người lớn): 1 g · partial | Nhãn FDA MERREM IV 5/2025, tr. PDF 4 |
| F-ckd-494 | thêm | khoảng cách liều meropenem — CrCl 26-50 ml/phút (người lớn): 12 h | Nhãn FDA MERREM IV 5/2025, tr. PDF 4 |
| F-ckd-495 | thêm | liều meropenem mỗi lần — CrCl 26-50 ml/phút, nhiễm khuẩn ổ bụng (người lớn): 1 g · partial | Nhãn FDA MERREM IV 5/2025, tr. PDF 4 |
| F-ckd-496 | thêm | khoảng cách liều meropenem — CrCl 10-25 ml/phút (người lớn): 12 h | Nhãn FDA MERREM IV 5/2025, tr. PDF 4 |
| F-ckd-497 | thêm | khoảng cách liều meropenem — CrCl < 10 ml/phút (người lớn): 24 h · partial | Nhãn FDA MERREM IV 5/2025, tr. PDF 4 |
| F-ckd-498 | thêm | liều amoxicillin/clavulanat mỗi lần — GFR 10 đến < 30 ml/phút: 250-500 mg | Nhãn FDA AUGMENTIN 7/2026, tr. PDF 9 |
| F-ckd-499 | thêm | khoảng cách liều amoxicillin/clavulanat — GFR 10 đến < 30 ml/phút: 12 h | Nhãn FDA AUGMENTIN 7/2026, tr. PDF 9 |
| F-ckd-500 | thêm | liều amoxicillin/clavulanat mỗi lần — GFR < 10 ml/phút: 250-500 mg | Nhãn FDA AUGMENTIN 7/2026, tr. PDF 9 |
| F-ckd-501 | thêm | khoảng cách liều amoxicillin/clavulanat — GFR < 10 ml/phút: 24 h | Nhãn FDA AUGMENTIN 7/2026, tr. PDF 9 |
| F-ckd-502 | thêm | liều amoxicillin/clavulanat mỗi lần — lọc máu: 250-500 mg | Nhãn FDA AUGMENTIN 7/2026, tr. PDF 9 |
| F-ckd-503 | thêm | khoảng cách liều amoxicillin/clavulanat — lọc máu: 24 h | Nhãn FDA AUGMENTIN 7/2026, tr. PDF 9 |
| F-ckd-504 | thêm | liều ampicillin/sulbactam mỗi lần — CrCl ≥ 30 ml/phút/1,73 m²: 1.5-3 g | Nhãn FDA UNASYN 11/2025, tr. PDF 13 |
| F-ckd-505 | thêm | khoảng cách liều ampicillin/sulbactam — CrCl ≥ 30 ml/phút/1,73 m²: 6-8 h | Nhãn FDA UNASYN 11/2025, tr. PDF 13 |
| F-ckd-506 | thêm | liều ampicillin/sulbactam mỗi lần — CrCl 15-29 ml/phút/1,73 m²: 1.5-3 g | Nhãn FDA UNASYN 11/2025, tr. PDF 13 |
| F-ckd-507 | thêm | khoảng cách liều ampicillin/sulbactam — CrCl 15-29 ml/phút/1,73 m²: 12 h | Nhãn FDA UNASYN 11/2025, tr. PDF 13 |
| F-ckd-508 | thêm | liều ampicillin/sulbactam mỗi lần — CrCl 5-14 ml/phút/1,73 m²: 1.5-3 g · partial | Nhãn FDA UNASYN 11/2025, tr. PDF 13 |
| F-ckd-509 | thêm | khoảng cách liều ampicillin/sulbactam — CrCl 5-14 ml/phút/1,73 m²: 24 h · partial | Nhãn FDA UNASYN 11/2025, tr. PDF 13 |
| F-ckd-510 | thêm | liều ceftazidime mỗi lần — CrCl 31-50 ml/phút: 1 g | Nhãn FDA FORTAZ 2/2020, tr. PDF 15 |
| F-ckd-511 | thêm | khoảng cách liều ceftazidime — CrCl 31-50 ml/phút: 12 h | Nhãn FDA FORTAZ 2/2020, tr. PDF 15 |
| F-ckd-512 | thêm | liều cefuroxim tiêm mỗi lần — CrCl > 20 ml/phút: 750 mg; 1.5 g | Nhãn FDA ZINACEF 5/2021, tr. PDF 12 |
| F-ckd-513 | thêm | khoảng cách liều cefuroxim tiêm — CrCl > 20 ml/phút: 8 h | Nhãn FDA ZINACEF 5/2021, tr. PDF 12 |
| F-ckd-514 | thêm | liều cefuroxim tiêm mỗi lần — CrCl 10-20 ml/phút: 750 mg | Nhãn FDA ZINACEF 5/2021, tr. PDF 12 |
| F-ckd-515 | thêm | khoảng cách liều cefuroxim tiêm — CrCl 10-20 ml/phút: 12 h | Nhãn FDA ZINACEF 5/2021, tr. PDF 12 |
| F-ckd-516 | thêm | liều cefuroxim tiêm mỗi lần — CrCl < 10 ml/phút: 750 mg | Nhãn FDA ZINACEF 5/2021, tr. PDF 12 |
| F-ckd-517 | thêm | khoảng cách liều cefuroxim tiêm — CrCl < 10 ml/phút: 24 h | Nhãn FDA ZINACEF 5/2021, tr. PDF 12 |
| F-ckd-518 | thêm | liều cephalexin uống mỗi lần — CrCl 15-29 ml/phút: 250 mg · partial | Nhãn FDA KEFLEX 8/2026, tr. PDF 2 |
| F-ckd-519 | thêm | khoảng cách liều cephalexin uống — CrCl 15-29 ml/phút: 8-12 h · partial | Nhãn FDA KEFLEX 8/2026, tr. PDF 2 |
| F-ckd-520 | thêm | liều cephalexin uống mỗi lần — CrCl 5-14 ml/phút, chưa lọc máu: 250 mg · partial | Nhãn FDA KEFLEX 8/2026, tr. PDF 2 |
| F-ckd-521 | thêm | khoảng cách liều cephalexin uống — CrCl 5-14 ml/phút, chưa lọc máu: 24 h · partial | Nhãn FDA KEFLEX 8/2026, tr. PDF 2 |
| F-ckd-522 | thêm | liều ciprofloxacin uống mỗi lần — CrCl 30-50 ml/phút: 250-500 mg · partial | Nhãn FDA CIPRO uống 9/2024, tr. PDF 8 |
| F-ckd-523 | thêm | khoảng cách liều ciprofloxacin uống — CrCl 30-50 ml/phút: 12 h · partial | Nhãn FDA CIPRO uống 9/2024, tr. PDF 8 |
| F-ckd-524 | thêm | liều ciprofloxacin uống mỗi lần — CrCl 5-29 ml/phút: 250-500 mg · partial | Nhãn FDA CIPRO uống 9/2024, tr. PDF 8 |
| F-ckd-525 | thêm | khoảng cách liều ciprofloxacin uống — CrCl 5-29 ml/phút: 18 h · partial | Nhãn FDA CIPRO uống 9/2024, tr. PDF 8 |
| F-ckd-526 | thêm | liều ciprofloxacin uống mỗi lần — lọc máu hoặc lọc màng bụng: 250-500 mg · partial | Nhãn FDA CIPRO uống 9/2024, tr. PDF 8 |
| F-ckd-527 | thêm | khoảng cách liều ciprofloxacin uống — lọc máu hoặc lọc màng bụng: 24 h · partial | Nhãn FDA CIPRO uống 9/2024, tr. PDF 8 |
| F-ckd-528 | thêm | liều ciprofloxacin tĩnh mạch mỗi lần — CrCl 5-29 ml/phút: 200-400 mg · partial | Nhãn FDA CIPRO IV 3/2022, tr. PDF 6 |
| F-ckd-529 | thêm | khoảng cách liều ciprofloxacin tĩnh mạch — CrCl 5-29 ml/phút: 18-24 h · partial | Nhãn FDA CIPRO IV 3/2022, tr. PDF 6 |
| F-ckd-530 | thêm | liều colistin (colistimethat) theo ngày — CrCl 30-49 ml/phút: 2.5 mg/kg/day · partial | Nhãn FDA COLY-MYCIN M 7/2025, tr. PDF 7 |
| F-ckd-531 | thêm | liều ertapenem mỗi lần — CrCl ≤ 30 ml/phút/1,73 m² (kể cả lọc máu): 500 mg | Nhãn FDA INVANZ 3/2022, tr. PDF 4 |
| F-ckd-532 | thêm | khoảng cách liều ertapenem — CrCl ≤ 30 ml/phút/1,73 m² (kể cả lọc máu): 24 h | Nhãn FDA INVANZ 3/2022, tr. PDF 4 |
| F-ckd-533 | thêm | liều khởi đầu levofloxacin — CrCl 20-49 ml/phút, phác đồ 500 mg/24 giờ: 500 mg | Nhãn FDA LEVAQUIN 6/2020, tr. PDF 9 |
| F-ckd-534 | thêm | liều khởi đầu levofloxacin — CrCl 10-19 ml/phút, phác đồ 500 mg/24 giờ: 500 mg | Nhãn FDA LEVAQUIN 6/2020, tr. PDF 9 |
| F-ckd-535 | thêm | liều levofloxacin sau liều khởi đầu — CrCl 10-19 ml/phút, phác đồ 500 mg/24 giờ: 250 mg | Nhãn FDA LEVAQUIN 6/2020, tr. PDF 9 |
| F-ckd-536 | thêm | khoảng cách liều levofloxacin sau liều khởi đầu — CrCl 10-19 ml/phút, phác đồ 500 mg/24 giờ: 48 h | Nhãn FDA LEVAQUIN 6/2020, tr. PDF 9 |
| F-ckd-537 | thêm | liều khởi đầu levofloxacin — lọc máu hoặc CAPD, phác đồ 500 mg/24 giờ: 500 mg · partial | Nhãn FDA LEVAQUIN 6/2020, tr. PDF 9 |
| F-ckd-538 | thêm | liều levofloxacin sau liều khởi đầu — lọc máu hoặc CAPD, phác đồ 500 mg/24 giờ: 250 mg · partial | Nhãn FDA LEVAQUIN 6/2020, tr. PDF 9 |
| F-ckd-539 | thêm | khoảng cách liều levofloxacin sau liều khởi đầu — lọc máu hoặc CAPD, phác đồ 500 mg/24 giờ: 48 h · partial | Nhãn FDA LEVAQUIN 6/2020, tr. PDF 9 |
| F-ckd-540 | thêm | khoảng cách liều cefpodoxime — CrCl < 30 ml/phút: 24 h | Nhãn FDA VANTIN 5/2013, tr. PDF 18 |
| F-ckd-541 | thêm | số lần dùng cefpodoxime mỗi tuần — lọc máu: 3 times/week | Nhãn FDA VANTIN 5/2013, tr. PDF 18 |
| F-ckd-542 | thêm | số lần dùng ofloxacin mỗi ngày — CrCl 20-50 ml/phút: 1 times/day · partial | Nhãn FDA FLOXIN 1/2011, tr. PDF 24 |
| F-ckd-543 | thêm | số lần dùng ofloxacin mỗi ngày — CrCl < 20 ml/phút: 1 times/day · partial | Nhãn FDA FLOXIN 1/2011, tr. PDF 24 |
| F-ckd-544 | thêm | liều tối đa erythromycin mỗi ngày — suy thận nặng (GFR < 10 ml/phút): 1.5 g/day (<=) | WHO Model Formulary 2008, tr. PDF 625 |

### Khoảng trống còn lại của Bảng 42 (không ghi bản ghi)
| Thuốc (mẩu) | lý do |
|---|---|
| clarithromycin (p097-261..264) | nhãn Biaxin 9/2019 chỉ ghi "giảm 50% liều" khi CLcr < 30, mẩu ghi mg và giờ |
| imipenem/cilastatin (p097-282..287) | nhãn Primaxin 01/2022 dùng dải ≥90/60/30/15, mỗi dải hai phác đồ; dải của Bộ Y tế (31–70/21–30/< 20) giống nhãn cũ, cần nhãn cũ để so phiên bản |
| cefixime (p097-220..221) | nhãn Suprax 5/2025 ghi theo mL hoặc số viên, mg phải suy ra |
| cefotaxim (p097-222..230) | nhãn Claforan 2/2015 chỉ ghi giảm nửa liều khi CrCl < 20 ml/phút/1,73 m²; nhãn 9/2026 chỉ là nhãn hộp |
| cefaclor (p097-215..219), acid nalidixic (p097-312..313) | Drugs@FDA chỉ có nhãn cũ (Ceclor 2004, NegGram 2012); chưa tải, chưa kiểm |
| gentamicin (p097-275..281), vancomycin (p097-348..352) | openFDA: gentamicin chỉ có hồ sơ ANDA không kèm tài liệu nhãn; Vancocin NDA 050606 là viên nang uống (không phải dạng tiêm). Chưa tìm nhãn dạng tiêm |
| teicoplanin (p097-334..347) | không có trên Drugs@FDA (openFDA không thấy); phía EU cần SmPC hoặc tài liệu EMA (chưa tìm) |
| erythromycin % liều (p097-269) | WMF chỉ có liều tối đa |
| meropenem viêm màng não/CRE (p097-304..311) | nhãn Merrem chỉ có chỉ định viêm màng não ở trẻ ≥ 3 tháng |
| ampicillin/sulbactam liều cao Acinetobacter (p097-209..214) | nhãn Unasyn có nêu Acinetobacter calcoaceticus trong danh sách vi khuẩn nhưng không có phác đồ liều cao; nhãn giới hạn sulbactam ≤ 4 g/ngày (tr. PDF 12) |
| colistin ≥ 50 và ≤ 20 (p097-265/266/268) | nhãn ghi mg/kg/ngày chia liều hoặc 1,5 mg/kg mỗi 36 giờ; muốn so với mẩu mg/kg mỗi lần hoặc mg/kg/ngày thì phải suy ra |
