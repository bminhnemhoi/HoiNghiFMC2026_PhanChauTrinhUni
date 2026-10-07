# Thu thập có đích vòng 2 — nhóm `copd` (hen + BPTNMT), câu hỏi chưa có đối chiếu

- **Ngày:** 2026-10-08 · **Người làm:** agent AI (counterpart-matcher), không phải bác sĩ hay người. Nhiệm vụ: `scripts/workflows/prompts/foreign_targeted_collect.md`.
- **Đầu vào:** `logs/wf/collect/copd_targets_u.md` (100 câu hỏi, không kèm giá trị Bộ Y tế — tôi không mở giá trị Bộ Y tế của các mẩu này). Nguồn đã có/bị chặn: `review/foreign_audit/copd_update.md`.
- **Trạng thái:** XONG — đã xét đủ 100/100 câu hỏi (không còn câu "chưa xét"), 2 đoạn ghi kho.
- **Kết quả:** 35 bản ghi mới F-copd-146…180 — theo system: OTHER 21 (GOLD 2026/2025/2019, GLIM), US 7 (VA/DoD 2021 và 2014, ATS 2020 oxy, ATS/ERS 2019), WHO_global 5 (WHO PEN 2020/2013, WHO cúm 2024), EU_UK 2 (BTS macrolide 2020), WHO_WPRO 0 (không có hướng dẫn BPTNMT riêng của WPRO, như sổ nguồn). Theo câu hỏi: 30 câu có bản ghi mới (2 trong số đó cũng đã có bản ghi cũ chưa xét), 6 câu đã có bản ghi từ vòng cập nhật nhưng chưa sinh ứng viên, 61 câu không tìm được, 3 câu không xét (thang SCORE2/SCORE2-OP của ESC — nhiệm vụ loại ESC/ESH).
- **Tệp đã ghi:** `data/interim/foreign_parts/copd.jsonl` (180 dòng, trước 145; sha256 `fb371a7f2381…`), `data/interim/foreign_sources/copd.jsonl` (35 dòng, trước 30; sha256 `d2aebb56c4bf…`). Bản gốc trước lượt này: kho `de38363da120…`, sổ `35dda958f08d…` (lưu trong thư mục tạm). Không đổi/xóa bản ghi cũ.
- **Quy tắc đã giữ:** chỉ lưu giá trị + nguồn + vị trí (mọi trường chữ ≤ 200 ký tự, không chuỗi 9 từ nào trùng văn bản nguồn); không dùng nhãn thuốc; mỗi phác đồ một mục `drugs`; mốc và chiều so sánh ghi đúng như nguồn; mỗi giá trị có trên đúng trang PDF ghi trong locator (giá trị chỉ có trong hình: đã dựng ảnh trang và xem); không ESC/ESH; không commit; không sửa `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`; không đọc `data/runs/`.
- **Cổng mỗi lần ghi** (`apply.py`, chỉ ghi khi 0 lỗi): `foreign_store.check_record`; record_id không trùng mọi tệp kho; url/page_sha256 khớp chỉ mục bản đệm; số/thuốc có trên trang locator (hoặc `figure_ok` khi đọc từ ảnh); kiểm chuỗi 9 từ.

## Lưu ý quan trọng về danh sách đích
Danh sách đích sinh từ `match_candidates.jsonl` (2/10 07:00), TRƯỚC khi vòng cập nhật (2/10 12:54) thêm F-copd-111…145. Vì vậy 8 câu hỏi trong danh sách **đã có bản ghi trả lời nhưng chưa từng được sinh ứng viên/xét cặp**; tôi không thêm bản trùng cùng nguồn:
- A-2131_2026-p001-107 → F-copd-140 (roflumilast, GOLD 2026) · p001-109 → F-copd-139 (azithromycin) · p001-110 → F-copd-142 · p001-113 → F-copd-141
- A-2131_2026-p034-029 → F-copd-143 (corticoid đợt cấp, GOLD 2026) · p067-171 → F-copd-143
- A-2131_2026-p067-066 → F-copd-137 (SaO2 88–92% khi NIV, BTS/ICS) · p034-154 → F-copd-138 (cải thiện trong 1–2 giờ, BTS/ICS)

Việc cho người điều phối: sinh lại ứng viên (`vnsoc.match.candidates`) rồi xét cặp các mẩu này cùng các bản ghi mới dưới đây.

