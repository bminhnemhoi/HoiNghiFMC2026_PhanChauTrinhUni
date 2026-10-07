# Thu thập có đích vòng 2 (T2.6b, `_u`) — nhóm `resp_infection`

- **Ngày:** 2026-10-08. **Người làm:** counterpart-matcher (agent AI), không phải bác sĩ, cũng không phải người.
- **Đầu vào:** `logs/wf/collect/resp_infection_targets_u.md` (100 câu hỏi: first_line/drugs 46, threshold/num 27, target/num 5, duration/num 22). Danh sách này không kèm giá trị Bộ Y tế. Tôi không đọc tệp mẩu, không đọc `data/runs/`.
- **Đã thấy một giá trị Bộ Y tế ngoài ý muốn:** khi xem cấu trúc `data/interim/match_parts/foreign__r5_resp_infection__01.jsonl` (in 1500 byte đầu), tôi thấy ghi chú loại cặp của A-2147_2026-p001-004, trong đó có giá trị Bộ Y tế. Sau đó tôi không đọc thêm tệp xét cặp nào. Giá trị ATS/IDSA 2019 của bản ghi 199 (90 ngày) tôi đọc trực tiếp từ văn bản ATS (Câu hỏi 1 và 2, mục 2c). Dù vậy, bản ghi 199 nên được người kiểm lại.
- **Ràng buộc đã giữ:**
  - Không dùng nhãn thuốc (FDA PI/DailyMed/EMA SmPC; D41(1), D43). Vì thế ngưỡng ClCr của peramivir (p032-470), vốn chỉ có trong nhãn, không có bản ghi.
  - Không dùng nguồn ESC/ESH.
  - Mỗi lựa chọn thuốc là một mục `drugs` có đủ key_drugs. `text` của mỗi mục không chứa "hoặc".
  - `note` của mỗi bản ghi ghi atom_id đầy đủ. Tôi đã kiểm bằng regex rằng mọi atom_id đều thuộc tệp đầu vào.
  - Không sửa `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`. Không commit.
- **Tệp đã ghi:**
  - `data/interim/foreign_parts/resp_infection.jsonl`: nối thêm 47 dòng, F-resp_infection-168 → 214. 167 dòng cũ giữ nguyên từng byte. Xuống dòng CRLF như tệp cũ. sha256 sau ghi: `3f01706e…a2694b`.
  - `data/interim/foreign_sources/resp_infection.jsonl`: nối thêm 6 dòng; 20 dòng cũ giữ nguyên.
  - Báo cáo này.
- **Tệp tạm:** `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_u__resp_infection/`. Gồm bản sao hai tệp trước khi sửa, `build.py` (dựng và kiểm bản ghi), `chunk1/2/4/5.py`, `rd.py` (đọc trang bản đệm).
- **Tự kiểm:** `python -m vnsoc.match.foreign_store --only resp_infection` → 214 bản ghi, **0 bị loại**. Ngoài cổng kho, `build.py` còn kiểm chặt hơn cho mọi bản ghi PDF: mỗi số, mỗi tên thuốc và một cụm từ khóa phải nằm trên đúng trang PDF ghi ở `locator`. Kết quả đạt 39/39 (8 bản ghi còn lại là HTML/XML). Bản ghi HTML/XML (ATS/IDSA 2019, IDSA/ATS 2007, HAP/VAP 2016, UKHSA cúm), tôi đối chiếu bằng cách đọc đoạn văn bản tương ứng.
- **Đầu ra công cụ:** không có dòng nào tự xưng là nhắc hệ thống hay chỉ thị mới. Một kết quả WebSearch có kèm dòng yêu cầu liệt kê nguồn; đó là định dạng của công cụ, không phải chỉ thị dự án. Bản PDF bên thứ ba (spice.unc.edu) do kết quả đó gợi ý **không** được dùng.

## 1. Số liệu

- **Câu hỏi đã xét:** 100/100. Không còn câu nào "chưa xét".
- **Câu hỏi có ít nhất một bản ghi:** 47. Theo loại: thuốc 24/46, ngưỡng 9/27, đích 0/5, thời gian 14/22.
- **Không tìm được giá trị tương ứng:** 53 câu (mục 3).
- **Bản ghi thêm:** 47.
  - Theo system: WHO_global 28, EU_UK 9, US 9, WHO_WPRO 1.
  - `population_match`: full 7, partial 40.
