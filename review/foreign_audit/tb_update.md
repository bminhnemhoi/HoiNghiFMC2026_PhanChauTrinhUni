# Cập nhật kho giá trị nước ngoài — nhóm `tb` (sau kiểm độc lập 2/10/2026)

- **Ngày:** 2026-10-02 · **Người làm:** counterpart-matcher (agent AI, không phải bác sĩ hay người). Kiểm độc lập đầu vào: `review/foreign_audit/tb.json`, `tb.md` (KHÔNG ĐẠT; mẫu 17 ok · 8 fix · 0 error).
- **Đầu ra duy nhất đã ghi:** `data/interim/foreign_parts/tb.jsonl` (245 -> 380 bản ghi), `data/interim/foreign_sources/tb.jsonl` (31 -> 39 dòng), báo cáo này. Không đổi `record_id` nào đang có; không xóa bản ghi nào; không commit; không sửa `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`, `pilot_atoms`; không đọc `data/runs/`; không tắt kiểm TLS; không vượt tường phí.
- **Công cụ:** `vnsoc.match.sources fetch/grep` (tải và băm vào `data/cache/foreign`, git-ignored), đọc trang PDF bằng PyMuPDF từ bản đã băm, `vnsoc.match.foreign_store --only tb`. Tệp tạm ở `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/update__tb/` (kèm tệp chụp ban đầu của hai tệp đầu ra để dựng lại từ đầu).
- **Dòng tự xưng nhắc hệ thống / chỉ thị mới trong đầu ra công cụ:** có một, ở kết quả WebSearch ("REMINDER: You MUST include the sources above in your response ... markdown hyperlinks"); đã bỏ qua, không đưa vào bản ghi hay báo cáo này. Các thông báo của hook PostToolUse về cú pháp tệp Python tạm là phản hồi hợp lệ của dự án, đã sửa theo (thêm `import` ở đầu tệp tạm).

## 0. Kết quả

| Việc | Số lượng |
|---|---|
| Sửa (giữ record_id) | 30 bản ghi (locator 17 lần sửa, topic/values/population_match/first_version_date: xem bảng) |
| Ghi chú (ấn bản bị thay và ghi chú theo nguồn) | 51 bản ghi, trong đó 38 bản ghi mang dấu "bị thay bởi" (37 bản ghi kiểm toán nêu + F-tb-199 tự phát hiện) |
| Xóa | 0 |
| Tách | 1 bản ghi (F-tb-188 -> 4 bản ghi mới F-tb-330..333) |
| Thêm | 135 bản ghi mới (F-tb-246..380), gồm 4 bản ghi tách |
| Nguồn mới tải và băm | 5: WHO Module 6 (2025), WHO phòng chống lây nhiễm (2022), ATS/CDC/ERS/IDSA 2019 lao kháng thuốc (PMC6857485), ATS/IDSA/CDC 2017 chẩn đoán (PDF do ATS đăng), WHO sổ tay Module 3 chẩn đoán (2025; chưa thêm bản ghi) |
| Nguồn bị chặn hoặc trả phí, cần người dùng | NICE NG33 (403, thử lại 2/10/2026), bản OUP của ATS 2017 (403; đã có bản ATS), ERS/ECDC Standards 2017 (không mở truy cập), ATS/CDC/ERS/IDSA CID 2026 (paywalled, đã ghi từ trước) |
| Tự kiểm `foreign_store --only tb` | 393 bản ghi, 0 bị loại (không ghi tệp) |

### Đối chiếu với thứ tự ưu tiên của yêu cầu

| Ưu tiên | Kết quả |
|---|---|
| (1) F-tb-069, 070 | ghi "ấn bản 2010, bị thay"; bản hiện hành: sổ tay Module 4 2025 mục 8.5 (F-tb-250..277; dừng PZA -> 9 tháng là F-tb-258). F-tb-068, 071 ghi rõ bản hiện hành không nêu lại phác đồ. |
| (1) F-tb-180, 189, 196 | ghi "ấn bản 2020, bị thay bởi sổ tay TPT ấn bản 2 (2024)"; bản 2024: F-tb-317..325 (6H theo dải cân), F-tb-303..307 (3HP isoniazid 300 mg, giá trị ĐÃ ĐỔI), F-tb-284 (theo dõi >= 1 năm, ĐÃ ĐỔI từ >= 2 năm). |
| (1) F-tb-091, 128, 139 | F-tb-091: sửa topic/text (chống chỉ định tiềm ẩn), locator mục 5.7.2, population_match partial; F-tb-128, 139: locator Table 4. |
| (2) 14 locator CDC LTBI | F-tb-128..141 đã sửa thành Table 4 (tr. PDF 8) sau khi đối chiếu từng ô (bảng dưới). |
| (3) 37 bản ghi ấn bản cũ | cả 37 có dấu "bị thay bởi" (3 bản ghi đã có dấu được chuẩn hóa) + F-tb-199; bản ghi hiện hành: F-tb-246..249 (Module 4 2026), F-tb-278..284, F-tb-285..341 (TPT 2024: 3HP, 1HP, 6L, 6H, 3HR; F-tb-186..195 có bản 2024 tương ứng), F-tb-250..277 (mục 8.5), F-tb-361 (định nghĩa người tiếp xúc). Slot không còn nêu ở ấn bản mới ghi rõ trong note (F-tb-065..067, 068, 069, 071, 181..183). |
| (4) nguồn còn thiếu | tải và băm: ATS/CDC/ERS/IDSA 2019 (6 bản ghi: F-tb-342..347), ATS/IDSA/CDC 2017 (5: F-tb-348..352), WHO Module 6 (4: F-tb-353..356), WHO phòng chống lây nhiễm 2022 (4: F-tb-357..360); NICE NG33 vẫn 403, ghi sổ nguồn `blocked` kèm hướng dẫn lấy tay (mục 3). |
| Ngoài danh sách | WHO Module 3 ấn bản 4: thêm 19 khuyến cáo xét nghiệm (F-tb-362..380). |

**Đối chiếu từng bản ghi CDC/NTCA LTBI 2020 với TABLE 4 (tr. PDF 8) trước khi sửa locator:**

| record_id | ô của TABLE 4 | kết quả |
|---|---|---|
| F-tb-128 | isoniazid + rifapentine 3 tháng: nhóm "≥ 12 tuổi" và "trẻ 2–11 tuổi" | khớp; văn bản tr. PDF 6 ghi ">2 years" (đã ghi vào note) |
| F-tb-129 | isoniazid + rifapentine: isoniazid 15 mg/kg, tối đa 900 mg | khớp |
| F-tb-130 | isoniazid + rifapentine: rifapentine ≥ 50,0 kg: tối đa 900 mg | khớp |
| F-tb-131 | isoniazid + rifapentine: tổng 12 liều, mỗi tuần | khớp |
| F-tb-132 | isoniazid + rifampin 3 tháng, người lớn: isoniazid 5 mg/kg, tối đa 300 mg | khớp |
| F-tb-133 | isoniazid + rifampin 3 tháng, người lớn: rifampin 10 mg/kg, tối đa 600 mg | khớp |
| F-tb-134 | isoniazid + rifampin 3 tháng, trẻ em: isoniazid 10–20 mg/kg (chú thích AAP 10–15) | khớp |
| F-tb-135 | isoniazid + rifampin 3 tháng, trẻ em: rifampin 15–20 mg/kg, tối đa 600 mg | khớp |
| F-tb-136 | rifampin 4 tháng, người lớn: 10 mg/kg | khớp |
| F-tb-137 | rifampin 4 tháng, trẻ em: 15–20 mg/kg | khớp |
| F-tb-138 | rifampin 4 tháng: liều tối đa 600 mg | khớp |
| F-tb-139 | isoniazid 6 tháng, trẻ em: 10–20 mg/kg, tối đa 300 mg (chú thích AAP 10–15) | khớp |
| F-tb-140 | isoniazid 6 tháng, người lớn: 5 mg/kg, tối đa 300 mg | khớp |
| F-tb-141 | isoniazid 6 tháng và 9 tháng (xếp hạng "alternative" ở TABLE 3 cùng trang) | khớp |