## Đoạn 1 — GOLD 2026 + ấn bản cũ GOLD 2019/2025 (16 bản ghi, F-copd-146…161, system OTHER)
| record_id | câu hỏi (atom_id) | giá trị | nguồn · vị trí | population_match |
|---|---|---|---|---|
| F-copd-146 | A-2131_2026-p001-092 | BCAT máu < 2% (yếu tố nguy cơ viêm phổi) | GOLD 2026 tr.161 | partial (độc lập với ICS) |
| F-copd-147 | A-2131_2026-p001-126 | BCAT ≥ 100/µL → LABA+LAMA+ICS (đang LABA+ICS) | GOLD 2026 tr.80 | full |
| F-copd-148 | A-2131_2026-p001-128 | BCAT < 100/µL → LABA+LAMA (đang LABA+ICS) | GOLD 2026 tr.80 | full |
| F-copd-149 | A-2131_2026-p001-135 | SaO2 88% (kèm tăng áp phổi/phù/đa hồng cầu) | GOLD 2026 tr.87 | full |
| F-copd-150 | A-2131_2026-p001-155 | PaO2 < 60 mmHg (chuyển đánh giá ghép phổi) | GOLD 2026 tr.102 | full |
| F-copd-151 | A-2131_2026-p001-157 | FEV1 < 15–20% (danh sách ghép) | GOLD 2026 tr.102 | full |
| F-copd-152 | A-2131_2026-p001-158 | ≥ 3 đợt cấp nặng/năm trước (danh sách ghép) | GOLD 2026 tr.102 | full |
| F-copd-153 | A-2131_2026-p034-024 | SABA pMDI mỗi 2–4 giờ sau 2–3 liều đầu | GOLD 2026 tr.114 | partial (SABA chung; không tách ngoại trú) |
| F-copd-154 | A-2131_2026-p034-032; p034-095 | budesonide khí dung (thay corticoid toàn thân) | GOLD 2026 tr.114 | partial |
| F-copd-155 | A-2131_2026-p034-187; p034-231 | 60–80% mức tối đa giới hạn bởi triệu chứng | GOLD 2026 tr.170 | partial |
| F-copd-156 | A-2131_2026-p034-230 | Borg 4–6 | GOLD 2026 tr.170 | full |
| F-copd-157 | A-2131_2026-p067-002 | dự đoán sống < 6 tháng (định nghĩa hospice) | GOLD 2026 tr.93 | partial |
| F-copd-158 | A-2131_2026-p001-112 | ≥ 1 lần nhập viện vì đợt cấp/năm trước (roflumilast, đang bộ ba) | GOLD 2019 v1.7 tr.111 (ấn bản cũ) | full |
| F-copd-159 | A-5904_2019-p035-047 | CAT > 20 (Hình 4.1) và CAT ≥ 20 (chữ) — khởi trị LAMA+LABA nhóm D | GOLD 2019 v1.7 tr.107 (hình, đã xem ảnh), tr.109 | full |
| F-copd-160 | A-2131_2026-p067-156 | PaO2 < 40 mmHg (5,3 kPa) — nhập ICU | GOLD 2025 Hình 4.7 tr.131 (hình, đã xem ảnh) | full |
| F-copd-161 | A-2131_2026-p067-157 | pH < 7,25 — nhập ICU | GOLD 2025 Hình 4.7 tr.131 (hình, đã xem ảnh) | full |

Ghi chú đoạn 1: GOLD 2026 Hình 4.4 (tr.109) giữ tiêu chí ICU nhưng bỏ ngưỡng số; Hình 4.9 (tr.119, thở máy xâm nhập) không có ngưỡng số → p034-161/163 không có đối chiếu trong GOLD 2025/2026. GOLD 2019 tr.109 có ký tự "≥" mất trong lớp chữ (đã dựng ảnh: "CAT™ ≥ 20"); Hình 4.1 ghi "CAT > 20" — ghi cả hai mục, chú thích rõ. Sổ nguồn: dòng GOLD 2019 sửa ghi chú (nay là nguồn của 2 bản ghi ấn bản cũ). Tự kiểm sau đoạn 1: `foreign_store --only copd` → 165 bản ghi, 0 bị loại.