- **Nguồn mới tải và băm** (sổ nguồn đã ghi):
  - WHO *Oxygen therapy for children* (2016-03-08), sha `08424a0ac4e9…`.
  - WHO *Measles outbreak guide* (2022-07-27), sha `943a1fe798a4…`.
  - IDSA/ATS CAP 2007, PMC7107997, sha `599db115a6cc…`. Trước đây trang này là trang chống bot. Tôi tải lại bằng `--refresh`, nên mục chỉ mục của URL này nay trỏ sang sha mới.
  - IDSA/ATS HAP/VAP 2016, PMC4981759, sha `2b4859d91d49…`.
- **Nguồn dùng lại từ bộ đệm:** WHO Pocket book 2013 (`e17581cf0829`), WHO sởi 2020/2004, WPRO 2013, ACIP 2013, ATS/IDSA 2019, BTS 2009, IDSA cúm 2018, UKHSA cúm, WHO cúm 2024.

## 2. Bản ghi thêm theo đoạn

### Đoạn 1 — first_line/drugs (46 câu): 24 bản ghi (168–191), trả lời 24 câu

### Đoạn 2 — threshold/num (27 câu): 11 bản ghi (192–201, 214), trả lời 9 câu

### Đoạn 3 — target/num (5 câu): 0 bản ghi

### Đoạn 4 — duration/num (22 câu): 12 bản ghi (202–213), trả lời 14 câu