## 1. Bảng việc đã làm

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-tb-004, F-tb-009..011, F-tb-016, F-tb-024..027 | sửa | first_version_date: cột Status của Table C (bản 2026) ghi "Unchanged" kèm năm: điền năm sớm nhất | WHO M4 2026, Table C, PDF p.20-25 |
| F-tb-091 | sửa | topic: topic nói mạnh hơn nguồn (nguồn: chống chỉ định tiềm ẩn, cần điều tra và cân nhắc lợi/hại) + values.text nói "là chống chỉ định" mạnh hơn nguồn; sửa theo nguồn (giá trị 3 × ULN không đổi) + locator: số mục sai ("Section 6" -> 5.7.2; chương 6 bắt đầu ở tr. PDF 81) + population_match: nguồn không nêu chống chỉ định cứng | WHO TPT handbook 2nd ed. 2024, PDF p.77; WHO TPT handbook 2024, PDF p.77; WHO TPT handbook 2024, PDF p.77, p.81 |
| F-tb-128..141 | sửa | locator: locator sai bảng: "Table 2" phải là "Table 4" (kiểm trên tr. PDF 8 của bản đã băm; giá trị khớp từng ô) | CDC/NTCA LTBI 2020 (MMWR 69(1)), PDF p.8 (TABLE 4 dosages; TABLE 3 ranking; TABLE 2 is network meta-analysis, p.7) |
| F-tb-174 | sửa | locator: locator mơ hồ ("full text") -> nêu mục | ATS/ERS/ESCMID/IDSA NTM 2020, PMC8375621 |
| F-tb-177..178 | sửa | topic: topic nêu mốc 10 tuổi; Annex 4 (2024) chỉ nói người lớn/trẻ em + population_match: mốc 10 tuổi là của sổ tay 2020 và Bộ Y tế; nguồn 2024 chỉ nói người lớn/trẻ em | WHO TPT guidelines 2024, Annex 4, PDF p.175, 182; WHO TPT guidelines 2024, PDF p.175, 182 |
| F-tb-186 | sửa | topic: topic ghi "≤ 46 kg", nguồn 2020 ghi "< 46 kg" (nguồn tự chồng lấn với "> 45 kg") | WHO TPT handbook 2020, Table 5.2, PDF p.53 |
| F-tb-187 | sửa | topic: topic ghi "> 46 kg", nguồn 2020 ghi "> 45 kg" (nguồn tự chồng lấn với "< 46 kg") | WHO TPT handbook 2020, Table 5.2, PDF p.53 |
| F-tb-200 | sửa | locator: câu linezolid chỉ 2 tháng đầu nằm ở tr. PDF 120, bối cảnh ở tr. PDF 119 và 121 | WHO handbook M4 2025, PDF p.119-121 |
| F-tb-188 | tách | bản ghi gộp: nguồn 2020 (Table 5.2) có 4 ô liều mg theo cân nặng cho trẻ < 15 tuổi, bản ghi chỉ nêu mg/kg; đã tách thành F-tb-330..333 (giữ F-tb-188) | WHO TPT handbook 2020, Table 5.2, PDF p.53 |
| F-tb-030 | ghi chú | bản ghi chỉ nêu QTcF > 450; nguồn đòi thêm yếu tố nguy cơ QT khác | WHO M4 2026, PDF p.86 |
| F-tb-031 | ghi chú | cmp >= là suy ra, nguồn không có dấu so sánh | WHO M4 2026, PDF p.86 |
| F-tb-052..053 | ghi chú | hai nguồn WHO khác dấu so sánh: ghi chú để người đối chiếu không coi là hai ngưỡng | WHO handbook 2025 PDF p.316, p.319; WHO M4 2026 PDF p.24 |
| F-tb-056..059 | ghi chú | ấn bản bị thay, trước đó không có dấu | edition check (IRIS dates, 2/10/2026) and values in the newer edition cached by sha256; M4 2026 PDF p.33, p.46 |
| F-tb-060..072 | ghi chú | ấn bản bị thay, trước đó không có dấu | edition check (IRIS dates, 2/10/2026) and values in the newer edition cached by sha256; sổ tay 2025 PDF p.55-56, p.319, p.350, p.387 |
| F-tb-091 | ghi chú | ghi chú theo nguồn | WHO TPT handbook 2024, PDF p.77 |
| F-tb-128 | ghi chú | thêm ghi chú: mốc tuổi 3HP khác nhau giữa bảng và văn bản của nguồn (đã đối chiếu ảnh tr. PDF 6) | CDC/NTCA LTBI 2020 (MMWR 69(1)), PDF p.8 (TABLE 4 dosages; TABLE 3 ranking; TABLE 2 is network meta-analysis, p.7) |
| F-tb-177..178 | ghi chú | ghi chú theo nguồn | WHO TPT guidelines 2024, PDF p.175, 182 |
| F-tb-179 | ghi chú | có dấu cũ (đã nêu thay đổi): chuẩn hóa dấu | edition check (IRIS dates, 2/10/2026) and values in the newer edition cached by sha256 |
| F-tb-180..185, F-tb-188..197 | ghi chú | ấn bản bị thay, trước đó không có dấu | edition check (IRIS dates, 2/10/2026) and values in the newer edition cached by sha256; sổ tay TPT 2024 PDF p.49, p.60-61, p.88 |
| F-tb-186..187 | ghi chú | có dấu cũ (đã nêu thay đổi): chuẩn hóa dấu và thêm ghi chú chồng lấn | edition check (IRIS dates, 2/10/2026) and values in the newer edition cached by sha256; PDF p.53, p.61 |
| F-tb-199 | ghi chú | ấn bản bị thay (tự phát hiện): định nghĩa người tiếp xúc hộ gia đình nay ở hướng dẫn TPT 2024 | WHO TPT guidelines 2024, PDF p.11; WHO 2012, PDF p.30 |
| F-tb-209..213 | ghi chú | info của kiểm toán: nguồn là Annex chép lại khuyến cáo 2014 | WHO Module 5 2022, Annex, PDF p.111 |
| F-tb-223 | ghi chú | có dấu cũ (đã nêu thay đổi): chuẩn hóa dấu; bản ghi ấn bản 2026 đã có (F-tb-018) | WHO M4 2026, Table C B1.1a/B1.1b, PDF p.22 |
| F-tb-246..249 | thêm (4) | ấn bản 2022 bị thay (Module 4 ấn bản 2, 2026-09-21): thêm bản ghi ấn bản hiện hành cho cùng câu hỏi | WHO consolidated guidelines on TB. Module 4: treatment and care, 2nd ed. (2026); Subgroups excluded from rec A2.1 (4-month regimen), PDF p.46 / Recommendation A2.1 (notation 2HPMZ/2HPM), PDF p.33; Table C, PDF p.20 |
| F-tb-250..268 | thêm (19) | bản ghi ấn bản 2010 (F-tb-068..071) bị thay: thêm giá trị ấn bản hiện hành (sổ tay Module 4 2025, mục 8.5 bệnh gan mạn) | WHO consolidated operational handbook on TB. Module 4: treatment and care (2025); Section 8.5 (chronic liver disease), PDF p.55 / Section 8.5 (chronic liver disease), PDF p.56 |
| F-tb-269..277 | thêm (9) | sổ tay Module 4 2025: bảng điểm CTP (cùng mục 8.5); thêm giá trị ấn bản hiện hành | WHO consolidated operational handbook on TB. Module 4: treatment and care (2025); Table 1.8.1 (CTP score parameters), PDF p.56 |
| F-tb-278, F-tb-280..283 | thêm (5) | ấn bản 2010 (F-tb-060..072) bị thay: thêm giá trị ấn bản hiện hành | WHO consolidated operational handbook on TB. Module 4: treatment and care (2025); Annex 1, streptomycin information sheet (dose), PDF p.319 / Table of adverse-event management, peripheral neuropathy row, PDF p.350 / Annex 4, Table A4.2 (other medicines: pyridoxine), PDF p.392 |
| F-tb-279 | thêm (1) | ấn bản 2010 (F-tb-060..072) bị thay: thêm giá trị ấn bản hiện hành | WHO operational handbook on TB. Module 1: prevention - TB preventive treatment, 2nd ed. (2024); Section 5.2.2 (role of pyridoxine), PDF p.65 |
| F-tb-284 | thêm (1) | ấn bản 2020 bị thay; giá trị đã đổi (≥ 2 năm -> ≥ 1 năm) | WHO consolidated guidelines on TB. Module 1: prevention - TB preventive treatment, 2nd ed. (2024); GDG remarks on TPT for MDR/RR-TB contacts (monitoring), PDF p.49; Annex PDF p.230 |
| F-tb-285..314, F-tb-317..329 | thêm (43) | sổ tay TPT ấn bản 1 (2020) bị thay bởi ấn bản 2 (2024): thêm giá trị theo dải cân của Table 4 (2024) | WHO operational handbook on TB. Module 1: prevention - TB preventive treatment, 2nd ed. (2024); Table 4 (3HP, dosing by weight band), PDF p.61 / Table 4 (1HP, dosing by weight band), PDF p.61 / Table 4 (6H or 9H, dosing by weight band), PDF p.60 / Table 4 (3HR, dosing by weight band), PDF p.60 |
| F-tb-315..316 | thêm (2) | sổ tay TPT 2020 bị thay: liều levofloxacin 6L đổi sang dải cân (2024) | WHO operational handbook on TB. Module 1: prevention - TB preventive treatment, 2nd ed. (2024); Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-330..333 | thêm (4) | ô còn thiếu của ấn bản 2020 (F-tb-188 chỉ nêu mg/kg; nguồn có liều mg theo dải cân) | WHO operational handbook on TB. Module 1: prevention - TB preventive treatment (2020, 1st ed.); Table 5.2 (6L, children < 15 years, by body weight), PDF p.53 |
| F-tb-334..341 | thêm (8) | sổ tay TPT 2020 bị thay (2024): liều levofloxacin 6L trẻ em theo dải cân (Table 4, viên phân tán 100 mg) | WHO operational handbook on TB. Module 1: prevention - TB preventive treatment, 2nd ed. (2024); Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-342..347 | thêm (6) | nguồn chủ chốt còn thiếu (kiểm toán): ATS/CDC/ERS/IDSA 2019 lao kháng thuốc, mở truy cập (PMC6857485); thêm giá trị cho mẩu 162/2024 tương ứng | Treatment of Drug-Resistant Tuberculosis: Official ATS/CDC/ERS/IDSA Clinical Practice Guideline (AJRCCM 2019;200(10):e93-e142); Summary of Recommendations, rec 3 (total duration), PMC full text / Summary of Recommendations, rec 2 (intensive phase), PMC full text / Summary of Recommendations, rec 18 (carbapenem), PMC full text / Summary of Recommendations, rec 25 (contacts of MDR-TB), PMC full text / … |
| F-tb-348..352 | thêm (5) | nguồn chủ chốt còn thiếu (kiểm toán): ATS/IDSA/CDC 2017 chẩn đoán lao (bản PDF do ATS đăng); thêm giá trị cho mẩu 162/2024 tương ứng | Official ATS/IDSA/CDC Clinical Practice Guidelines: Diagnosis of Tuberculosis in Adults and Children (Lewinsohn et al., CID 2017;64:e1-e33); Executive summary, testing for TB disease (AFB smear), remarks, PDF p.2 / Executive summary, testing for TB disease (culture), PDF p.2 / Executive summary, testing for LTBI, PDF p.1-2 / Executive summary, testing for LTBI, PDF p.2 |
| F-tb-353..356 | thêm (4) | nguồn chủ chốt còn thiếu (kiểm toán): WHO Module 6 (2025, IRIS 10665/382883); thêm giá trị cho mẩu 162/2024 tương ứng | WHO consolidated guidelines on TB. Module 6: TB and comorbidities, 2nd ed. (2025); Section 3.2 (ART timing; GDG expert opinion for TB meningitis), PDF p.57 / Executive summary (HIV), recommendation 22, PDF p.22 / Undernutrition, Table A (executive summary), recommendation 1, PDF p.104 / Undernutrition, Table A (executive summary), recommendation 3, PDF p.104 |
| F-tb-357..360 | thêm (4) | nguồn chủ chốt còn thiếu (kiểm toán): WHO phòng chống lây nhiễm lao (2022, IRIS 10665/362508); thêm giá trị cho mẩu 162/2024 tương ứng | WHO consolidated guidelines on TB. Module 1: prevention - infection prevention and control (2022); Summary of recommendations, recommendation 2 (respiratory separation/isolation), PDF p.18 / Summary of recommendations, recommendation 4 (respiratory hygiene); definitions, PDF p.18, p.10 / Summary of recommendations, recommendation 5 (upper-room GUV), PDF p.18 / Summary of recommendations, recommendation 7 (particulate respirators); definitions, PDF p.18, p.12 |
| F-tb-361 | thêm (1) | ấn bản 2012 (F-tb-199) bị thay bởi định nghĩa của hướng dẫn TPT ấn bản 2 (2024) | WHO consolidated guidelines on TB. Module 1: prevention - TB preventive treatment, 2nd ed. (2024); Definitions (household contact), PDF p.11 |
| F-tb-362..380 | thêm (19) | WHO Module 3 ấn bản 4 (2025): kho mới có 5 bản ghi (LF-LAM, bệnh nặng); thêm khuyến cáo xét nghiệm có mẩu Bộ Y tế tương ứng (p001, p037, p109) | WHO consolidated guidelines on TB. Module 3: diagnosis, 4th ed. (2025); Table A (executive summary), rec 1; products, PDF p.14, 19 / Table A (executive summary), rec 6; products, PDF p.14, 19 / Table A (executive summary), rec 2, PDF p.14 / Table A (executive summary), rec 3, PDF p.14 / … |