## Đoạn 2 — WHO PEN, VA/DoD, ATS, BTS, WHO cúm, ATS/ERS hô hấp ký, GLIM (19 bản ghi, F-copd-162…180)
| record_id | câu hỏi (atom_id) | giá trị | nguồn · vị trí | system · population_match |
|---|---|---|---|---|
| F-copd-162 | A-5904_2019-p035-061; A-2131_2026-p067-164 | salbutamol hít liều cao | WHO PEN 2020 tr.45 (phông mã hóa, đã xem ảnh) | WHO_global · full (p067-164 khác tuyến) |
| F-copd-163 | như 162 | salbutamol hít liều cao | WHO PEN 2013 Protocol 3.2 tr.25 (ấn bản trước) | WHO_global · full |
| F-copd-164 | A-5904_2019-p035-068; A-2131_2026-p034-029; p067-171 | prednisolone uống (đợt cấp nặng) | WHO PEN 2020 tr.45 (ảnh) | WHO_global · full (p067-171 khác tuyến) |
| F-copd-165 | như 164 | prednisolone uống | WHO PEN 2013 tr.25 (ấn bản trước) | WHO_global · full |
| F-copd-166 | A-2131_2026-p034-029 | glucocorticoid uống, liều theo prednisone-tương đương (key: prednisone) | VA/DoD 2021 Sidebar 4 tr.20 | US · partial |
| F-copd-167 | A-2131_2026-p001-135 | SpO2 89% (kèm phù/Hct ≥ 55%/P phế) | ATS 2020 oxy tại nhà (PMC7667898) | US · partial (SpO2 so với SaO2) |
| F-copd-168 | A-2131_2026-p001-135 | SaO2 > 88% và ≤ 90% (kèm dấu thiếu oxy mô) | VA/DoD 2021 KN 15 tr.33 | US · full |
| F-copd-169 | A-2131_2026-p001-117 | QTc > 450 ms (nam) → ngừng macrolide | BTS macrolide 2020 tr.6 | EU_UK · partial |
| F-copd-170 | A-2131_2026-p001-117 | QTc > 470 ms (nữ) → ngừng macrolide | BTS macrolide 2020 tr.6 | EU_UK · partial |
| F-copd-171 | A-2131_2026-p034-127 | trong vòng 2 ngày từ khởi phát (cúm không nặng, nguy cơ cao) | WHO cúm 2024 tr.46 | WHO_global · partial |
| F-copd-172 | A-2131_2026-p001-063 | nín thở 10 giây (MDI) | VA/DoD 2021 Phụ lục G tr.71 | US · partial |
| F-copd-173 | A-2131_2026-p001-064 | chờ ≥ 60 giây giữa các nhát (MDI) | VA/DoD 2021 Phụ lục G tr.71 | US · partial |
| F-copd-174 | A-2131_2026-p100-281 | nhồi máu cơ tim cấp trong vòng 1 tuần (chống chỉ định tương đối) | ATS/ERS 2019 hô hấp ký Bảng 2 (PMC6794117) | US · full |
| F-copd-175 | A-2131_2026-p034-239 | BMI < 20 (< 70 tuổi) | GLIM 2019 Bảng 2 (PMC6438340) | OTHER · partial |
| F-copd-176 | A-2131_2026-p034-239 | BMI < 18,5 (châu Á, < 70 tuổi) | GLIM 2019 Bảng 2 | OTHER · partial |
| F-copd-177 | A-2131_2026-p034-239 | BMI < 22 (> 70 tuổi) | GLIM 2019 Bảng 2 | OTHER · partial |
| F-copd-178 | A-2131_2026-p034-239 | BMI < 20 (châu Á, > 70 tuổi) | GLIM 2019 Bảng 2 | OTHER · partial |
| F-copd-179 | A-2131_2026-p034-240 | sụt cân > 5% trong 6 tháng qua (first_version_date 2019) | GLIM 2025 (PMC12053077) | OTHER · partial (khung 6 tháng) |
| F-copd-180 | A-2131_2026-p034-239 | BMI < 20 (BPTNMT nặng suy dinh dưỡng) | VA/DoD 2014 KN 38 (bảng đối chiếu bản 2021 tr.61; đã bị xóa) | US · partial |