| # | system | match | nguồn | vị trí (rút gọn) | giá trị (mỗi mục một lựa chọn) | câu hỏi (atom_id bỏ tiền tố A-) |
|---|---|---|---|---|---|---|
| 168 | WHO_global | full | WHO sởi 2020 | Mục 5.5, Croup/upper airway obstruction (tr. PDF 26, in 18) | adrenaline | 1019_2025-030 |
| 169 | WHO_global | partial | WHO Pocket book 2013 | Mục 6.4.1 (tr. PDF 200) → 6.7.2 Acute otitis media (tr. PDF 207) | amoxicillin | 1019_2025-099 |
| 170 | WHO_global | partial | WHO sởi 2004 | Phần 4, slide 25 Ear problems (tr. PDF 37, in 33) | co-trimoxazole / ampicillin | 1019_2025-099 |
| 171 | WHO_global | full | WHO sởi 2020 | Mục 5.4, Bảng 5.3 Eye care (tr. PDF 20, in 12) | tetracycline | 1019_2025-100 |
| 172 | WHO_global | partial | WHO sởi 2004 | Phần 4, slide 27 Eye problems (tr. PDF 40, in 36) | tetracycline | 1019_2025-103 |
| 173 | WHO_global | partial | WHO Pocket book 2013 | Mục 6.4.1, Mouth ulcers (tr. PDF 201, in 177) | benzylpenicillin + metronidazole | 1019_2025-104 |
| 174 | WHO_global | partial | WHO Pocket book 2013 | Mục 8.4.4 (tr. PDF 270); mục 10.1 (tr. PDF 321) | nystatin | 1019_2025-105 |
| 175 | WHO_global | partial | WHO Pocket book 2013 | Mục 6.4.1 (tr. PDF 200) → 4.2.1 Severe pneumonia (tr. PDF 106) | ampicillin + gentamicin / benzylpenicillin + gentamicin | 1019_2025-109 |
| 176 | WHO_global | partial | WHO sởi 2004 | Phần 4, slide 23 Outpatient pneumonia (tr. PDF 35, in 31) | ampicillin / amoxicillin / co-trimoxazole | 1019_2025-109 |
| 177 | WHO_global | partial | WHO sởi 2020 | Mục 5.5, kháng sinh viêm phổi nặng trẻ em (tr. PDF 24, in 16) | cloxacillin + gentamicin | 1019_2025-110 |
| 178 | WHO_global | partial | WHO sởi 2020 | Mục 5.5, gợi ý IDSA nêu trong WHO (tr. PDF 24, in 16) | vancomycin / clindamycin | 1019_2025-111 |
| 179 | WHO_global | partial | WHO sởi 2020 | Mục 5.5 (tr. PDF 24, in 16) | cefotaxime / ceftriaxone | 1019_2025-112 |
| 180 | WHO_global | full | WHO sởi 2020 | Mục 5.5, phác đồ A và B (tr. PDF 21–22) | oral-rehydration-salts | 1019_2025-142 |
| 181 | WHO_global | partial | WHO Pocket book 2013 | Mục 6.4.1 (tr. PDF 201) → Chart 9 (tr. PDF 39) | diazepam | 1019_2025-117 |
| 182 | EU_UK | partial | BTS 2009 | Mục 8.19, Bảng 6 (tr. PDF 46, in iii40) | clarithromycin | 2147_2026-p032-012, p032-172 |
| 183 | US | partial | ATS/IDSA 2019 | Câu hỏi 11; Bảng 4, chú thích § (first_version 2007) | vancomycin / linezolid | 2147_2026-p032-019 |
| 184 | US | partial | ATS/IDSA 2019 | Câu hỏi 11; Bảng 4, chú thích ‖ | piperacillin-tazobactam / cefepime / ceftazidime / imipenem / meropenem / aztreonam | 2147_2026-p032-020 |
| 185 | US | partial | IDSA/ATS 2007 | Khuyến cáo 21 (PMC7107997) | ciprofloxacin / levofloxacin | 2147_2026-p032-021 |
| 186 | EU_UK | partial | BTS 2009 | Mục 8.12 (tr. PDF 44); khuyến cáo 103 (tr. PDF 11) | amoxicillin-clavulanate | 2147_2026-p032-037 |
| 187 | EU_UK | full | BTS 2009 | Khuyến cáo 104 (tr. PDF 11); mục 8.15 (tr. PDF 45) | amoxicillin-clavulanate | 2147_2026-p032-061, p032-071 |
| 188 | EU_UK | partial | BTS 2009 | Mục 8.15 (tr. PDF 45) | clarithromycin | 2147_2026-p032-100 |
| 189 | EU_UK | partial | BTS 2009 | Khuyến cáo 105 (tr. PDF 11); mục 8.15 (tr. PDF 45) | levofloxacin | 2147_2026-p032-122 |
| 190 | EU_UK | partial | BTS 2009 | Mục 8.19, Bảng 6 (tr. PDF 46) | amoxicillin / amoxicillin-clavulanate | 2147_2026-p032-188 |
| 191 | US | partial | ATS/IDSA 2019 | Câu hỏi 8, Bảng 3 (first_version 2007) | levofloxacin / moxifloxacin | 2147_2026-p032-192 |
| 192 | WHO_WPRO | partial | WPRO sởi 2013 | Mục 5.2.5 (tr. PDF 48, in 40) | ≤ 28 day | 1019_2025-001 |
| 193 | WHO_global | partial | WHO Pocket book 2013 | Mục 6.4.1 → 4.2.1, Oxygen therapy (tr. PDF 106) | < 90 % | 1019_2025-031 |
| 194 | WHO_global | partial | WHO oxy trẻ em 2016 | Mục 4.2.2, khuyến cáo 3 (tr. PDF 40, in 32) | ≤ 90 % | 1019_2025-031 |
| 195 | US | partial | ACIP 2013 | PEP with Immune Globulin (tr. PDF 26, in 24) | ≥ 1 times | 1019_2025-067 |
| 196 | WHO_global | full | WHO oxy trẻ em 2016 | Mục 4.2 Nasal prongs (tr. PDF 32, in 24) | ≤ 1 L/min (sơ sinh) | 1019_2025-071 |
| 197 | WHO_global | partial | WHO oxy trẻ em 2016 | Mục 4.2 Nasal prongs (tr. PDF 32, in 24) | ≤ 2 L/min (nhũ nhi) | 1019_2025-072 |
| 198 | WHO_global | partial | WHO oxy trẻ em 2016 | Mục 4.2 Nasal prongs (tr. PDF 32, in 24) | ≤ 4 L/min (mẫu giáo) / ≤ 6 L/min (đi học) | 1019_2025-073 |
| 199 | US | full | ATS/IDSA 2019 | Câu hỏi 1 và 2, mục 2c | ≤ 90 day | 2147_2026-p001-004 |
| 200 | EU_UK | full | BTS 2009 | Mục 8.14, Box 4 (tr. PDF 46) | < 100 /min | 2147_2026-p032-026 |
| 201 | US | partial | IDSA/ATS HAP/VAP 2016 | Mục X, khuyến cáo 4 (VAP) | > 10 % | 2147_2026-p032-327 |
| 214 | WHO_global | partial | WHO sởi 2022 | Mục 3.3 (tr. PDF 22, in 12) | ≤ 28 day | 1019_2025-001 |
| 202 | WHO_global | partial | WHO Pocket book 2013 | Mục 6.4.2 Follow-up (tr. PDF 202) | 2 day | 1019_2025-022 |
| 203 | WHO_global | partial | WHO Pocket book 2013 | Mục 6.4.1 Mouth ulcers (tr. PDF 201) | 5 day | 1019_2025-027 |
| 204 | WHO_global | partial | WHO Pocket book 2013 | Mục 8.4.4 (tr. PDF 270); 10.1 (tr. PDF 321) | 7 day | 1019_2025-028 |
| 205 | WHO_global | partial | WHO sởi 2020 | Mục 5.5 (tr. PDF 24) | 48 h | 1019_2025-032 |
| 206 | WHO_global | partial | WHO sởi 2020 | Mục 5.5 Assessment (tr. PDF 21) | ≤ 8 h | 1019_2025-082, -083 |
| 207 | WHO_global | partial | WHO sởi 2020 | Mục 5.5 Assessment (tr. PDF 21) | ≤ 1 h | 1019_2025-084, -085 |
| 208 | US | partial | IDSA cúm 2018 | Dosing and Duration, Pediatrics (tr. 23) | 5 day | 1840_2025-072, -076 |
| 209 | EU_UK | partial | UKHSA cúm 2026 | Bảng 1a (treatment course) | 5 day | 1840_2025-072, -076 |
| 210 | WHO_global | partial | WHO cúm 2024 | Bảng 8.1 (tr. PDF 102, in 79) | 5 day | 1840_2025-072, -076 |
| 211 | WHO_global | partial | WHO cúm 2024 | Bảng 9.7 (tr. PDF 157, in 134) | 10 day | 1840_2025-097, -098, -099, -100 |
| 212 | EU_UK | partial | UKHSA cúm 2026 | Bảng 6a (prophylaxis course) | 10 day | 1840_2025-097, -098, -099, -100 |
| 213 | US | partial | IDSA cúm 2018 | Khuyến cáo 45 (tr. 7) | 7 day | 1840_2025-097, -098, -099, -100 |