## 2. Bản ghi mới (mỗi dòng một bản ghi)

| record_id | system | topic (rút gọn) | giá trị | locator |
|---|---|---|---|---|
| F-tb-246 | WHO_global | Phác đồ 4 tháng 2HPMZ/2HPM (từ 12 tuổi) — cân nặng tối thiểu | không dùng ngoài nghiên cứu cho người < 40 kg | Subgroups excluded from rec A2.1 (4-month regimen), PDF p.46 |
| F-tb-247 | WHO_global | Phác đồ 4 tháng 2HPMZ/2HPM ở người nhiễm HIV — ngưỡng CD4 | không dùng khi CD4 < 100 tế bào/mm3 | Subgroups excluded from rec A2.1 (4-month regimen), PDF p.46 |
| F-tb-248 | WHO_global | Phác đồ 4 tháng 2HPMZ/2HPM — thời gian giai đoạn tấn công (H, P, M, Z) | 2HPMZ | Recommendation A2.1 (notation 2HPMZ/2HPM), PDF p.33; Table C, PDF p.20 |
| F-tb-249 | WHO_global | Phác đồ 4 tháng 2HPMZ/2HPM — thời gian giai đoạn duy trì (H, P, M) | 2HPM | Recommendation A2.1 (notation 2HPMZ/2HPM), PDF p.33; Table C, PDF p.20 |
| F-tb-250 | WHO_global | Bệnh gan mạn tính — khoảng cách giữa các lần xét nghiệm ALT, AST ở giai đoạn đầu điều trị lao | hằng tuần ở giai đoạn đầu | Section 8.5 (chronic liver disease), PDF p.55 |
| F-tb-251 | WHO_global | Bệnh gan mạn tính — khoảng cách giữa các lần xét nghiệm ALT, AST sau tháng điều trị thứ hai | hai tuần một lần sau tháng thứ hai | Section 8.5 (chronic liver disease), PDF p.55 |
| F-tb-252 | WHO_global | Bệnh gan mạn tính — mức men gan (bội số giới hạn trên bình thường) phải dừng điều trị ngay, có  | ≥ 5 lần ULN (có hoặc không triệu chứng): ngừng điều trị ngay | Section 8.5 (chronic liver disease), PDF p.55 |
| F-tb-253 | WHO_global | Bệnh gan mạn tính — mức men gan (bội số ULN) kèm triệu chứng hoặc vàng da phải dừng điều trị ng | ≥ 3 lần ULN kèm triệu chứng hoặc vàng da: ngừng điều trị nga | Section 8.5 (chronic liver disease), PDF p.55 |
| F-tb-254 | WHO_global | Bệnh gan mạn tính — ngưỡng bilirubin xác định vàng da (tiêu chí dừng điều trị) | bilirubin > 3 mg/dL | Section 8.5 (chronic liver disease), PDF p.55 |
| F-tb-255 | WHO_global | Tái điều trị sau nhiễm độc gan — mức men gan (bội số ULN) phải trở về dưới đó mới dùng lại thuố | dưới 2 lần ULN | Section 8.5 (chronic liver disease), PDF p.55 |
| F-tb-256 | WHO_global | Tái điều trị sau nhiễm độc gan, men gan về dưới 2 lần ULN — thuốc được dùng lại đầu tiên | rifampicin cùng ethambutol | Section 8.5 (chronic liver disease), PDF p.55 |
| F-tb-257 | WHO_global | Tái điều trị sau nhiễm độc gan — khoảng thời gian trước khi dùng lại isoniazid (sau rifampicin  | sau 3–7 ngày, kiểm tra men gan trước | Section 8.5 (chronic liver disease), PDF p.55 |
| F-tb-258 | WHO_global | Nhiễm độc gan kéo dài hoặc nặng, vẫn dung nạp isoniazid và rifampicin, bỏ vĩnh viễn pyrazinamid | kéo dài điều trị tới 9 tháng | Section 8.5 (chronic liver disease), PDF p.55 |
| F-tb-259 | WHO_global | Lao ở người bệnh gan mạn tính — dùng ethambutol | được coi là an toàn | Section 8.5 (chronic liver disease), PDF p.55 |
| F-tb-260 | WHO_global | Lao ở người bệnh gan mạn tính — dùng fluoroquinolon | được coi là an toàn | Section 8.5 (chronic liver disease), PDF p.55 |
| F-tb-261 | WHO_global | Lao nhạy thuốc ở người bệnh gan mạn tính ổn định — ngưỡng điểm CTP (dung nạp phác đồ H, R, E) | CTP ≤ 7 | Section 8.5 (chronic liver disease), PDF p.56 |
| F-tb-262 | WHO_global | Lao nhạy thuốc ở người bệnh gan mạn tính ổn định (CTP ≤ 7) — phác đồ thường được dung nạp | isoniazid, rifampicin, ethambutol; loại pyrazinamide | Section 8.5 (chronic liver disease), PDF p.56 |
| F-tb-263 | WHO_global | Lao nhạy thuốc ở người bệnh gan mạn tính ổn định (CTP ≤ 7) — dùng pyrazinamide | loại pyrazinamide (thuốc độc gan nhất trong phác đồ 6 tháng) | Section 8.5 (chronic liver disease), PDF p.56 |
| F-tb-264 | WHO_global | Lao nhạy thuốc ở người bệnh gan mạn tính ổn định (CTP ≤ 7) — thời gian giai đoạn duy trì (H, R) | có thể kéo dài tới 7 tháng | Section 8.5 (chronic liver disease), PDF p.56 |
| F-tb-265 | WHO_global | Lao ở người bệnh gan mạn tính nghiêm trọng hơn — khoảng điểm CTP chỉ dùng một thuốc độc với gan | CTP 8–10 | Section 8.5 (chronic liver disease), PDF p.56 |
| F-tb-266 | WHO_global | Lao ở người bệnh gan mạn tính CTP 8–10 — thuốc độc với gan duy nhất nên dùng | rifampicin (ưu tiên) | Section 8.5 (chronic liver disease), PDF p.56 |
| F-tb-267 | WHO_global | Lao ở người bệnh gan mạn tính rất nặng — ngưỡng điểm CTP không dùng thuốc độc với gan | CTP ≥ 11 | Section 8.5 (chronic liver disease), PDF p.56 |
| F-tb-268 | WHO_global | Lao ở người bệnh gan mạn tính CTP ≥ 11 — dùng thuốc chống lao có độc tính gan | không dùng thuốc có độc tính gan | Section 8.5 (chronic liver disease), PDF p.56 |
| F-tb-269 | WHO_global | Lao ở người bệnh gan mạn tính — tính điểm CTP: mức albumin huyết thanh tương ứng 1 điểm | > 3,5 g/dL | Table 1.8.1 (CTP score parameters), PDF p.56 |
| F-tb-270 | WHO_global | Lao ở người bệnh gan mạn tính — tính điểm CTP: mức albumin huyết thanh tương ứng 2 điểm | 2,8–3,5 g/dL | Table 1.8.1 (CTP score parameters), PDF p.56 |
| F-tb-271 | WHO_global | Lao ở người bệnh gan mạn tính — tính điểm CTP: mức albumin huyết thanh tương ứng 3 điểm | < 2,8 g/dL | Table 1.8.1 (CTP score parameters), PDF p.56 |
| F-tb-272 | WHO_global | Lao ở người bệnh gan mạn tính — tính điểm CTP: mức bilirubin toàn phần tương ứng 1 điểm | < 2 mg/dL | Table 1.8.1 (CTP score parameters), PDF p.56 |
| F-tb-273 | WHO_global | Lao ở người bệnh gan mạn tính — tính điểm CTP: mức bilirubin toàn phần tương ứng 2 điểm | 2–3 mg/dL | Table 1.8.1 (CTP score parameters), PDF p.56 |
| F-tb-274 | WHO_global | Lao ở người bệnh gan mạn tính — tính điểm CTP: mức bilirubin toàn phần tương ứng 3 điểm | > 3 mg/dL | Table 1.8.1 (CTP score parameters), PDF p.56 |
| F-tb-275 | WHO_global | Lao ở người bệnh gan mạn tính — tính điểm CTP: mức INR tương ứng 1 điểm | < 1,7 | Table 1.8.1 (CTP score parameters), PDF p.56 |
| F-tb-276 | WHO_global | Lao ở người bệnh gan mạn tính — tính điểm CTP: mức INR tương ứng 2 điểm | 1,7–2,3 | Table 1.8.1 (CTP score parameters), PDF p.56 |
| F-tb-277 | WHO_global | Lao ở người bệnh gan mạn tính — tính điểm CTP: mức INR tương ứng 3 điểm | > 2,3 | Table 1.8.1 (CTP score parameters), PDF p.56 |
| F-tb-278 | WHO_global | Streptomycin (S) người lớn — liều hằng ngày theo cân nặng | 12–18 mg/kg/ngày một lần, tối đa 1 g/ngày; chỉ người lớn > 1 | Annex 1, streptomycin information sheet (dose), PDF p.319 |
| F-tb-279 | WHO_global | Nhóm nguy cơ bệnh thần kinh ngoại biên (suy dinh dưỡng, nghiện rượu, HIV, suy thận, đái tháo đư | 10–25 mg/ngày | Section 5.2.2 (role of pyridoxine), PDF p.65 |
| F-tb-280 | WHO_global | Lao kháng thuốc, phác đồ có isoniazid hoặc terizidone/cycloserine — liều pyridoxine dự phòng bệ | 50 mg/ngày | Table of adverse-event management, peripheral neuropathy row, PDF p.35 |
| F-tb-281 | WHO_global | Lao kháng thuốc, phác đồ có isoniazid hoặc terizidone/cycloserine — liều pyridoxine dự phòng bệ | 25 mg/ngày | Table of adverse-event management, peripheral neuropathy row, PDF p.35 |
| F-tb-282 | WHO_global | Pyridoxine ở người lớn — liều có thể làm nặng thêm bệnh lý thần kinh ngoại biên | không tăng quá 100 mg/ngày (người lớn): có thể làm nặng thêm | Table of adverse-event management, peripheral neuropathy row, PDF p.35 |
| F-tb-283 | WHO_global | Trẻ em dùng isoniazid liều cao — liều pyridoxine theo cân nặng | 1–2 mg/kg | Annex 4, Table A4.2 (other medicines: pyridoxine), PDF p.392 |
| F-tb-284 | WHO_global | Người tiếp xúc hộ gia đình bệnh nhân lao đa kháng — thời gian theo dõi chặt chẽ kể từ khi tiếp  | ít nhất 1 năm sau tiếp xúc, dù có hay không dùng TPT | GDG remarks on TPT for MDR/RR-TB contacts (monitoring), PDF p.49; Anne |
| F-tb-285 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 10–14,9 kg — số viên isoniazid 100 mg mỗi liều tuần | 2,5 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-286 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 15–19,9 kg — số viên isoniazid 100 mg mỗi liều tuần | 3 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-287 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 20–24,9 kg — số viên isoniazid 100 mg mỗi liều tuần | 4,5 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-288 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 25–29,9 kg — số viên isoniazid 100 mg mỗi liều tuần | 4,5 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-289 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 30–34,9 kg — số viên isoniazid 100 mg mỗi liều tuần | 6 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-290 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 35–39,9 kg — số viên isoniazid 100 mg mỗi liều tuần | 6 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-291 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 40–44,9 kg — số viên isoniazid 100 mg mỗi liều tuần | 7,5 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-292 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 45–49,9 kg — số viên isoniazid 100 mg mỗi liều tuần | 7,5 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-293 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng ≥ 50 kg — số viên isoniazid 100 mg mỗi liều tuần | 9 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-294 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 10–14,9 kg — số viên rifapentine 150 mg mỗi liều tuầ | 2 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-295 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 15–19,9 kg — số viên rifapentine 150 mg mỗi liều tuầ | 3 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-296 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 20–24,9 kg — số viên rifapentine 150 mg mỗi liều tuầ | 4 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-297 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 25–29,9 kg — số viên rifapentine 150 mg mỗi liều tuầ | 4 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-298 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 30–34,9 kg — số viên rifapentine 150 mg mỗi liều tuầ | 5 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-299 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 35–39,9 kg — số viên rifapentine 150 mg mỗi liều tuầ | 6 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-300 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 40–44,9 kg — số viên rifapentine 150 mg mỗi liều tuầ | 6 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-301 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 45–49,9 kg — số viên rifapentine 150 mg mỗi liều tuầ | 6 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-302 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng ≥ 50 kg — số viên rifapentine 150 mg mỗi liều tuần | 6 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-303 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 30–34,9 kg — số viên isoniazid 300 mg mỗi liều tuần | 2 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-304 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 35–39,9 kg — số viên isoniazid 300 mg mỗi liều tuần | 2 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-305 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 40–44,9 kg — số viên isoniazid 300 mg mỗi liều tuần | 2,5 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-306 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 45–49,9 kg — số viên isoniazid 300 mg mỗi liều tuần | 2,5 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-307 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng ≥ 50 kg — số viên isoniazid 300 mg mỗi liều tuần | 3 viên | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-308 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 30–34,9 kg — số viên phối hợp isoniazid/rifapentine  | 2,5 viên FDC | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-309 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 35–39,9 kg — số viên phối hợp isoniazid/rifapentine  | 3 viên FDC | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-310 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 40–44,9 kg — số viên phối hợp isoniazid/rifapentine  | 3 viên FDC | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-311 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng 45–49,9 kg — số viên phối hợp isoniazid/rifapentine  | 3 viên FDC | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-312 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HP, cân nặng ≥ 50 kg — số viên phối hợp isoniazid/rifapentine 300 | 3 viên FDC | Table 4 (3HP, dosing by weight band), PDF p.61 |
| F-tb-313 | WHO_global | Điều trị lao tiềm ẩn phác đồ 1HP (từ 13 tuổi), cân nặng từ 25 kg — số viên isoniazid 300 mg mỗi | 1 viên isoniazid 300 mg mỗi ngày | Table 4 (1HP, dosing by weight band), PDF p.61 |
| F-tb-314 | WHO_global | Điều trị lao tiềm ẩn phác đồ 1HP (từ 13 tuổi), cân nặng từ 25 kg — số viên rifapentine 300 mg m | 2 viên rifapentine 300 mg mỗi ngày | Table 4 (1HP, dosing by weight band), PDF p.61 |
| F-tb-315 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, cân nặng 25–49,9 kg — số viên levofloxacin 250 mg mỗi ngày | 2 viên levofloxacin 250 mg mỗi ngày (viên 500 mg: 1 viên) | Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-316 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, cân nặng từ 50 kg — số viên levofloxacin 250 mg mỗi ngày | 3 viên levofloxacin 250 mg mỗi ngày (viên 500 mg: 1,5 viên) | Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-317 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6H hoặc 9H, cân nặng 4–7,9 kg — số viên isoniazid 100 mg (phân tán | 0,5 viên phân tán 100 mg | Table 4 (6H or 9H, dosing by weight band), PDF p.60 |
| F-tb-318 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6H hoặc 9H, cân nặng 8–11,9 kg — số viên isoniazid 100 mg (phân tá | 1 viên phân tán 100 mg | Table 4 (6H or 9H, dosing by weight band), PDF p.60 |
| F-tb-319 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6H hoặc 9H, cân nặng 12–15,9 kg — số viên isoniazid 100 mg (phân t | 1,5 viên phân tán 100 mg | Table 4 (6H or 9H, dosing by weight band), PDF p.60 |
| F-tb-320 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6H hoặc 9H, cân nặng 16–24,9 kg — số viên isoniazid 100 mg (phân t | 2 viên phân tán 100 mg | Table 4 (6H or 9H, dosing by weight band), PDF p.60 |
| F-tb-321 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6H hoặc 9H, cân nặng 25–29,9 kg — số viên isoniazid 300 mg mỗi ngà | 0,5 viên 300 mg | Table 4 (6H or 9H, dosing by weight band), PDF p.60 |
| F-tb-322 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6H hoặc 9H, cân nặng 30–34,9 kg — số viên isoniazid 300 mg mỗi ngà | 1 viên 300 mg | Table 4 (6H or 9H, dosing by weight band), PDF p.60 |
| F-tb-323 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6H hoặc 9H, cân nặng 35–49,9 kg — số viên isoniazid 300 mg mỗi ngà | 1 viên 300 mg | Table 4 (6H or 9H, dosing by weight band), PDF p.60 |
| F-tb-324 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6H hoặc 9H, cân nặng 50–64,9 kg — số viên isoniazid 300 mg mỗi ngà | 1 viên 300 mg | Table 4 (6H or 9H, dosing by weight band), PDF p.60 |
| F-tb-325 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6H hoặc 9H, cân nặng ≥ 65 kg — số viên isoniazid 300 mg mỗi ngày | 1,25 viên 300 mg | Table 4 (6H or 9H, dosing by weight band), PDF p.60 |
| F-tb-326 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HR, cân nặng 4–7,9 kg — số viên phối hợp RH 75/50 mg (viên phân t | 1 viên | Table 4 (3HR, dosing by weight band), PDF p.60 |
| F-tb-327 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HR, cân nặng 8–11,9 kg — số viên phối hợp RH 75/50 mg (viên phân  | 2 viên | Table 4 (3HR, dosing by weight band), PDF p.60 |
| F-tb-328 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HR, cân nặng 12–15,9 kg — số viên phối hợp RH 75/50 mg (viên phân | 3 viên | Table 4 (3HR, dosing by weight band), PDF p.60 |
| F-tb-329 | WHO_global | Điều trị lao tiềm ẩn phác đồ 3HR, cân nặng 16–24,9 kg — số viên phối hợp RH 75/50 mg (viên phân | 4 viên | Table 4 (3HR, dosing by weight band), PDF p.60 |
| F-tb-330 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, trẻ dưới 15 tuổi, cân nặng 5–9 kg — liều levofloxacin mỗi ngày | 150 mg/ngày | Table 5.2 (6L, children < 15 years, by body weight), PDF p.53 |
| F-tb-331 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, trẻ dưới 15 tuổi, cân nặng 10–15 kg — liều levofloxacin mỗi ng | 200–300 mg/ngày | Table 5.2 (6L, children < 15 years, by body weight), PDF p.53 |
| F-tb-332 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, trẻ dưới 15 tuổi, cân nặng 16–23 kg — liều levofloxacin mỗi ng | 300–400 mg/ngày | Table 5.2 (6L, children < 15 years, by body weight), PDF p.53 |
| F-tb-333 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, trẻ dưới 15 tuổi, cân nặng 24–34 kg — liều levofloxacin mỗi ng | 500–750 mg/ngày | Table 5.2 (6L, children < 15 years, by body weight), PDF p.53 |
| F-tb-334 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, cân nặng 3–5,9 (< 3 tháng) kg — số viên levofloxacin 100 mg (p | 0,5 viên phân tán 100 mg | Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-335 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, cân nặng 3–5,9 (≥ 3 tháng) kg — số viên levofloxacin 100 mg (p | 1 viên phân tán 100 mg | Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-336 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, cân nặng 6–9,9 (< 6 tháng) kg — số viên levofloxacin 100 mg (p | 1 viên phân tán 100 mg | Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-337 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, cân nặng 6–9,9 (≥ 6 tháng) kg — số viên levofloxacin 100 mg (p | 1,5 viên phân tán 100 mg | Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-338 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, cân nặng 10–14,9 kg — số viên levofloxacin 100 mg (phân tán) m | 2 viên phân tán 100 mg | Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-339 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, cân nặng 15–19,9 kg — số viên levofloxacin 100 mg (phân tán) m | 2,5 viên phân tán 100 mg | Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-340 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, cân nặng 20–24,9 kg — số viên levofloxacin 100 mg (phân tán) m | 3 viên phân tán 100 mg | Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-341 | WHO_global | Điều trị lao tiềm ẩn phác đồ 6L, cân nặng 25–29,9 kg — số viên levofloxacin 100 mg (phân tán) m | 3,5 viên phân tán 100 mg | Table 4 (6Lfx, dosing by weight band), PDF p.61 |
| F-tb-342 | US | Lao đa kháng, phác đồ dài hạn — thời gian điều trị tiếp sau khi âm hóa nuôi cấy | 15–21 tháng sau âm hóa nuôi cấy (chỉ lao đa kháng) | Summary of Recommendations, rec 3 (total duration), PMC full text |
| F-tb-343 | US | Lao đa kháng, phác đồ dài hạn — thời gian giai đoạn tấn công (thuốc tiêm) tính từ khi âm hóa nu | giai đoạn tấn công 5–7 tháng sau âm hóa nuôi cấy | Summary of Recommendations, rec 2 (intensive phase), PMC full text |
| F-tb-344 | US | Lao kháng thuốc — dùng meropenem: thuốc luôn dùng kèm | carbapenem luôn dùng kèm amoxicillin–clavulanic acid | Summary of Recommendations, rec 18 (carbapenem), PMC full text |
| F-tb-345 | US | Người tiếp xúc hộ gia đình bệnh nhân lao đa kháng — thời gian điều trị lao tiềm ẩn bằng fluoroq | 6–12 tháng fluoroquinolone thế hệ mới ± thuốc thứ hai | Summary of Recommendations, rec 25 (contacts of MDR-TB), PMC full text |
| F-tb-346 | US | Lao kháng H nhạy R (Hr-TB) — phác đồ điều trị | 6 tháng rifampicin, ethambutol, pyrazinamide + fluoroquinolo | Summary of Recommendations, rec 23 (isoniazid-resistant TB), PMC full  |
| F-tb-347 | US | Lao kháng H nhạy R (Hr-TB) — thời gian điều trị phác đồ kháng H | 6 tháng | Summary of Recommendations, rec 23 (isoniazid-resistant TB), PMC full  |
| F-tb-348 | US | Chẩn đoán lao phổi bằng nhuộm soi đờm trực tiếp tìm AFB — số lần xét nghiệm (số mẫu đờm) | 3 mẫu đờm là thực hành chuẩn ở Hoa Kỳ (CDC và NTCA khuyến cá | Executive summary, testing for TB disease (AFB smear), remarks, PDF p. |
| F-tb-349 | US | Nuôi cấy tìm vi khuẩn lao — môi trường nuôi cấy ưu tiên | nuôi cấy cả môi trường lỏng và đặc cho mọi bệnh phẩm; tối th | Executive summary, testing for TB disease (culture), PDF p.2 |
| F-tb-350 | US | Chẩn đoán lao tiềm ẩn ở người từ 5 tuổi có khả năng nhiễm, nguy cơ tiến triển thấp hoặc trung b | IGRA ưu tiên hơn TST (TST là lựa chọn thay thế chấp nhận đượ | Executive summary, testing for LTBI, PDF p.1-2 |
| F-tb-351 | US | Chẩn đoán lao tiềm ẩn ở người từ 5 tuổi có khả năng nhiễm và nguy cơ tiến triển cao — xét nghiệ | TST ; IGRA | Executive summary, testing for LTBI, PDF p.2 |
| F-tb-352 | US | Chẩn đoán lao tiềm ẩn ở trẻ khỏe dưới 5 tuổi cần được chẩn đoán — xét nghiệm được ưu tiên | TST ưu tiên hơn IGRA (một số chuyên gia dùng IGRA ở trẻ > 3  | Executive summary, testing for LTBI, PDF p.2 |
| F-tb-353 | WHO_global | Lao màng não ở người nhiễm HIV chưa điều trị ARV — thời điểm bắt đầu ARV sau khi bắt đầu điều t | trì hoãn ít nhất 4 tuần, bắt đầu trong vòng 8 tuần | Section 3.2 (ART timing; GDG expert opinion for TB meningitis), PDF p. |
| F-tb-354 | WHO_global | Người bệnh lao — xét nghiệm HIV (người nghi lao và người đã chẩn đoán lao) | nên cung cấp dịch vụ xét nghiệm HIV cho mọi người nghi lao v | Executive summary (HIV), recommendation 22, PDF p.22 |
| F-tb-355 | WHO_global | Đánh giá tình trạng dinh dưỡng và tư vấn ở người bệnh lao (lúc chẩn đoán và trong suốt quá trìn | mọi người bệnh lao nên được đánh giá dinh dưỡng và tư vấn | Undernutrition, Table A (executive summary), recommendation 1, PDF p.1 |
| F-tb-356 | WHO_global | Người bệnh lao suy dinh dưỡng nặng, vừa hoặc nhẹ — can thiệp dinh dưỡng (thực phẩm bổ sung giàu | nên cung cấp can thiệp dinh dưỡng (thực phẩm trực tiếp, thực | Undernutrition, Table A (executive summary), recommendation 3, PDF p.1 |
| F-tb-357 | WHO_global | Kiểm soát lây nhiễm lao tại cơ sở y tế — nơi chăm sóc, điều trị (cách ly) người bệnh lao nghi n | cách ly hô hấp người nghi ngờ hoặc đã xác định lao có khả nă | Summary of recommendations, recommendation 2 (respiratory separation/i |
| F-tb-358 | WHO_global | Vệ sinh hô hấp của người bệnh lao nghi ngờ hoặc xác định — dùng khẩu trang (hoặc ít nhất che mi | nên thực hành vệ sinh hô hấp (khẩu trang phẫu thuật hoặc vải | Summary of recommendations, recommendation 4 (respiratory hygiene); de |
| F-tb-359 | WHO_global | Kiểm soát môi trường phòng lây nhiễm lao — loại đèn cực tím sử dụng | hệ thống đèn cực tím diệt khuẩn hắt trần (upper-room GUV) | Summary of recommendations, recommendation 5 (upper-room GUV), PDF p.1 |
| F-tb-360 | WHO_global | Phòng hộ cá nhân cho nhân viên y tế nơi có nguy cơ lây nhiễm lao cao — loại khẩu trang cần đeo | khẩu trang lọc hạt (N95 hoặc FFP2) trong chương trình bảo vệ | Summary of recommendations, recommendation 7 (particulate respirators) |
| F-tb-361 | WHO_global | Người tiếp xúc (ở/ngủ cùng nhà) với người bệnh lao phổi — khoảng thời gian xét trước khi người  | 3 tháng trước khi bắt đầu đợt điều trị hiện tại | Definitions (household contact), PDF p.11 |
| F-tb-362 | WHO_global | Người lớn và vị thành niên nghi lao phổi hoặc sàng lọc dương tính — xét nghiệm ban đầu để chẩn  | NAAT tự động độ phức tạp thấp (Xpert MTB/RIF, Ultra, Truenat | Table A (executive summary), rec 1; products, PDF p.14, 19 |
| F-tb-363 | WHO_global | Xét nghiệm TB-LAMP để chẩn đoán lao — người nghi lao phổi | NAAT thủ công độ phức tạp thấp (Loopamp MTBC, TB-LAMP) trên  | Table A (executive summary), rec 6; products, PDF p.14, 19 |
| F-tb-364 | WHO_global | Người bệnh lao xác nhận vi khuẩn học — xét nghiệm ban đầu phát hiện kháng rifampicin | NAAT tự động độ phức tạp thấp trên mẫu hô hấp, thay vì kháng | Table A (executive summary), rec 2, PDF p.14 |
| F-tb-365 | WHO_global | Người nghi lao màng não — xét nghiệm ban đầu trên dịch não tủy | NAAT tự động độ phức tạp thấp trên dịch não tủy, thay vì nhu | Table A (executive summary), rec 3, PDF p.14 |
| F-tb-366 | WHO_global | Người nghi lao ngoài phổi — xét nghiệm ban đầu trên bệnh phẩm hạch, màng phổi, dịch màng phổi,  | NAAT tự động độ phức tạp thấp, thay vì nhuộm soi hoặc nuôi c | Table A (executive summary), rec 4, PDF p.14 |
| F-tb-367 | WHO_global | Người nghi lao phổi — NAAT tự động độ phức tạp vừa phát hiện lao và kháng rifampicin, isoniazid | có thể dùng NAAT tự động độ phức tạp vừa trên mẫu hô hấp, th | Table A (executive summary), rec 5, PDF p.14 |
| F-tb-368 | WHO_global | Người lớn và vị thành niên nhiễm HIV nghi lao, bệnh nặng hoặc HIV tiến triển — chiến lược chẩn  | làm đồng thời NAAT tự động độ phức tạp thấp trên mẫu hô hấp  | Table A (executive summary), rec 7, PDF p.15 |
| F-tb-369 | WHO_global | Trẻ em không nhiễm HIV hoặc chưa rõ tình trạng HIV, nghi lao phổi — chiến lược chẩn đoán ban đầ | làm đồng thời NAAT tự động độ phức tạp thấp trên mẫu hô hấp  | Table A (executive summary), rec 8, PDF p.15 |
| F-tb-370 | WHO_global | Trẻ em nhiễm HIV nghi lao phổi — chiến lược chẩn đoán ban đầu | có thể làm đồng thời NAAT tự động độ phức tạp thấp trên mẫu  | Table A (executive summary), rec 9, PDF p.15 |
| F-tb-371 | WHO_global | Người bệnh lao phổi xác nhận vi khuẩn học — xét nghiệm phát hiện kháng isoniazid và fluoroquino | có thể dùng NAAT tự động độ phức tạp thấp (Xpert MTB/XDR) tr | Table A (executive summary), rec 10; products, PDF p.15, 20 |
| F-tb-372 | WHO_global | Người bệnh lao kháng rifampicin — xét nghiệm phát hiện kháng ethionamide (Xpert MTB/XDR) | có thể dùng NAAT tự động độ phức tạp thấp (Xpert MTB/XDR) tr | Table A (executive summary), rec 11; products, PDF p.15, 20 |
| F-tb-373 | WHO_global | Người bệnh lao kháng rifampicin — xét nghiệm phát hiện kháng amikacin (Xpert MTB/XDR) | có thể dùng NAAT tự động độ phức tạp thấp (Xpert MTB/XDR) tr | Table A (executive summary), rec 12; products, PDF p.15, 20 |
| F-tb-374 | WHO_global | Người nghi lao đa kháng hoặc kháng H — xét nghiệm LPA kháng thuốc hàng 1 phát hiện kháng rifamp | có thể dùng LPA thương mại (GenoType MTBDRplus) trên mẫu đờm | Table A (executive summary), rec 13; products, PDF p.15, 20 |
| F-tb-375 | WHO_global | Người bệnh lao đa kháng — xét nghiệm LPA kháng thuốc hàng 2 phát hiện kháng fluoroquinolone | có thể dùng LPA hàng 2 (GenoType MTBDRsl) làm xét nghiệm ban | Table A (executive summary), rec 14; products, PDF p.15, 20 |
| F-tb-376 | WHO_global | Người bệnh lao đa kháng — xét nghiệm LPA kháng thuốc hàng 2 phát hiện kháng thuốc tiêm hàng 2 | có thể dùng LPA hàng 2 làm xét nghiệm ban đầu, thay vì kháng | Table A (executive summary), rec 15; products, PDF p.16, 20 |
| F-tb-377 | WHO_global | Người bệnh lao xác nhận vi khuẩn học — xét nghiệm phát hiện kháng pyrazinamide (NAAT độ phức tạ | có thể dùng NAAT lai ngược độ phức tạp cao (Genoscholar PZA- | Table A (executive summary), rec 16; products, PDF p.16, 20 |
| F-tb-378 | WHO_global | Chẩn đoán nhiễm lao — test da dùng kháng nguyên vi khuẩn lao (TBST) | TBST (Diaskintest, Siiltibcy, C-TST) có thể dùng để xét nghi | Table A (executive summary), rec 19; products, PDF p.16, 20 |
| F-tb-379 | WHO_global | Chẩn đoán nhiễm lao — xét nghiệm được dùng (TST hoặc IGRA) | TST ; IGRA | Table A (executive summary), rec 20, PDF p.16 |
| F-tb-380 | WHO_global | Người lớn nghi lao hoạt động ở nước thu nhập thấp và trung bình — dùng TST hoặc IGRA để chẩn đo | không dùng IGRA hoặc TST để chẩn đoán lao phổi, lao ngoài ph | Table A (executive summary), rec 21, PDF p.16 |

## 3. Nguồn

**Đã tải và băm trong lượt này** (sha256 đầy đủ trong sổ nguồn và `page_sha256` của bản ghi):
- WHO consolidated guidelines on TB. Module 6: TB and comorbidities, 2nd ed. (2025) — 2025-09-24 — `https://iris.who.int/server/api/core/bitstreams/c7e3e53f-e6d5-4f9f-a72e-86afbda89cea/content` — sha256 `32b6c2efc1acb1d0…` — IRIS 10665/382883; mục HIV và mục Undernutrition (không có mục đái tháo đường); bản trước 10665/376584 (2024-04-22) chưa tải; 4 bản ghi
- WHO consolidated guidelines on TB. Module 1: prevention - infection prevention and control (2022) — 2022-09-12 — `https://iris.who.int/server/api/core/bitstreams/103e343d-9bb1-4bc1-a6f0-95b8ed82b320/content` — sha256 `d8ad30257e3f8397…` — IRIS 10665/362508; thay chính sách 2009; sổ tay 10665/372738 (2023-08-31) chưa tải; 4 bản ghi
- WHO operational handbook on TB. Module 3: diagnosis (2025) — 2025-07-29 — `https://iris.who.int/server/api/core/bitstreams/c50271a9-05ab-4fe5-be18-a11f3d866369/content` — sha256 `c286dac037e74d2b…` — IRIS 10665/382121; 0 bản ghi
- Treatment of Drug-Resistant Tuberculosis: Official ATS/CDC/ERS/IDSA Clinical Practice Guideline (AJRCCM 2019;200(10):e93-e142) — 2019-11-15 — `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=6857485` — sha256 `a84135a372ce53fd…` — PMC6857485 (XML toàn văn, giấy phép cc by-nc); phần BPaL/BPaLM đã được bản 2025 cập nhật (đã có); 6 bản ghi
- Official ATS/IDSA/CDC Clinical Practice Guidelines: Diagnosis of Tuberculosis in Adults and Children (Lewinsohn et al., CID 2017;64:e1-e33) — 2017-01-15 — `https://www.thoracic.org/statements/resources/tb-opi/diagnosis-of-tuberculosis-in-adults-and-children.PDF` — sha256 `51131c0dad339b6d…` — bản PDF do ATS đăng; Europe PMC không có bản mở; 5 bản ghi

**Cần người dùng lấy tay** (không vượt chặn):

1. **NICE NG33 Tuberculosis (EU_UK)** — đây là nguồn EU_UK duy nhất cho điều trị lao nhạy thuốc, lao tiềm ẩn và chẩn đoán; thiếu nó EU_UK chỉ còn NTM và BCG/Mantoux. Thử lại 2/10/2026: `https://www.nice.org.uk/guidance/ng33/chapter/Recommendations` và `https://www.nice.org.uk/guidance/ng33/resources/tuberculosis-pdf-1837390683589` đều 403; NCBI Bookshelf NBK338750 trả trang chống bot; Europe PMC không có. Việc cần làm: mở bằng trình duyệt, ghi ngày "Last updated", lưu PDF vào `data/raw/foreign/` (không phát hành lại), rồi báo để agent trích giá trị + vị trí (mục khuyến cáo số mấy) vào kho; ưu tiên: phác đồ lao nhạy thuốc và thời gian (kể cả lao màng não, corticosteroid), phác đồ lao tiềm ẩn, xét nghiệm chẩn đoán lao tiềm ẩn ở người tiếp xúc.
2. **ERS/ECDC European Union Standards for TB Care, 2017 update** (DOI 10.1183/13993003.02678-2017) — tùy chọn, ưu tiên thấp; không mở truy cập.
3. **ATS/CDC/ERS/IDSA CID 2026** (DOI 10.1093/cid/ciaf066) — paywalled, có vẻ là bản đồng xuất bản của bản AJRCCM 2025 đã dùng; chưa so nội dung.

## 4. Không làm hoặc chưa làm (có chủ ý)

- **Số mg suy ra từ số viên** (levofloxacin 6L, 1HP, 6H/9H trong Table 4 sổ tay TPT 2024): bảng chỉ ghi số viên và hàm lượng; cổng của kho (`foreign_store`) đòi mọi số có trong nguồn đã băm nên tôi chỉ ghi số viên (topic nêu hàm lượng, ví dụ "viên levofloxacin 250 mg") và ghi trong note quy đổi mg. Hậu quả: mẩu Bộ Y tế tính bằng mg/ngày (6L người lớn: 750 mg/1 g; 1HP: 300/600 mg; 6H theo dải cân) cần bước quy đổi (ngữ cảnh `mg_per_tablet`) hoặc người đối chiếu khi ghép.
- **WHO Module 6 (2025), mục HIV (31 khuyến cáo):** chỉ thêm khuyến cáo chưa có trong kho và có mẩu Bộ Y tế tương ứng (thời điểm ARV khi lao màng não: trì hoãn ít nhất 4 tuần, bắt đầu trong 8 tuần; xét nghiệm HIV cho người bệnh lao). Mốc ARV trong 2 tuần, ARV trong 8 tuần ở lao kháng thuốc, CRP > 5 mg/L, LF-LAM đã có từ Module 4 2026, Module 3 và Module 2. Module 6 (2025) không có mục đái tháo đường (chỉ HIV và Undernutrition), nên không thêm bản ghi lao–đái tháo đường; kiểm toán ước 19 mẩu lao–đái tháo đường chưa có đối chiếu WHO hiện hành nhưng nguồn đã tải không chứa chúng (mẩu 162/2024 về đái tháo đường chỉ có liều pyridoxine, insulin và chống chỉ định BPaL(M)).
- **Mẩu Bộ Y tế về đa vi chất cho thai phụ mắc lao (A-162_2024-p073-015):** WHO Module 6 (2025) tr. PDF 138 ghi khuyến cáo 2013 tương ứng là "redundant and replaced" bởi hướng dẫn chăm sóc tiền sản chung (không còn riêng cho lao); giá trị hiện hành nằm ở tài liệu chăm sóc tiền sản chưa băm, nên không thêm bản ghi.
- **WHO Module 3 chẩn đoán (ấn bản 4, 2025):** kho `tb` mới có 5 bản ghi (LF-LAM, bệnh nặng). Đã thêm 19 khuyến cáo xét nghiệm của Table A (rec 1-16, 19-21; mỗi khuyến cáo một bản ghi) có mẩu Bộ Y tế tương ứng (A-162_2024-p001, p037, p109): xét nghiệm ban đầu, TB-LAMP, Xpert MTB/XDR, LPA, NAAT độ phức tạp cao, TBST/TST/IGRA, và rec 21 (không dùng IGRA/TST chẩn đoán lao hoạt động ở người lớn nước thu nhập thấp và trung bình; mẩu p001-049 của Bộ Y tế ghi ngược lại). Chưa thêm rec 17-18 (giải trình tự gen đích) vì chưa có mẩu tương ứng; sổ tay Module 3 (2025) đã tải và băm nhưng chưa thêm bản ghi (mẩu chẩn đoán còn lại, khoảng 140 mẩu p001, cần một lượt riêng trước đóng băng 15/10/2026). Ghi chú: TRC Ready (mẩu p001-018, 019) không có trong danh sách sản phẩm của WHO nên không có đối chiếu.
- **Liều trẻ em bảng theo dải cân của sổ tay Module 5 (2022):** kiểm toán gợi ý cân nhắc; chưa thêm (F-tb-209..213 đã ghi note nguồn gián tiếp).
- **ATS/IDSA/CDC 2017:** chỉ thêm 5 giá trị có mẩu Bộ Y tế tương ứng (số mẫu AFB, môi trường nuôi cấy, xét nghiệm lao tiềm ẩn theo nhóm tuổi/nguy cơ). Các khuyến cáo còn lại (NAAT, thể tích đờm 3–10 mL, xét nghiệm ngoài phổi) chưa có mẩu tương ứng đã xác nhận.
- **ATS/CDC/ERS/IDSA 2019:** chỉ thêm các khuyến cáo có mẩu tương ứng (thời gian điều trị sau âm hóa, giai đoạn tấn công, carbapenem kèm clavulanate, lao tiềm ẩn ở người tiếp xúc, Hr-TB). Số thuốc tối thiểu (≥ 5 trong giai đoạn tấn công, ≥ 4 giai đoạn duy trì), phân loại các thuốc nên/không nên dùng chưa thêm vì chưa có mẩu một-một.
- **F-tb-001..003:** `first_version_date` = 2010 vẫn là ấn bản sớm nhất đã mở được, chưa chắc là ấn bản đầu (kiểm toán nêu; không có nguồn đã băm sớm hơn).
- **Ngoài phạm vi (kiểm toán S5, S6):** khóa URL có ký tự CR trong `data/cache/foreign/index.json` (efetch pmc id=8375621) và cổng bằng chứng `foreign_store.check_record` tìm số trong cả tài liệu thay vì đúng trang trích dẫn thuộc về người điều phối/mã nguồn; tôi không sửa. Vì cổng này lỏng nên mọi số mới đã được kiểm riêng theo trang (mục 5).
- **Theo dõi trước đóng băng 15/10/2026:** IRIS chưa có sổ tay Module 4 ấn bản 2 (30 bản ghi sổ tay 2025 có thể đổi); hướng dẫn chung BIA/BTS/NICE về lao (thông báo 19/8/2026) chưa xuất bản; Module 6 ấn bản trước (10665/376584) và sổ tay IPC (10665/372738) chưa tải.

## 5. Tự kiểm

- `PYTHONUTF8=1 .venv/bin/python -m vnsoc.match.foreign_store --only tb` -> "tb: 393 bản ghi, 0 bị loại (không ghi tệp)" (tb.jsonl 380 bản ghi + pilot__tb.jsonl 13; lệnh chỉ kiểm, không ghi tệp).
- Mọi bản ghi mới có số và chuỗi chứng cứ ngắn (không lưu) tìm thấy đúng trang trích dẫn của bản đã băm; kiểm giới hạn theo trang cho 335 bản ghi nguồn PDF (cũ và mới): 0 cờ ngoài 6 dương tính giả đã biết của kiểm toán (F-tb-013, 045, 083, 089, 090, 207); 26 bản ghi nguồn XML không có trang nên kiểm theo chuỗi.
- Table 4 sổ tay TPT 2024 (tr. PDF 60-61): 40 bản ghi theo ô được đối chiếu với một bộ đọc bảng độc lập từ lớp chữ, và tr. PDF 61 được kết xuất thành ảnh để xác nhận cột-dải cân: 0 lệch. Bảng tr. PDF 60 đối chiếu cùng cách.
- CDC/NTCA LTBI 2020: cả 14 bản ghi F-tb-128..141 khớp từng ô Table 4 (tr. PDF 8); phát hiện thêm văn bản tr. PDF 6 ghi "children aged >2 years" trong khi Table 4 ghi 2–11 tuổi (đã xem ảnh trang), ghi vào note F-tb-128.
- Bản ghi cũ không đổi gì ngoài các trường nêu ở mục 1 (so từng dòng với bản chụp ban đầu); thứ tự khóa và dấu xuống dòng CRLF giữ nguyên nên `git diff` chỉ hiện thay đổi thật.

## 6. Cách tái hiện

```
PY="PYTHONUTF8=1 .venv/bin/python"
$PY -m vnsoc.match.sources grep 2ae1937516ca "Isoniazid 300 mg tab"            # Table 4 (2024), tr. PDF 60-61
$PY -m vnsoc.match.sources grep 8ab5704dd4b2 "at least 1 year after exposure"  # theo dõi sau tiếp xúc MDR-TB (2024), tr. PDF 49
$PY -m vnsoc.match.sources grep c3b42b5e0828 "eventually extended to 9 months" # sổ tay 2025 mục 8.5, tr. PDF 55
$PY -m vnsoc.match.sources grep 46ed66d45382 "TABLE 4. Dosages for recommended" # CDC LTBI, tr. PDF 8
$PY -m vnsoc.match.sources grep a6092c81773c "people weighing less than 40 kg"  # Module 4 2026, tr. PDF 46
$PY -m vnsoc.match.sources grep 32b6c2efc1ac "delayed by at least four weeks"   # Module 6 (2025), tr. PDF 57
$PY -m vnsoc.match.sources grep d8ad30257e3f "Upper-room germicidal"            # IPC (2022), tr. PDF 18
$PY -m vnsoc.match.sources grep a84135a372ce "total treatment duration of between 15 and 21 months"  # ATS 2019
$PY -m vnsoc.match.sources grep 51131c0dad33 "normative practice in the United States"               # ATS 2017, tr. PDF 2
```