Ghi chú đoạn 2:
- GLIM là đồng thuận chẩn đoán suy dinh dưỡng toàn cầu (ESPEN/ASPEN/FELANPE/PENSA), không phải hướng dẫn BPTNMT; ghi `OTHER` như GOLD/GINA. Có tiêu chí BMI riêng cho người châu Á; chẩn đoán cần thêm ≥ 1 tiêu chí căn nguyên → mọi bản ghi GLIM để `partial`. Người xét cặp chọn bản ghi đúng tuổi/quần thể.
- F-copd-166 (VA/DoD) và F-copd-143 (GOLD) quy thuốc theo "prednisone-tương đương"; nếu người xét cặp/bác sĩ thật cho rằng đó chỉ là đơn vị quy liều chứ không phải lựa chọn thuốc, nên loại cặp.
- F-copd-180: khuyến cáo 2014 đã bị xóa ở bản 2021 (theo tiền lệ F-copd-100/101: tên nguồn ghi ấn bản cũ, url là tài liệu mới chép lại khuyến cáo cũ).
- Sổ nguồn: thêm 5 dòng (ATS/ERS 2019 hô hấp ký, GLIM 2019, GLIM 2025: `fetched`; ATS 2002 nghiệm pháp đi bộ 6 phút, ERS/ATS 2022 diễn giải chức năng hô hấp: `blocked`); sửa 3 dòng (GOLD 2019: nay là nguồn bản ghi ấn bản cũ; NICE NG115, NG114: kiểm lại 8/10/2026 vẫn 403).
- Tự kiểm sau đoạn 2: `foreign_store --only copd` → 184 bản ghi (180 + 4 `pilot__copd`), 0 bị loại; `python -m vnsoc.schemas foreign data/interim/foreign_parts/copd.jsonl` → OK 180 dòng.

## Bảng theo câu hỏi (thứ tự tệp đích; 100 dòng)
"MỚI" = có bản ghi mới ở lượt này · "đã có" = bản ghi có sẵn từ vòng cập nhật, chưa từng được sinh ứng viên · "không" = không tạo bản ghi (nguồn đã xem · lý do).