Lý do `partial` được ghi trong `note` của từng bản ghi. Các lý do thường gặp:
- quần thể trẻ em, trong khi mẩu không giới hạn tuổi;
- phác đồ chung (không riêng sởi) mà mục sởi của WHO dẫn sang;
- tác nhân đã xác định, trong khi mẩu hỏi tác nhân nghi ngờ;
- ATS/IDSA xếp nguy cơ theo yếu tố riêng, không theo thang PES;
- mốc tuổi thai hoặc nhóm tuổi khác;
- khoảng cân nặng không có cận dưới.

## 3. Không tạo bản ghi (atom_id · nguồn đã xem · lý do)

**Thuốc (22):**
- A-1019_2025-102 · WHO sởi 2020, WHO sởi 2004, Pocket book 2013 · Không nguồn nào nêu kháng sinh toàn thân cho loét giác mạc. WHO 2004 chỉ nêu tetracyclin tra mắt kèm vitamin A (đã ghi ở bản ghi 172 cho câu 103).
- A-1019_2025-113, -114, -115 · WHO sởi 2020 (tr. PDF 24), Pocket book 2013 · WHO chỉ nói cần nghĩ tới tác nhân bệnh viện đa kháng (Pseudomonas, MRSA) và dùng kháng sinh phù hợp, không nêu thuốc. Không có gì về Acinetobacter hay bước đổi sau vancomycin.
- A-2147_2026-p032-033 (penicilin G TM → uống) · BTS 2009 khuyến cáo 105 · BTS chỉ nói cho phác đồ benzylpenicilin + levofloxacin (uống levofloxacin ± amoxicilin). Phác đồ này khác phác đồ penicilin G đơn trị mà câu hỏi hỏi, nên tôi không ghi.
- A-2147_2026-p032-041, -045, -051, -056, -081, -088, -095, -106, -112, -117, -127, -130, -135, -140, -145, -150 (chuyển TM → uống từ ampicilin, ampicilin/sulbactam, cloxacilin, cefazolin, ceftazidim, cefepim, azithromycin, gentamicin, tobramycin, ciprofloxacin, moxifloxacin, vancomycin, linezolid, clindamycin, metronidazol, SMX/TMP):
  - Nguồn đã xem: ATS/IDSA 2019, IDSA/ATS 2007 (khuyến cáo 30–31 chỉ nêu tiêu chuẩn chuyển), BTS 2009 (khuyến cáo 103–105, mục 8.15), ERS 2023, WHO AWaRe 2022 (chỉ nói "step down", không có bảng theo thuốc).
  - Lý do: không nguồn nào có bảng tương đương TM → uống theo từng thuốc. Khuyến cáo 104 của BTS ("cephalosporin tiêm → co-amoxiclav") viết trong bối cảnh cefuroxim/cefotaxim/ceftriaxon, nên tôi không áp cho cefazolin, ceftazidim hay cefepim. NICE NG250 bị chặn.
