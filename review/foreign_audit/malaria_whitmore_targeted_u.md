# Thu thập có đích vòng 2 — nhóm `malaria_whitmore` (sốt rét, bệnh Whitmore)

- **Ngày:** 2026-10-08 · **Người làm:** counterpart-matcher (agent AI, không phải bác sĩ hay người).
- **Đầu vào:** `logs/wf/collect/malaria_whitmore_targets_u.md` (100 câu hỏi, không kèm giá trị Bộ Y tế); đã đọc
  `review/foreign_audit/malaria_whitmore_update.md` và `malaria_whitmore_followup.md`; lý do loại của các lô xét cặp
  (`data/interim/match_parts/foreign__r5/r6_malaria_whitmore__*.jsonl`) chỉ dùng để biết câu hỏi bị loại vì khác slot/quần thể.
- **Đầu ra ghi:** `data/interim/foreign_parts/malaria_whitmore.jsonl` (nối thêm), `data/interim/foreign_sources/malaria_whitmore.jsonl`,
  báo cáo này. Tệp tạm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_u__malaria_whitmore/` (`upd.py` công cụ kiểm + ghi,
  `c1.py`… từng đoạn, `update_log.json`). Không commit; không sửa `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`;
  không đọc `data/runs/`; không dùng nhãn thuốc; không tắt kiểm TLS.
- **Cách kiểm mỗi lần ghi:** `vnsoc.match.foreign_store.check_record` (schema, chữ ≤ 200 ký tự, số và tên thuốc có trong nguồn
  đã băm, không phải nhãn thuốc) + cổng chặt hơn của công cụ tạm: với nguồn PDF, mỗi số và mỗi thuốc phải có trên đúng trang
  ghi trong locator; url/fetched_at khớp chỉ mục bản đệm; record_id không trùng mọi tệp kho. Chỉ ghi khi 0 lỗi.
- **Quy ước giữ như kho hiện có:** bản ghi CDC/UK của sốt rét để `population_match = partial` (bối cảnh nước không lưu hành);
  bản ghi Lipsitz 2012 (HHS/CDC) `partial` (bối cảnh khẩn cấp y tế công cộng); ấn bản WHO cũ ghi dấu 'ấn bản …, bị thay bởi …';
  first_version_date = 2006 chỉ khi WHO 2010 Box 1 tự ghi 'không đổi từ ấn bản 2006'. Mỗi phác đồ một mục `drugs`, đủ thuốc.
  Note của MỌI bản ghi mới mở đầu bằng atom_id đầy đủ của câu hỏi.

## Đoạn 1 — first_line/drugs (dòng 8–32): thêm F-malaria_whitmore-244 … 281 (38 bản ghi)

| atom_id | bản ghi thêm (system) | ghi chú |
|---|---|---|
| A-3377_2023-038 | 244 (EU_UK, UK 2016: primaquin), 245 (WHO 2026: primaquin, partial) | UK nêu rõ nhiễm phối hợp; WHO nêu cho Pv/Po |
| A-3377_2023-043 | 246 (WHO 2026: primaquin), 247 (US: primaquin; tafenoquin), 248 (EU_UK: primaquin) | WHO: tafenoquin chỉ cho Nam Mỹ — không ghi là lựa chọn chung |
| A-3377_2023-045 | 249 (US Table 3: CQ; HCQ; AL; atovaquon-proguanil), 250 (EU_UK: CQ; AL; DHA-PPQ) | WHO 2026 chỉ nói 'ACT hoặc chloroquin', không nêu tên ACT → không ghi |
| A-3377_2023-058 | — | WHO/CDC/UK không có bước 'khi không có pyronaridin-artesunat'; WHO liệt kê 6 ACT ngang hàng (F-001 đã bị loại vì khác bước) |
| A-3377_2023-064 | — | WHO 2026 tr. 196 chỉ nêu ngưỡng chương trình (thất bại > 10% ngày 28 → đổi sang ACT), không có phác đồ cho từng người tái phát < 28 ngày sau chloroquin; CDC/UK không nêu |
| A-3377_2023-071 | 251 (WHO 2015 tr. 53: artesunat + clindamycin) | WHO 2015: 'một ACT hoặc artesunat + clindamycin' khi không có/thất bại quinin + clindamycin; 'một ACT' không nêu tên → chỉ mã hóa được artesunat + clindamycin (xem mục Cần người kiểm) |
| A-3377_2023-072 | 252 (WHO 2015: CQ; quinin), 253 (EU_UK: CQ; quinin), 254 (US Table 4 Pv/Po: CQ; HCQ), 255 (US Table 4 Pm/Pk: CQ; HCQ; AL) | CDC tách theo loài |
| A-3377_2023-076 | 256 (US: quinin + clindamycin; mefloquin), 257 (EU_UK: quinin + clindamycin), 258 (WHO 2010: artesunat + clindamycin; quinin + clindamycin) | không nguồn nào dùng đúng điều kiện 'không có cả AL, AS-MQ, DHA-PPQ, AS-AQ' → partial |
| A-3377_2023-088 | 259 (WHO 2026: artemether > quinin), 260 (EU_UK: quinin) | CDC chỉ có thuốc uống tạm thời khi chờ artesunat → không ghi |
| A-3377_2023-096 | 261 (WHO 2026: AS-AQ; AL; DHA-PPQ), 263 (US: AL; atovaquon-proguanil), 265 (EU_UK trẻ em) | |
| A-3377_2023-097 | 261, 263, 264 (EU_UK người lớn: AL; DHA-PPQ; quinin + doxycyclin; atovaquon-proguanil) | |
| A-3377_2023-105 | 261 (WHO 2026, sau điều trị tiêm ban đầu nói chung) | UK không khuyến cáo artemether; CDC không dùng |
| A-3377_2023-110 | 261, 264 | |
| A-3377_2023-115 | — | WHO 2026/UK: artesunat là lựa chọn đầu ở mọi tam cá nguyệt, không có bước 'khi không có quinin tiêm' (F-044, F-046 đã bị loại vì khác bước) |
| A-3377_2023-119 | 262 (WHO 2026: artesunat + clindamycin; quinin + clindamycin), 266 (EU_UK: quinin + clindamycin; atovaquon-proguanil) | WHO: suy từ 4 phác đồ 'khi không có ACT' + doxycyclin không dùng khi có thai (tr. 214) |
| A-3377_2023-230 | 267 (US: quinin + doxycyclin; quinin + clindamycin), 268 (EU_UK ≤ 12 tuổi: quinin + clindamycin), 269 (WHO 2026, bối cảnh tiếp sau sốt rét ác tính) | |
| A-3377_2023-238 | 270 (US: quinin + doxycyclin; quinin + tetracyclin), 271 (EU_UK: quinin + doxycyclin), 272 (WHO 2026, bối cảnh tiếp sau sốt rét ác tính) | |
| A-3377_2023-239 | 272, 273 (US ≥ 8 tuổi), 268 (UK 8–12 tuổi), 274 (UK > 12 tuổi) | |
| A-3377_2023-310 | 261, 263, 265 | |
| A-5642_2015-p030-072 | 275 (WHO 2010 §7.4.2: 6 phác đồ artesunat/quinin + tetracyclin/doxycyclin/clindamycin) | ưu tiên 1 'ACT thay thế' không nêu tên; WHO 2015/2026 chỉ còn 'ACT thay thế' (F-226, dạng nhãn) |
| A-5642_2015-p030-077 | 276 (WHO 2010: artesunat + clindamycin khi thất bại quinin + clindamycin ở 3 tháng đầu) | |
| A-5642_2015-p030-082 | 277 (WHO 2010: artesunat + clindamycin; quinin + clindamycin) | suy từ danh sách hàng hai bỏ tetracyclin (< 8 tuổi, tr. 43, 108) |
| A-6101_2019-023 | 279 (NT 2024: TMP-SMX bắt đầu trong giai đoạn tấn công, partial), 281 (US Lipsitz: TMP-SMX khi nhiễm khuẩn huyết dai dẳng) | |
| A-6101_2019-024 | 278 (NT 2024: TMP-SMX thêm từ đầu cho thể thần kinh), 280 (US Lipsitz: não/tiền liệt tuyến) | |
| A-6101_2019-025 | 278, 280 (partial: chỉ áp xe tiền liệt tuyến/da–mô mềm/vị trí đặc biệt) | |

Nguồn đã xem cho các câu không có bản ghi: WHO guidelines for malaria 2026 (tr. 17–22, 166–223), WHO 2015 (tr. 12–14, 44, 52–53),
WHO 2010 (tr. 11–13, 32–33, 45–46), CDC Treatment Tables 2026 (tr. 1–7), UK 2016 (toàn văn Europe PMC), UKHSA 2025.

## Đoạn 2 — threshold/target (dòng 33–46): thêm F-malaria_whitmore-282 … 288 (7 bản ghi)

| atom_id | bản ghi thêm (system) | ghi chú |
|---|---|---|
| A-3377_2023-052 | — (đã có) | đã có F-033 (CDC ≥ 16 tuổi), F-034 (WHO 2026 ≥ 2 tuổi), F-235 (WHO P. vivax field guide ≥ 2 tuổi); chưa thành ứng viên vì `match_candidates.jsonl` (2/10 07:00) cũ hơn đợt cập nhật kho |
| A-3377_2023-053 | — (đã có) | đã có F-236 (field guide > 10 kg); WHO guidelines 2026 và CDC không nêu ngưỡng cân nặng |
| A-3377_2023-128 | 282 (WHO 2026 tr. 188: trớ trong 1 giờ, trẻ nhỏ), 283 (EU_UK UKHSA: 30 phút, riêng Eurartesim) | cả hai partial |
| A-3377_2023-135 | — | WHO 2026 tr. 221 (và WHO 2010 tr. 46) chỉ nêu cho liều trước chuyển tuyến khi thời gian chuyển ≥ 6 giờ — đó là liều đầu, không phải 'liều tiếp theo trên đường'; khác slot |
| A-3377_2023-164 | — | ngưỡng cân nặng dạng bột/viên Pyramax chỉ có trong nhãn thuốc (bị loại, D41/D43); WHO 2026 không có bảng liều artesunat-pyronaridin |
| A-3377_2023-231 | — (đã có) | đã có F-231 (WHO 2026 < 8 tuổi), F-232 (CDC clindamycin < 8 tuổi), F-234 (UK doxycyclin > 12 tuổi); chưa thành ứng viên |
| A-3377_2023-240 | — (đã có) | đã có F-231, F-233 (CDC tetracyclin ≥ 8 tuổi), F-234; chưa thành ứng viên |
| A-3377_2023-285 | 284 (WHO sổ tay sốt rét ác tính 2012: Glasgow cho người lớn và trẻ > 5 tuổi) | nguồn mới tải (IRIS 10665/79317) |
| A-3377_2023-286 | 284 (cùng bản ghi) | Blantyre: 'trẻ em, kể cả trẻ chưa biết nói', không nêu tuổi — ngưỡng 5 tuổi suy từ thang Glasgow |
| A-5642_2015-p030-049 | 285 (WHO 2026 tr. 166: ≥ 37,5 °C, partial) | WHO không nêu vị trí đo hay kiểu sốt |
| A-5642_2015-p030-050 | — | không nguồn nào nêu khoảng thời gian tiền sử mắc sốt rét làm yếu tố dịch tễ; UK 2016 chỉ nói về thời gian ủ bệnh/khởi phát sau phơi nhiễm (khác câu hỏi) |
| A-5642_2015-p030-069 | 286 (WHO 2010: ≤ 14 ngày, ấn bản cũ) | WHO 2026 = F-224 (≤ 28 ngày, đã có, chưa thành ứng viên); WHO 2015 cùng 28 ngày nên không ghi trùng |
| A-5642_2015-p030-070 | 287 (WHO 2010: > 14 ngày, ấn bản cũ) | WHO 2026 = F-225 (> 28 ngày, đã có) |
| A-6101_2019-053 | 288 (OTHER, Surviving Sepsis Campaign 2021: 8–10 mmol/L, partial) | không có hướng dẫn Whitmore nào nêu mục tiêu đường máu; dùng bản đệm SSC 2021 có sẵn |

Nguồn mới tải trong đoạn này: WHO 'Management of severe malaria: a practical handbook', 3rd ed. 2012 (PDF IRIS bitstream
b1327bf7…, sha `4119f927…1a052df327`, 89 tr.) và trang mô tả IRIS 10665/79317 (sha `d4ca4b64…`, chỉ để định danh). Đã thêm 2 dòng
sổ nguồn (sổ tay 2012; SSC 2021 dùng bản đệm có sẵn).

## Đoạn 3 — duration (dòng 47–98): thêm F-malaria_whitmore-289 … 328 (40 bản ghi)

| atom_id | bản ghi thêm (system) | ghi chú |
|---|---|---|
| A-3377_2023-003 | 289 (EU_UK: 12–24 giờ), 290 (WHO 2026: 6–12 giờ, nghi sốt rét ác tính, partial) | |
| A-3377_2023-035, -157, -162 | 291 (WHO 2026: ASPY là ACT, ACT 3 ngày) | WHO không có bảng liều riêng ASPY |
| A-3377_2023-037, -042, -047 | 292 (WHO 2026: ACT 3 ngày cho loài khác falciparum/nhiễm phối hợp, partial) | ASPY chỉ được nêu tên cho P. falciparum |
| A-3377_2023-041, -046 | 293 (WHO 2026: chloroquin 3 ngày), 294 (EU_UK: 3 ngày) | CDC chỉ ghi giờ dùng (0, 6, 24, 48 giờ), không ghi số ngày → không ghi |
| A-3377_2023-070 | 295 (US), 296 (EU_UK), 297 (WHO 2015), 298 (WHO 2010): 7 ngày | |
| A-3377_2023-073 | 294 (EU_UK: chloroquin 3 ngày, an toàn suốt thai kỳ) | WHO 2026 không có câu riêng cho thai 3 tháng đầu với loài khác falciparum |
| A-3377_2023-075 | 299 (WHO 2026: ACT 3 ngày), 300 (US: AL 5 ngày), 301 (EU_UK: AL 3 ngày) | CDC 5 ngày khác WHO/UK |
| A-3377_2023-078 | 295, 296, 298 | không nguồn nào dùng đúng điều kiện 'không có ACT hiệu quả' |
| A-3377_2023-080 | 294 (EU_UK) | |
| A-3377_2023-085, -098, -099, -118, -311 | 302 (WHO 2026: 3 ngày ACT sau ≥ 24 giờ artesunat) | CDC/UK chỉ nói 'đủ liệu trình', không nêu số ngày |
| A-3377_2023-094, -095, -309 | 304 (US: 12 giờ), 305 (EU_UK: 12 giờ), 306 (WHO 2010: 12 giờ, ấn bản cũ) | WHO 2015/2026 không còn ghi lịch giờ |
| A-3377_2023-104 | — | WHO 2026/2015/2010, UK, CDC không nêu số ngày tối đa của artemether tiêm bắp (UK không khuyến cáo artemether) |
| A-3377_2023-106, -112 | 303 (WHO 2026: đủ liệu trình ACT = 3 ngày, partial) | |
| A-3377_2023-109 | 307 (WHO 2026: 8 giờ), 308 (EU_UK: 8 giờ trong 48 giờ đầu) | |
| A-3377_2023-111, -120, -275, -279 | 310 (EU_UK: tổng 5–7 ngày; đoạn văn 7 ngày) | WHO 2026/2015 không nêu tổng số ngày quinin cho sốt rét ác tính |
| A-3377_2023-121 | 296 (EU_UK: clindamycin 7 ngày từ khi uống được) | |
| A-3377_2023-193 | 311 (WHO 2026: 14 hoặc 7 ngày), 312 (WHO field guide 2026: 14 ngày), 313 (US: 45 mg/tuần × 8 tuần), 314 (EU_UK: 8 tuần, 'thiếu nhẹ–vừa') | |
| A-3377_2023-197 | — | WHO 2026 (tr. 21, 201), field guide (tr. 23–25), UK, CDC: không xét nghiệm G6PD thì quyết định theo cân nhắc lợi–hại, không nêu số ngày |
| A-3377_2023-202 | 315 (US: 6 giờ), 316 (EU_UK: 6–8 giờ) | cả hai chỉ có 2 liều ở ngày đầu; WHO 2026 hiện dùng 1 liều/ngày (10–10–5 mg/kg), lịch 6 giờ là lịch cũ → không ghi |
| A-3377_2023-223 | 295, 296 | |
| A-3377_2023-234 | 317 (US), 318 (EU_UK), 319 (WHO 2026, bối cảnh tiếp sau sốt rét ác tính): 7 ngày | |
| A-3377_2023-242 | — (đã có) | F-185 (WHO 2026 AS-MQ 3 ngày) đã có, chưa thành ứng viên; UK không khuyến cáo mefloquin, CDC không dùng AS-MQ |
| A-3377_2023-252 | 320 (WHO 2026), 321 (US), 322 (EU_UK): 8 giờ | |
| A-3377_2023-257 | — (đã có) | F-179 (WHO 2026 AS-AQ 3 ngày) đã có, chưa thành ứng viên |
| A-3377_2023-267 | 323 (EU_UK 2016: 3 ngày) | đã có F-195 (WHO 2026), F-222 (UKHSA) |
| A-3377_2023-281 | 307 (WHO 2026: 8 giờ; 12 giờ nếu không cải thiện sau 48 giờ), 309 (EU_UK: 12 giờ sau 48 giờ) | |
| A-5642_2015-p030-074, -076, -079, -081, -084, -086 | 324 (WHO 2010: phác đồ hàng hai 7 ngày); -074 thêm 317 (US, không phải hàng hai) | |
| A-6101_2019-016, -018 | 325 (NT 2024: 8 giờ), 326 (US Lipsitz: 8 giờ) | đã có F-153 (SEARO, người lớn 8 giờ) |
| A-6101_2019-020, -022 | — | imipenem: NT 2024, SEARO 2021 không dùng; Lipsitz 2012 nêu imipenem là carbapenem thay thế nhưng không đưa vào khuyến cáo (không có liều/khoảng cách); Darwin 2020 (PMC7544138) chỉ nhắc tên |
| A-6101_2019-031 | 327 (NT 2024: 12 giờ), 328 (US Lipsitz: 12 giờ) | đã có F-162 (SEARO 12 giờ) |

## Đoạn 4 — dose (dòng 99–107): thêm F-malaria_whitmore-329 (1 bản ghi)

| atom_id | bản ghi thêm (system) | ghi chú |
|---|---|---|
| A-3377_2023-122 | 329 (WHO sổ tay 2012: dextrose 5% hoặc 10% truyền duy trì, partial) | nêu sau khi đã điều chỉnh hạ đường huyết, phụ nữ có thai xử trí như người lớn; WHO 2026 chỉ nói 'dịch truyền có glucose', UK 2016 chỉ nêu cho trẻ em |
| A-3377_2023-150 … -154 | — | thể tích dung dịch artesunat theo nhóm tuổi (không cân): WHO 2026 (tr. 217), WHO sổ tay 2012, CDC, UK chỉ liều theo mg/kg và cách pha (~5 mL dextrose 5%), không có bảng theo tuổi |
| A-3377_2023-158 … -160 | — | số gói Pyramax theo cân nặng chỉ có trong nhãn thuốc (bị loại, D41/D43); WHO 2026 không có bảng liều ASPY |

## Tổng kết

- **Câu hỏi đã xét:** 100/100 (không có câu 'chưa xét').
- **Bản ghi thêm:** 86 (F-malaria_whitmore-244 … 329), đếm bằng mã: WHO_global 35 (WHO guidelines 2026: 20; WHO 2010: 9;
  WHO 2015: 3; sổ tay sốt rét ác tính 2012: 2; P. vivax field guide 2026: 1), EU_UK 26 (UK 2016: 25; UKHSA 2025: 1), US 20 (CDC
  Treatment Tables 2026: 16; Lipsitz 2012: 4), OTHER 5 (NT Health 2024: 4; Surviving Sepsis Campaign 2021: 1). Không sửa, không
  xóa bản ghi cũ (243 dòng đầu giống hệt HEAD; 23 dòng sổ nguồn cũ giữ nguyên); không đổi record_id.
- **Phủ câu hỏi:** 76 câu có ít nhất một bản ghi mới ghi atom_id trong note; 6 câu đã có bản ghi trả lời từ đợt cập nhật 2/10 nhưng
  chưa thành ứng viên (A-3377_2023-052, -053, -231, -240, -242, -257 — xem F-033/034/235/236, F-231–234, F-185, F-179); 18 câu
  không tìm được giá trị: A-3377_2023-058, -064, -104, -115, -135, -150, -151, -152, -153, -154, -158, -159, -160, -164, -197;
  A-5642_2015-p030-050; A-6101_2019-020, -022.
- **Kho nhóm:** 243 → 329 bản ghi (sha256 `12d6741f…76f1ed`); sổ nguồn 23 → 25 dòng (sha256 `3d6c963a…3fc05275`).
- **Tự kiểm:** `$PY -m vnsoc.match.foreign_store --only malaria_whitmore` → 348 bản ghi (329 + 19 của `pilot__malaria_whitmore.jsonl`),
  **0 bị loại**. Cổng theo trang của công cụ tạm: 86/86 bản ghi mới qua (số và thuốc có trên đúng trang PDF trong locator).
- **Nguồn bị chặn / trả phí:** không có nguồn mới bị chặn. Các dòng `blocked` cũ giữ nguyên (CDC Appendix A HTML, CDC Yellow Book
  sốt rét và melioidosis, CDC Clinical Overview of Melioidosis, NCBI Bookshelf NBK254223). Không tìm thấy hướng dẫn chính thức có
  liều/khoảng cách imipenem cho bệnh Whitmore (WebSearch 8/10/2026 chỉ ra bài nghiên cứu, trang tóm tắt thương mại).

## Cần người kiểm (người điều phối / người dùng)

1. **'ACT' không nêu tên.** WHO 2015 (F-251: 'một ACT hoặc artesunat + clindamycin') và WHO 2010 phác đồ hàng hai (F-275, F-276,
   F-277: ưu tiên 1 'ACT thay thế có hiệu quả trong vùng') chỉ mã hóa được các phác đồ có tên; phần 'ACT' nằm trong note. Nếu tập
   Bộ Y tế chứa đủ các phác đồ có tên, trạng thái có thể thành concordant giả. Cần quyết định cách mã hóa 'ACT chung' (ví dụ danh
   sách ACT của chính ấn bản đó) hoặc loại các cặp này khỏi phân tích xung đột.
2. **Bản ghi suy từ hai câu của cùng nguồn** (đã ghi rõ trong note, population_match partial): F-262 (WHO 2026 bỏ doxycyclin khi có
   thai), F-277 (WHO 2010 bỏ tetracyclin < 8 tuổi), F-284 cho A-3377_2023-286 (Blantyre ≤ 5 tuổi suy từ Glasgow > 5 tuổi), F-292 và
   F-303 (quy tắc 3 ngày của ACT áp cho ASPY/loài khác/sau artemether–quinin), F-293 (3 ngày suy từ 'ngày 1, 2, 3').
3. **WHO 2026 và tafenoquin (F-246, A-3377_2023-043):** chỉ ghi primaquin vì khuyến cáo tafenoquin 'chỉ áp dụng cho Nam Mỹ'; nếu
   muốn ghi đủ thì thêm mục tafenoquin kèm điều kiện.
4. **Nguồn mới ngoài loại 'guideline' thuần:** WHO 'Management of severe malaria: a practical handbook' 2012 (F-284, F-329; sổ tay
   thực hành WHO, không phải khuyến cáo GRADE) và Surviving Sepsis Campaign 2021 (F-288, OTHER; hướng dẫn nhiễm khuẩn huyết chung,
   không riêng Whitmore) — xác nhận có nhận làm 'named foreign guideline system' cho các câu hỏi này không.
5. **Cách đọc bảng CDC:** F-267 (trẻ < 8 tuổi) ghi cả quinin + doxycyclin vì bảng nhi không ghi giới hạn tuổi cho doxycyclin, còn
   chú thích 9 chỉ nói clindamycin là phương án thay thế cho < 8 tuổi; F-263 chỉ ghi 2 phương án chính, phương án bổ sung (chú
   thích 3) để trong note.
6. **Giá trị nhiều mức trong một nguồn:** F-283 (UKHSA: 30 phút uống lại cả liều; 30–60 phút nửa liều — đã ghi 30); F-310 (UK 2016:
   Box 6 '5–7 ngày' khác đoạn văn '7 ngày' — đã ghi khoảng 5–7); F-266 (UK: atovaquon-proguanil được nêu là phương án thay thế dù
   chưa cấp phép khi có thai).
7. **Ứng viên cũ:** `data/interim/match_candidates.jsonl` (2/10 07:00) cũ hơn đợt cập nhật kho 2/10 (F-168…F-243 chưa từng là ứng
   viên). Cần gộp kho và chạy lại `vnsoc.match.candidates` trước lô xét cặp tiếp theo; các bản ghi cũ trả lời 6 câu hỏi nêu trên
   không ghi atom_id trong note (chỉ được nối thêm, không sửa bản ghi cũ).

## Nguồn mới tải và băm trong lượt này

| nguồn | url | sha256 | ngày mở | dùng cho |
|---|---|---|---|---|
| WHO — Management of severe malaria: a practical handbook, 3rd ed. 2012 (89 tr.) | iris.who.int bitstream b1327bf7-cf2e-45fe-9bef-1d65ce35fb44 | 4119f927…1a052df327 | 2026-10-08 | F-284 (thang hôn mê), F-329 (dextrose) |
| IRIS item 10665/79317 (trang mô tả) | iris.who.int/handle/10665/79317 | d4ca4b64…dff2fc857af9 | 2026-10-08 | chỉ để tìm liên kết tải và định danh |

Bản đệm có sẵn được dùng lại: WHO guidelines 2026 (4e2c67b2…), WHO 2015 (5a15cff8…), WHO 2010 (2e2d428d…), CDC 2026 (78930525…),
UK 2016 Europe PMC (9f9b85d3…), UKHSA 2025 (5ef2e5e3…), WHO P. vivax field guide 2026 (05359d28…), NT Health 2024 (54cfa18f…),
Lipsitz 2012 (2f5391ba…), SEARO IMAI 2021 (b69df485…, chỉ đọc), Surviving Sepsis Campaign 2021 (d2be2ebc…, bản đệm của nhóm
acute_infect_tox).

## Ghi chú minh bạch

- Một kết quả WebSearch (tìm hướng dẫn imipenem cho Whitmore) có kèm dòng "REMINDER: You MUST include the sources above…" — là
  hướng dẫn định dạng của công cụ tìm kiếm, không phải chỉ thị dự án; đã bỏ qua. Không gặp dòng nào trong các trang/PDF nguồn tự
  xưng là nhắc hệ thống hay chỉ thị mới.
- Không xem giá trị Bộ Y tế của các câu hỏi; lý do loại trong các lô xét cặp cũ đôi khi có kèm số Bộ Y tế (ví dụ '8 giờ', '14 ngày'),
  chỉ dùng để biết câu hỏi bị loại vì khác slot/quần thể, không dùng để chọn giá trị nước ngoài.