| # | atom_id | kết quả | nguồn đã xem · lý do |
|---|---|---|---|
| 1 | A-2131_2026-p001-107 | đã có F-copd-140 | GOLD 2026 tr.77; bản ghi thêm ở vòng cập nhật, chưa sinh ứng viên |
| 2 | A-2131_2026-p001-109 | đã có F-copd-139 | như trên |
| 3 | A-2131_2026-p001-110 | đã có F-copd-142 | như trên |
| 4 | A-2131_2026-p001-113 | đã có F-copd-141 | như trên |
| 5 | A-2131_2026-p034-029 | MỚI F-copd-164, 165, 166 (+ đã có 143) | WHO PEN 2020/2013 prednisolone uống; VA/DoD Sidebar 4 |
| 6 | A-2131_2026-p034-032 | MỚI F-copd-154 | GOLD 2026 tr.114 |
| 7 | A-2131_2026-p034-080 | không | GOLD 2026 tr.115–116 (chỉ 'quinolone ở người chọn lọc', cấy đờm khi nghi Pseudomonas), VA/DoD Sidebar 5: không phân theo Pseudomonas; NICE NG114 bị chặn |
| 8 | A-2131_2026-p034-081 | không | như p034-080; NICE NG114 bị chặn |
| 9 | A-2131_2026-p034-095 | MỚI F-copd-154 | GOLD 2026 tr.114 (không tách nội trú) |
| 10 | A-2131_2026-p034-123 | không | GOLD 2026, VA/DoD không nêu phối hợp cho P. aeruginosa đa kháng; NICE NG114 bị chặn |
| 11 | A-2131_2026-p034-132 | không | GOLD 2026 tr.116 chỉ nêu cấy đờm/Gram âm, không nêu thuốc; NICE NG114 bị chặn |
| 12 | A-2131_2026-p034-273 | không | GOLD 2026 Hình 3.20 tr.93 và ATS 2020 câu hỏi 6 chỉ nêu nhóm (opiates/opioid-based therapy); morphine chỉ trong mô tả nghiên cứu → không mã hóa INN |
| 13 | A-2131_2026-p067-164 | MỚI F-copd-162, 163 (khác tuyến) | WHO PEN 2020/2013 salbutamol; GOLD 2026 tr.114 chỉ nêu nhóm SABA ± SAMA |
| 14 | A-2131_2026-p067-171 | MỚI F-copd-164, 165 (khác tuyến) (+ đã có 143) | WHO PEN 2020/2013 |
| 15 | A-2131_2026-p100-214 | không | macrolide thay thế theo thuốc tương tác: chỉ có trong nhãn thuốc/tra cứu tương tác (loại theo D41/D43); BTS macrolide 2020 chỉ nói không dùng macrolide khi đang dùng thuốc kéo dài QT |
| 16 | A-2131_2026-p100-216 | không | như p100-214 |
| 17 | A-2131_2026-p100-235 | không | như p100-214 |
| 18 | A-2131_2026-p100-237 | không | như p100-214 |
| 19 | A-2131_2026-p100-239 | không | như p100-214 |
| 20 | A-5904_2019-p035-061 | MỚI F-copd-162, 163 | WHO PEN 2020 tr.45 (ảnh), 2013 tr.25 |
| 21 | A-5904_2019-p035-065 | không | WHO PEN 2020/2013: theophylline uống chỉ ở bước 2 BPTNMT ổn định, không cho đợt cấp; GOLD 2026 tr.114: không khuyến cáo methylxanthine tĩnh mạch |
| 22 | A-5904_2019-p035-068 | MỚI F-copd-164, 165 | WHO PEN 2020 tr.45 (ảnh), 2013 tr.25 |
| 23 | A-2131_2026-p001-009 | không | tiêu chí '% dự đoán' của ERS/ATS 2022 (bị chặn); GOLD 2026 không nêu; GINA 2026 tr.33 chỉ thuật lại đề xuất ERS/ATS, không phải khuyến cáo của GINA (bối cảnh hen) |
| 24 | A-2131_2026-p001-077 | không | GOLD 2026, GINA 2026 (như vòng cập nhật): không có ngưỡng dao động FEV1 theo mL |
| 25 | A-2131_2026-p001-087 | không | GOLD 2026 Hình 3.10 tr.78: 'viêm phổi tái diễn' (không số lần) |
| 26 | A-2131_2026-p001-088 | không | GOLD 2026 Hình 3.10: 'tiền sử nhiễm mycobacteria' (định tính, không % diện tích) |
| 27 | A-2131_2026-p001-091 | không | GOLD 2026 tr.161: 'tắc nghẽn nặng' (không số); GOLD 2019/2025 không có số |
| 28 | A-2131_2026-p001-092 | MỚI F-copd-146 | GOLD 2026 tr.161 |
| 29 | A-2131_2026-p001-112 | MỚI F-copd-158 | GOLD 2019 tr.111 (ấn bản cũ); GOLD 2026 tr.77 không số |
| 30 | A-2131_2026-p001-117 | MỚI F-copd-169, 170 | BTS macrolide 2020 tr.6 |
| 31 | A-2131_2026-p001-118 | không | BTS macrolide 2020, GOLD 2026: không ngưỡng GFR |
| 32 | A-2131_2026-p001-122 | không | GOLD 2019 tr.110, GOLD 2026 tr.77: 'ICS bắt đầu không phù hợp (vd. không có tiền sử đợt cấp)' — định tính |
| 33 | A-2131_2026-p001-126 | MỚI F-copd-147 | GOLD 2026 tr.80 |
| 34 | A-2131_2026-p001-128 | MỚI F-copd-148 | GOLD 2026 tr.80 |
| 35 | A-2131_2026-p001-135 | MỚI F-copd-149, 167, 168 | GOLD 2026 tr.87; ATS 2020 oxy; VA/DoD KN 15 |
| 36 | A-2131_2026-p001-146 | không | GOLD 2026 tr.97–101, VA/DoD 2021: không tiêu chí chọn LVRS; NICE NG115 bị chặn |
| 37 | A-2131_2026-p001-147 | không | như p001-146 |
| 38 | A-2131_2026-p001-148 | không | như p001-146; GOLD chỉ nêu nhóm tăng tử vong (FEV1 ≤ 20% và DLCO ≤ 20%/khí phế thũng đồng nhất) — ngược chiều câu hỏi, không ghi |
| 39 | A-2131_2026-p001-149 | không | như p001-148 |
| 40 | A-2131_2026-p001-150 | không | như p001-146; RV ≥ 175% (tr.101) là phân nhóm của một RCT can thiệp nội soi, không phải LVRS |
| 41 | A-2131_2026-p001-151 | không | như p001-146 |
| 42 | A-2131_2026-p001-152 | không | như p001-146 |
| 43 | A-2131_2026-p001-155 | MỚI F-copd-150 | GOLD 2026 tr.102 |
| 44 | A-2131_2026-p001-157 | MỚI F-copd-151 | GOLD 2026 tr.102 |
| 45 | A-2131_2026-p001-158 | MỚI F-copd-152 | GOLD 2026 tr.102 |
| 46 | A-2131_2026-p034-087 | không | GOLD 2026 tr.115–116; VA/DoD 2014 KN 41 ('dùng kháng sinh gần đây', không số tháng); NICE NG114 bị chặn |
| 47 | A-2131_2026-p034-094 | không | GOLD 2026 tr.111, 114: chỉ định tính (corticoid hiệu quả hơn khi BCAT cao), không ngưỡng |
| 48 | A-2131_2026-p034-127 | MỚI F-copd-171 | WHO cúm 2024 tr.46; IDSA 2018: người nguy cơ cao điều trị bất kể thời gian (không số) |
| 49 | A-2131_2026-p034-144 | không | như p034-087; NICE NG114 bị chặn |
| 50 | A-2131_2026-p034-161 | không | GOLD 2026 Hình 4.9 tr.119, GOLD 2025 Hình 4.9 tr.132: định tính; BTS/ICS 2016 chỉ có pH < 7,25 (F-copd-107) |
| 51 | A-2131_2026-p034-163 | không | như p034-161 |
| 52 | A-2131_2026-p034-169 | không xét | SCORE2 là thang của ESC (nhiệm vụ loại ESC/ESH); không nguồn ngoài ESC dùng thang này |
| 53 | A-2131_2026-p034-170 | không xét | như p034-169 |
| 54 | A-2131_2026-p034-171 | không xét | như p034-169 (SCORE2-OP) |
| 55 | A-2131_2026-p034-172 | không | chỉ có trong hướng dẫn tim mạch (ESC bị loại); các nguồn BPTNMT đã xem không nêu |
| 56 | A-2131_2026-p034-239 | MỚI F-copd-175…178, 180 | GLIM 2019 Bảng 2; VA/DoD 2014 KN 38 (đã bị xóa); GOLD 2026 tr.94, 174 không ngưỡng |
| 57 | A-2131_2026-p034-240 | MỚI F-copd-179 | GLIM 2025 (giữ mốc 2019) |
| 58 | A-2131_2026-p034-241 | không | GLIM 2019/2025 không có khung 1 tháng |
| 59 | A-2131_2026-p067-002 | MỚI F-copd-157 | GOLD 2026 tr.93 |
| 60 | A-2131_2026-p067-043 | không | khởi động lại bình xịt: thông tin nhãn thuốc (loại theo D41/D43) |
| 61 | A-2131_2026-p067-081 | không | BTS/ICS 2016 không nêu ngưỡng pH cho từng nhánh chỉnh IPAP/EPAP |
| 62 | A-2131_2026-p067-086 | không | như p067-081 |
| 63 | A-2131_2026-p067-096 | không (xem F-copd-137) | BTS/ICS 2016 KN 4: SaO2 88–92% khi NIV (F-copd-137) có thể xét như đối ứng partial |
| 64 | A-2131_2026-p067-112 | không | ATS 2002 nghiệm pháp đi bộ 6 phút bị chặn |
| 65 | A-2131_2026-p067-113 | không | như p067-112 |
| 66 | A-2131_2026-p067-114 | không | như p067-112 |
| 67 | A-2131_2026-p067-151 | không | không nguồn nào đã xem dùng PUMA (GOLD 2026 tr.45, 47 chỉ nêu CDQ, CAPTURE) |
| 68 | A-2131_2026-p067-156 | MỚI F-copd-160 | GOLD 2025 Hình 4.7 tr.131 (ảnh) |
| 69 | A-2131_2026-p067-157 | MỚI F-copd-161 | GOLD 2025 Hình 4.7 tr.131 (ảnh) |
| 70 | A-2131_2026-p100-015 | không | chỉnh liều amikacin theo Clcr: nhãn thuốc/tra cứu thuốc (loại); hướng dẫn BPTNMT không nêu |
| 71 | A-2131_2026-p100-229 | không | như nhãn thuốc; BTS macrolide 2020 không có ngưỡng QTc riêng cho saquinavir/ritonavir |
| 72 | A-2131_2026-p100-231 | không | như p100-229 |
| 73 | A-2131_2026-p100-232 | không | như p100-229 |
| 74 | A-2131_2026-p100-281 | MỚI F-copd-174 | ATS/ERS 2019 hô hấp ký Bảng 2 |
| 75 | A-5904_2019-p035-025 | không | WHO PEN 2020/2013, GOLD 2026: không ngưỡng mMRC chuyển tuyến |
| 76 | A-5904_2019-p035-047 | MỚI F-copd-159 | GOLD 2019 Hình 4.1 + tr.109 (ấn bản cũ) |
| 77 | A-2131_2026-p001-139 | không | GOLD 2026 Hình 3.18 chỉ có SaO2 ≥ 90% (F-copd-022); không nguồn nào nêu PaO2 đích |
| 78 | A-2131_2026-p034-149 | không | GOLD 2026, BTS oxy 2017: đích SpO2 88–92% (F-copd-102), không PaO2 đích |
| 79 | A-2131_2026-p034-187 | MỚI F-copd-155 | GOLD 2026 tr.170 |
| 80 | A-2131_2026-p034-230 | MỚI F-copd-156 | GOLD 2026 tr.170 |
| 81 | A-2131_2026-p034-231 | MỚI F-copd-155 | GOLD 2026 tr.170 |
| 82 | A-2131_2026-p067-066 | đã có F-copd-137 | BTS/ICS 2016; thêm ở vòng cập nhật, chưa sinh ứng viên |
| 83 | A-2131_2026-p067-073 | không | BTS/ICS 2016: đích SaO2 (F-copd-137), không PaO2 |
| 84 | A-2131_2026-p067-074 | không | BTS/ICS 2016 không nêu nhịp thở đích |
| 85 | A-2131_2026-p001-063 | MỚI F-copd-172 | VA/DoD Phụ lục G tr.71 |
| 86 | A-2131_2026-p001-064 | MỚI F-copd-173 | VA/DoD Phụ lục G tr.71 |
| 87 | A-2131_2026-p001-119 | không | GOLD 2026 tr.77: ngừng ICS khi không đáp ứng, không số tháng |
| 88 | A-2131_2026-p001-160 | không | GOLD 2026 tr.74 'khoảng thích hợp' (không số); VA/DoD không |
| 89 | A-2131_2026-p001-162 | không | không nguồn nào đã xem nêu chụp X-quang định kỳ |
| 90 | A-2131_2026-p034-024 | MỚI F-copd-153 | GOLD 2026 tr.114 |
| 91 | A-2131_2026-p034-025 | không | GOLD 2026 tr.114 chỉ có hai pha (mỗi giờ × 2–3 liều, rồi mỗi 2–4 giờ) |
| 92 | A-2131_2026-p034-035 | không | GOLD 2026 tr.114 không nêu thời gian budesonide khí dung |
| 93 | A-2131_2026-p034-046 | không | GOLD 2026, VA/DoD không nêu thời gian riêng cho azithromycin; NICE NG114 bị chặn |
| 94 | A-2131_2026-p034-085 | không | GOLD 2026, VA/DoD không nêu thời điểm đánh giá đáp ứng kháng sinh; NICE NG114 bị chặn |
| 95 | A-2131_2026-p034-098 | không | như p034-035 |
| 96 | A-2131_2026-p034-118 | không | khoảng liều kháng sinh tĩnh mạch: chỉ nhãn thuốc (loại) hoặc NICE NG114 bị chặn |
| 97 | A-2131_2026-p034-120 | không | như p034-118 |
| 98 | A-2131_2026-p034-122 | không | như p034-118 |
| 99 | A-2131_2026-p034-145 | không | như p034-085; NICE NG114 bị chặn |
| 100 | A-2131_2026-p034-154 | đã có F-copd-138 | BTS/ICS 2016 tr.23; thêm ở vòng cập nhật, chưa sinh ứng viên |