- A-2147_2026-p032-203 · ATS/IDSA 2019, IDSA/ATS 2007, BTS 2009 · ATS liệt kê ceftarolin trong các β-lactam nội trú nhưng không gắn với PRSP hay MRSA. Với CA-MRSA, IDSA/ATS 2007 khuyến cáo thêm vancomycin/linezolid, không phải một cephalosporin.

**Ngưỡng (18):**
- A-1019_2025-021 · WHO sởi 2020/2004, Pocket book · WHO chỉ dùng paracetamol (≥ 39 °C ở Pocket book), không nêu ngưỡng cho ibuprofen.
- A-1019_2025-034 · WHO sởi 2020/2022 · WHO không khuyến cáo IVIG điều trị sởi; không có ngưỡng PaO2/FiO2.
- A-1019_2025-038, -081 · WHO sởi 2020, Pocket book · Không có ngưỡng Glasgow để đặt nội khí quản. Pocket book dùng AVPU; WHO 2020 chỉ nói hội chẩn ICU.
- A-1019_2025-047 · WHO sởi 2020, Pocket book · Không có hướng dẫn NaCl 3% hay tốc độ tăng natri.
- A-2147_2026-p001-053 · ATS/IDSA 2019, BTS 2009 · Không có mức sốt để lấy máu cấy.
- A-2147_2026-p001-057 · ATS/IDSA 2019 (procalcitonin chỉ dùng cho quyết định bắt đầu kháng sinh), ERS 2023, AWaRe · Không có % giảm procalcitonin để ngừng kháng sinh.
- A-2147_2026-p001-100 · BTS 2009 (chỉ ghi "seroconversion", mẫu kép cách 7–10 ngày), ATS/IDSA 2019, IDSA/ATS 2007 · Không có hệ số tăng hiệu giá.
- A-2147_2026-p032-025, -027, -028, -029, -030 · BTS 2009, IDSA/ATS 2007, ATS/IDSA 2019:
  - Box 4 của BTS chỉ ghi định tính: hết sốt > 24 giờ, hết thở nhanh, hết tụt huyết áp, không thiếu oxy. Chỉ nhịp tim có số (bản ghi 200).
  - Khuyến cáo 72 của BTS (37,8 °C, 24/phút, 90 mmHg, 90%) là tiêu chuẩn **ra viện**, khác câu hỏi.
  - Bảng 10 của IDSA/ATS 2007 (tiêu chuẩn ổn định) là ảnh, không có trong văn bản đã băm, nên không kiểm được bằng mã.