## Nguồn bị chặn / trả phí — cần người dùng lấy tay (đã ghi sổ nguồn)
Tôi không vượt chặn hay tường phí. Lưu tay bằng trình duyệt rồi báo người điều phối chạy lại lượt thu thập:
1. **NICE NG114** (kháng sinh đợt cấp): https://www.nice.org.uk/guidance/ng114 — mở được sẽ trả lời các câu kháng sinh còn trống: p034-080/081/123/132 (lựa chọn), p034-087/144 (kháng sinh gần đây), p034-085/145 (thời điểm đánh giá lại), p034-046 (thời gian azithromycin), p034-118/120/122 (khoảng liều).
2. **NICE NG115** (BPTNMT ≥ 16 tuổi): https://www.nice.org.uk/guidance/ng115 — tiêu chí LVRS (p001-146…152), theo dõi định kỳ (p001-160).
3. **ATS 2002 — nghiệm pháp đi bộ 6 phút** (AJRCCM 2002;166:111): https://doi.org/10.1164/ajrccm.166.1.at1102 — p067-112/113/114.
4. **ERS/ATS 2022 — diễn giải chức năng hô hấp** (Eur Respir J 2022;60:2101499): https://doi.org/10.1183/13993003.01499-2021 — p001-009.
5. (Còn từ vòng trước) ERS/ATS 2017 đợt cấp, ERS/ATS 2017 NIV, đính chính BTS/ICS 2017 — xem `copd_update.md`.

## Việc cho người điều phối
- Gộp kho rồi sinh lại ứng viên và xét cặp cho: 35 bản ghi mới (F-copd-146…180) và 8 mẩu đã có bản ghi từ vòng cập nhật (danh sách ở đầu tệp).
- Có thể xét cặp partial: p067-096 ↔ F-copd-137 (SaO2 88–92% khi NIV là dải đích, câu hỏi là ngưỡng hạ FiO2).
- Ghi chú phương pháp: GLIM (đồng thuận dinh dưỡng, `OTHER`) và các bản ghi ấn bản cũ (GOLD 2019, GOLD 2025, VA/DoD 2014, WHO PEN 2013) đều ghi rõ trong `source`/`note`; nếu đăng ký trước chỉ nhận hướng dẫn bệnh học, người dùng quyết có giữ GLIM không.

## Đầu ra công cụ
Không dùng WebSearch/WebFetch ở lượt này (chỉ `vnsoc.match.sources fetch` và đọc bản đệm). Quét 3 bản đệm mới tải (ATS/ERS 2019, GLIM 2019, GLIM 2025) với các mẫu "system reminder", "ignore previous", "new instruction", "you must", "assistant:", "override": 1 tệp khớp nhưng là văn bản kỹ thuật/giấy phép bình thường ("you must place a reprint order", "ability to override the BEV acceptability") — không có dòng nào tự xưng là chỉ thị; không có gì phải bỏ qua.