- A-2147_2026-p032-166, -167 · BTS 2009 (khuyến cáo 100: nhiệt độ bình thường trong 24 giờ), IDSA/ATS 2007 (Bảng 10 là ảnh) · Không có "số lần hết sốt cách nhau 8 giờ".
- A-2147_2026-p032-470 · IDSA cúm 2018 (Bảng 8 không chỉnh liều theo thận cho peramivir), WHO cúm 2024/2022, UKHSA · Ngưỡng ClCr của peramivir chỉ có trong nhãn thuốc, bị loại theo D41(1).
- A-2147_2026-p063-364 · Không có hướng dẫn điều trị (ngoài nhãn thuốc) cho ngưỡng QTc khi dùng macrolid cùng saquinavir/ritonavir.
- A-5642_2015-p030-198 · WHO cúm 2024/2022, IDSA 2018, UKHSA · Các nguồn cúm không nêu ngưỡng nhiệt độ để dùng paracetamol.

**Đích (5):**
- A-1019_2025-039, -040, -046 · WHO sởi 2020, Pocket book · Không có đích PaO2, PaCO2 hay natri cho phù não do viêm não sởi.
- A-1019_2025-079 · WHO sởi 2020 (đích SpO2 khi thở oxy đã có ở F-138), WHO oxy trẻ em 2016 (mục CPAP không nêu đích SpO2) · Không có đích riêng khi thở NCPAP.
- A-1840_2025-003 · WHO cúm 2024/2022, IDSA 2018, UKHSA · Không có ngưỡng SpO2 trong tiêu chí phân độ cúm nặng.

**Thời gian (8):**
- A-1019_2025-002 · WPRO 2013, WHO sởi 2022 (mục 3.3), UKHSA sởi v8 · WHO 2022 chỉ nói: nếu mẫu lấy trong 3 ngày đầu phát ban mà âm tính thì lấy mẫu thứ hai. Không nêu khoảng cách giữa hai lần.
- A-1019_2025-033 · WHO sởi 2020 · Không có mốc đánh giá lại cho viêm phổi bệnh viện đa kháng.
- A-1019_2025-043, -044, -049 · WHO sởi 2020, Pocket book · Không có NaCl 3% hay mannitol cho phù não.
- A-1019_2025-052, -053 · WHO sởi 2020/2022 · WHO không khuyến cáo IVIG điều trị. IVIG trong UKHSA v8 và ACIP 2013 là dự phòng sau phơi nhiễm, khác câu hỏi.
- A-1019_2025-078 · WHO sởi 2020, WHO oxy trẻ em 2016 · Không có khoảng cách tăng áp lực hay FiO2 khi thở NCPAP.

## 4. Nguồn bị chặn hoặc không mở được (người dùng lấy tay nếu cần)

- **PIDS/IDSA viêm phổi trẻ em 2011** (Bradley et al., CID 2011;53:e25–e76; doi 10.1093/cid/cir531). Sổ nguồn ghi `blocked`.
  - E-utilities PMC7107838 chỉ trả siêu dữ liệu; Europe PMC fullTextXML lỗi 500; OUP chặn tự động.
  - Nguồn này cần cho các câu kháng sinh viêm phổi trẻ em: 1019_2025-110, -111, -112, -113.
  - Bản PDF trên spice.unc.edu không phải nguồn chính thức nên không dùng.
- **Vẫn bị chặn như sổ cũ:**
  - CDC Clinical Overview of Measles và CDC Influenza Antiviral Summary: 403 với UA của dự án. Kiểm toán trước ghi rằng UA ngắn thì vào được. Tôi **không** đổi UA, vì đó là quyết định của người điều phối.
  - NICE NG250.
  - ATS CAP 2025.
- **Mở lại được:** IDSA/ATS 2007 (PMC7107997). Trang PMC trả 200 với UA dự án, nên tôi tải lại bằng `--refresh`. Sổ nguồn có thêm dòng `fetched` mới; dòng `blocked` cũ vẫn giữ.