## Tái hiện
Tệp tạm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_u__copd/` — `srcmeta.py` (siêu dữ liệu nguồn + dựng bản ghi), `chunk1.py`/`chunk2.py` → `chunk01.json`/`chunk02.json`, `apply.py` (cổng, chỉ ghi khi 0 lỗi), `changes.jsonl` (nhật ký), `report_table.py` → `table.txt` (bảng 100 câu; kiểm mỗi bản ghi mới có atom_id đầy đủ thuộc tệp đích), `sr.py`/`pg.py`/`render.py` (đọc trang, dựng ảnh trang — chỉ để đọc, không lưu), `orig_foreign_parts_copd.jsonl`/`orig_foreign_sources_copd.jsonl` (bản gốc), ảnh trang đã xem `img_*.png`.
```
cd "/d/phan chau trinh _ y khoa"
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only copd     # 184 bản ghi, 0 bị loại
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep fa12e8e2dbd2 "switched to LABA+LAMA if it is"        # 147/148 (GOLD 2026 tr.80)
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep fa12e8e2dbd2 "three or more severe exacerbations"    # 152
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep b7eca803c47a "at least one hospitalization"          # 158 (GOLD 2019 tr.111)
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep fc27eaeac0b2 "should stop the macrolide"             # 169/170
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep 1950411bf530 "myocardial infarction within 1 wk"     # 174
```