## 5. Cần người kiểm (do tôi tự phán đoán)

1. **178 (system):**
   - Vancomycin/clindamycin là đề xuất của IDSA cho trẻ > 3 tháng, được **WHO 2020 trích lại**.
   - Tôi ghi `WHO_global` vì tài liệu nguồn là của WHO. Nếu muốn quy cho `US` thì cần lấy bản PIDS/IDSA 2011 (mục 4).
   - Câu hỏi 111 nói MRSA, còn nguồn nói "S. aureus cộng đồng" chung.
2. **177:** WHO bảo **đổi sang** cloxacilin + gentamicin sau 48 giờ không cải thiện. Câu hỏi 110 hỏi kháng sinh **thêm** khi thất bại thở oxy gọng kính. Tôi ghi `partial`.
3. **186, 188, 189 (BTS 2009):** suy từ đoạn lý giải, không phải từ khuyến cáo riêng.
   - 186: co-amoxiclav cho phép chuyển TM → uống mà không đổi nhóm.
   - 188: clarithromycin uống dung nạp tốt hơn erythromycin.
   - 189: levofloxacin uống, nằm trong phác đồ benzylpenicilin + levofloxacin.
   - BTS 2009 là ấn bản cũ (NICE đã thay phần lớn).
4. **182, 190 (BTS Bảng 6):** dùng cho tác nhân **đã xác định**, trong khi câu hỏi nói "nghi ngờ" hoặc "chưa loại trừ". Bản ghi 182 trả lời chung cho 2 câu (p032-012 và p032-172).
5. **192, 214 (≤ 28 ngày):** đây là cửa sổ lấy mẫu đạt chuẩn cho giám sát, tức một cận trên. Nếu câu hỏi của Bộ Y tế hỏi mốc sớm nhất thì hai giá trị bổ sung cho nhau, không mâu thuẫn. Bước xét cặp cần xem lại.
6. **206, 207:** WHO nói "ít nhất mỗi 8 giờ / mỗi giờ" (ghi `cmp` "<="). WHO không chia giai đoạn (6 giờ đầu, giờ đầu, 24 giờ) như các câu 082–085.
7. **195 (ACIP):** điều kiện là "≥ 1 mũi lúc ≥ 12 tháng tuổi, trừ người suy giảm miễn dịch nặng". Câu hỏi nói về trẻ không truyền IVIG trong 1 tháng gần đây.
8. **191:** ATS còn nêu gemifloxacin. Thuốc này không có trong bảng thuốc của `configs/grading.yaml`, nên tôi không đưa vào mục và chỉ ghi trong note. Tương tự, gentian violet (Pocket book, loét miệng/tưa miệng) không có trong bảng nên không được ghi làm giá trị.
9. **199:** xem dòng thứ ba ở đầu báo cáo (đã thấy giá trị Bộ Y tế ngoài ý muốn).
10. **7 bản ghi `full`:** 168, 171, 180, 187, 196, 199, 200. Bản ghi 196 là hướng dẫn oxy chung cho trẻ, không riêng sởi. Tôi xếp `full` vì câu hỏi (lưu lượng gọng mũi không làm ẩm ở sơ sinh) không phụ thuộc bệnh nền.

## 6. Ghi chú kỹ thuật cho người điều phối

- `sources.block_hashes()` không nhận ra trang chống bot của PMC ("Checking your browser before accessing pmc.ncbi.nlm.nih.gov", 131 ký tự). Bộ đệm có hai trang như vậy: `dbd167cc0340…` (URL PMC7107997 cũ) và `e64ece1fc34e…` (PMC6769232). Hiện chưa có bản ghi nào trỏ vào hai sha này. Tuy vậy, cổng kho chỉ không bắt lỗi chúng vì trong trang không có số liệu nào.
- Cổng kho kiểm toàn văn, không theo trang (S1 của kiểm toán trước vẫn còn). Vì vậy ở lượt này tôi kiểm thêm theo trang bằng `build.py`. Riêng BTS viết "co-amoxiclav" chứ không viết "clavulanate" trên trang, nên `build.py` chấp nhận "co-amoxiclav" thay cho token đó.
