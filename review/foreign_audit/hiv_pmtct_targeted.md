# Thu thập có mục tiêu — nhóm hiv_pmtct (T2.6b, D37), 2/10/2026

> Người điều phối (trợ lý AI) dựng báo cáo này từ dữ liệu vì agent thu thập (counterpart-matcher, Sonnet) bị dừng
> giữa chừng do giới hạn phiên của tài khoản (03:10) trước khi viết báo cáo và hoàn tất sổ nguồn. Bản ghi đã thêm
> đều qua kiểm bằng mã (`vnsoc.match.foreign_store --only hiv_pmtct`: 258 bản ghi, 0 bị loại — giá trị có trong
> nguồn đã băm). Danh sách câu hỏi không tìm được đối chiếu KHÔNG có (agent chưa ghi).

- Đầu vào: `logs/wf/collect/hiv_pmtct_targets.md` (120 câu hỏi, không kèm giá trị Bộ Y tế).
- Bản ghi mới: 121 (WHO_global 52, EU_UK 36, US 33); ghi atom_id trong note: 121.
- Sổ nguồn `data/interim/foreign_sources/hiv_pmtct.jsonl`: thêm dòng nhưng bước ghi sổ chưa hoàn tất — cần rà lại.

## Nguồn của bản ghi mới

- EACS Guidelines version 12.0 (European AIDS Clinical Society, October : 36
- WHO Consolidated guidelines on HIV prevention, testing, treatment, ser: 22
- HIVMA/IDSA Primary Care Guidance for Providers of Care for Persons Wit: 11
- CDC/NIH/HIVMA/PIDS/AAP Guidelines for the Prevention and Treatment of : 7
- WHO guidelines on the management of advanced HIV disease (2025): 6
- WHO Guidelines for the diagnosis, prevention and management of cryptoc: 4
- ADA Standards of Care in Diabetes—2026, §2 Diagnosis and Classificatio: 4
- WHO Pocket book of hospital care for children, 2nd ed. (2013): 2
- WHO Consolidated guidance on hepatitis B and C prevention, testing, tr: 2
- 2025 AHA/ACC/multisociety High Blood Pressure Guideline (AHA newsroom:: 2
- WHO Guideline for the pharmacological treatment of hypertension in adu: 2
- WHO/IDF 2006 — Definition and diagnosis of diabetes mellitus and inter: 2
- WHO TRS 894 — Obesity: preventing and managing the global epidemic (WH: 2
- USPSTF 2021 — Prediabetes and Type 2 Diabetes: Screening (final recomm: 2
- WHO Model Formulary for Children 2010: 2
- CDC Sexually Transmitted Infections Treatment Guidelines, 2021 (MMWR R: 2
- WHO consolidated guidelines on TB. Module 2: screening - systematic sc: 1
- WHO updated recommendations on HIV clinical management: recommendation: 1
- WHO Technical brief: what's the 2+1+1? Event-driven oral PrEP to preve: 1
- CDC Preexposure Prophylaxis for the Prevention of HIV Infection in the: 1
- USPSTF 2018 — Weight Loss to Prevent Obesity-Related Morbidity and Mor: 1
- BCG vaccines: WHO position paper – February 2018 (Wkly Epidemiol Rec 9: 1
- CDC/ACIP — Prevention of pertussis, tetanus, and diphtheria with vacci: 1
- CDC/ACIP Prevention of Hepatitis A Virus Infection in the United State: 1
- WHO position paper on hepatitis A vaccines - October 2022 (Wkly Epidem: 1
- WHO Guideline on HIV disclosure counselling for children up to 12 year: 1
- WHO Guidelines for the management of symptomatic sexually transmitted : 1
- WHO guidelines for the treatment of genital herpes simplex virus (2016: 1
- CDC/ACIP Updated Recommendations for the Use of Typhoid Vaccine - Unit: 1

## Bản ghi mới

| record_id | system | chủ đề | phiên bản |
|---|---|---|---|
| F-hiv_pmtct-134 | WHO_global | threshold — ngưỡng CRP để sàng lọc lao ở người lớn và vị thành niên nhiễm HIV | 2021-03-22 |
| F-hiv_pmtct-135 | WHO_global | threshold — ngưỡng nhiệt độ là dấu hiệu nguy hiểm (bệnh nặng) ở người lớn nhiễm HIV bệnh t | 2025-12-18 |
| F-hiv_pmtct-136 | WHO_global | threshold — tuổi sàng lọc kháng nguyên cryptococcus (CrAg) ở người nhiễm HIV bệnh tiến tri | 2025-12-18 |
| F-hiv_pmtct-137 | WHO_global | threshold — ngưỡng tuổi dưới đó không ngừng điều trị duy trì fluconazole ở trẻ em: viêm mà | 2018-03-02 |
| F-hiv_pmtct-138 | WHO_global | threshold — ngưỡng tuổi dưới đó không ngừng điều trị duy trì fluconazole ở trẻ em: dự phòn | 2018-03-02 |
| F-hiv_pmtct-139 | WHO_global | threshold — ngưỡng tỉ lệ % CD4 để ngừng điều trị duy trì fluconazole: viêm màng não do Cry | 2018-03-02 |
| F-hiv_pmtct-140 | WHO_global | threshold — ngưỡng tỉ lệ % CD4 để ngừng điều trị duy trì fluconazole: dự phòng sớm cryptoc | 2018-03-02 |
| F-hiv_pmtct-141 | WHO_global | threshold — tuổi dưới đó điều trị dự phòng co-trimoxazole cho tất cả trẻ nhiễm HIV, bất kể | 2021-07-16 |
| F-hiv_pmtct-142 | WHO_global | threshold — tuổi từ đó có thể ngừng dự phòng co-trimoxazole ở trẻ nhiễm HIV (trẻ bắt đầu d | 2021-07-16 |
| F-hiv_pmtct-143 | WHO_global | schedule — số lần uống DTG mỗi ngày ở trẻ em đồng mắc lao đang dùng rifampicin | 2021-07-16 |
| F-hiv_pmtct-144 | WHO_global | schedule — số lần uống AZT mỗi ngày: dự phòng ARV cho trẻ phơi nhiễm HIV nguy cơ thấp, khô | 2021-07-16 |
| F-hiv_pmtct-145 | WHO_global | schedule — số lần uống DRV/r mỗi ngày trong phác đồ bậc ba có DRV/r, người từ 10 tuổi trở  | 2021-07-16 |
| F-hiv_pmtct-146 | WHO_global | schedule — số lần uống DTG mỗi ngày trong phác đồ bậc ba có DTG, người từ 10 tuổi trở lên | 2021-07-16 |
| F-hiv_pmtct-147 | WHO_global | threshold — tuổi dưới đó không dùng DRV/r ở trẻ em (điều kiện dùng DRV/r) | 2025-12-23 |
| F-hiv_pmtct-148 | WHO_global | threshold — tuổi tối thiểu dùng LPV/r dạng dung dịch (si-rô) ở trẻ sơ sinh | 2021-07-16 |
| F-hiv_pmtct-149 | WHO_global | threshold — tuổi tối thiểu dùng LPV/r dạng hạt (granules, gói 40/10 mg) ở trẻ sơ sinh và t | 2021-07-16 |
| F-hiv_pmtct-150 | WHO_global | threshold — tuổi tối thiểu dùng LPV/r pellets 40/10 mg (viên bao/dạng hạt) ở trẻ nhỏ | 2021-07-16 |
| F-hiv_pmtct-151 | WHO_global | threshold — tuổi (tuần tuổi thai) từ đó được dùng dung dịch LPV/r ở trẻ sinh non | 2021-07-16 |
| F-hiv_pmtct-152 | WHO_global | threshold — cân nặng trên mức này không khuyến khích LPV/r pellets/granules 40/10 mg, dùng | 2021-07-16 |
| F-hiv_pmtct-153 | WHO_global | threshold — ngưỡng mức lọc cầu thận (eGFR) dưới đó không khởi đầu TDF | 2021-07-16 |
| F-hiv_pmtct-154 | EU_UK | threshold — ngưỡng mức lọc cầu thận (eGFR) dưới đó không khuyến cáo TDF (hiệu chỉnh liều T | 2023-10 |
| F-hiv_pmtct-155 | WHO_global | threshold — tần suất quan hệ tình dục trung bình để dùng PrEP theo tình huống (2+1+1) ở na | 2019-07-22 |
| F-hiv_pmtct-156 | EU_UK | duration — thời gian hẹn khám lại sau lần khám đầu khi bắt đầu PrEP đường uống | 2023-10 |
| F-hiv_pmtct-157 | US | duration — thời gian hẹn khám lại sau lần khám đầu khi bắt đầu PrEP đường uống | 2021-12 |
| F-hiv_pmtct-158 | WHO_global | duration — thời gian hẹn khám lại sau lần khám đầu khi bắt đầu PrEP đường uống (xét nghiệm | 2021-07-16 |
| F-hiv_pmtct-159 | WHO_global | duration — khoảng cách tối thiểu giữa RAL 2 lần/ngày và chất bổ sung chứa Ca, Fe, Mg hoặc  | 2021-07-16 |
| F-hiv_pmtct-160 | WHO_global | schedule — số lần dùng flucytosine mỗi ngày trong giai đoạn tấn công điều trị viêm màng nã | 2025-12-18 |
| F-hiv_pmtct-161 | WHO_global | schedule — số lần dùng itraconazole mỗi ngày (giai đoạn tấn công) trong bệnh do Histoplasm | 2025-12-18 |
| F-hiv_pmtct-162 | WHO_global | schedule — số lần dùng itraconazole mỗi ngày (giai đoạn duy trì) trong bệnh do Histoplasma | 2025-12-18 |
| F-hiv_pmtct-163 | WHO_global | schedule — số lần dùng itraconazole mỗi ngày (giai đoạn duy trì) trong bệnh do Histoplasma | 2025-12-18 |
| F-hiv_pmtct-164 | EU_UK | schedule — số lần dùng co-trimoxazole mỗi ngày điều trị viêm phổi do Pneumocystis jiroveci | 2023-10 |
| F-hiv_pmtct-165 | WHO_global | schedule — số lần dùng co-trimoxazole mỗi ngày điều trị viêm phổi do Pneumocystis jiroveci | 2013 |
| F-hiv_pmtct-166 | EU_UK | schedule — số lần dùng primaquine mỗi ngày trong PCP ở người lớn nhiễm HIV dị ứng sulfamid | 2023-10 |
| F-hiv_pmtct-167 | EU_UK | schedule — số lần dùng clindamycin mỗi ngày (tĩnh mạch hoặc uống) phối hợp primaquine tron | 2023-10 |
| F-hiv_pmtct-168 | EU_UK | schedule — số lần dùng prednisolon (prednisone) uống mỗi ngày, ngày 1–5, trong PCP có suy  | 2023-10 |
| F-hiv_pmtct-169 | EU_UK | threshold — ngưỡng anti-HBs dưới đó phải tiêm (nhắc) vắc xin viêm gan B ở người nhiễm HIV  | 2023-10 |
| F-hiv_pmtct-170 | EU_UK | threshold — ngưỡng mức lọc cầu thận để thay TDF bằng TAF ở người đồng nhiễm HBV/HIV | 2023-10 |
| F-hiv_pmtct-171 | WHO_global | threshold — tuổi dưới đó không khuyến cáo phác đồ DAA ở người nhiễm vi rút viêm gan C (kể  | 2026 |
| F-hiv_pmtct-172 | EU_UK | duration — khoảng cách sàng lọc ung thư gan (siêu âm gan ± AFP) ở người nhiễm HIV đồng nhi | 2023-10 |
| F-hiv_pmtct-173 | WHO_global | duration — khoảng cách sàng lọc ung thư gan (siêu âm bụng và AFP) ở người viêm gan B/C mạn | 2026 |
| F-hiv_pmtct-174 | US | threshold — ngưỡng anti-HBs dưới đó phải tiêm (nhắc) vắc xin viêm gan B ở người nhiễm HIV  | 2024-10-12 |
| F-hiv_pmtct-175 | US | duration — khoảng cách sàng lọc ung thư gan (siêu âm gan ± AFP) ở người nhiễm HIV đồng nhi | 2024-10-12 |
| F-hiv_pmtct-176 | WHO_global | threshold — tuổi bắt đầu sàng lọc ung thư cổ tử cung ở phụ nữ nhiễm HIV | 2021-07-16 |
| F-hiv_pmtct-177 | EU_UK | threshold — tuổi bắt đầu sàng lọc ung thư cổ tử cung ở phụ nữ nhiễm HIV | 2023-10 |
| F-hiv_pmtct-178 | US | threshold — tuổi bắt đầu sàng lọc ung thư cổ tử cung ở phụ nữ nhiễm HIV | 2024-10-12 |
| F-hiv_pmtct-179 | WHO_global | threshold — tuổi có thể ngừng sàng lọc ung thư cổ tử cung ở phụ nữ nhiễm HIV (sau 2 lần sà | 2021-07-16 |
| F-hiv_pmtct-180 | WHO_global | threshold — số lần sàng lọc âm tính liên tiếp để ngừng sàng lọc ung thư cổ tử cung ở phụ n | 2021-07-16 |
| F-hiv_pmtct-181 | WHO_global | threshold — nhóm tuổi ưu tiên sàng lọc ung thư cổ tử cung ở phụ nữ nhiễm HIV | 2021-07-16 |
| F-hiv_pmtct-182 | WHO_global | threshold — nhóm tuổi ưu tiên sàng lọc ung thư cổ tử cung ở phụ nữ nhiễm HIV chưa từng đượ | 2021-07-16 |
| F-hiv_pmtct-183 | WHO_global | duration — khoảng cách sàng lọc ung thư cổ tử cung bằng DNA HPV ở phụ nữ nhiễm HIV | 2021-07-16 |
| F-hiv_pmtct-184 | WHO_global | duration — khoảng cách sàng lọc ung thư cổ tử cung bằng VIA hoặc tế bào học (chưa có DNA H | 2021-07-16 |
| F-hiv_pmtct-185 | EU_UK | duration — khoảng cách sàng lọc ung thư cổ tử cung bằng PAP/tế bào học ở phụ nữ nhiễm HIV | 2023-10 |
| F-hiv_pmtct-186 | US | duration — khoảng cách sàng lọc ung thư cổ tử cung bằng PAP/tế bào học ở phụ nữ nhiễm HIV | 2024-10-12 |
| F-hiv_pmtct-187 | US | duration — khoảng cách sàng lọc ung thư cổ tử cung khi phối hợp Pap và xét nghiệm HPV ở ph | 2024-10-12 |
| F-hiv_pmtct-188 | EU_UK | threshold — độ tuổi cần sàng lọc ung thư vú ở phụ nữ nhiễm HIV | 2023-10 |
| F-hiv_pmtct-189 | US | threshold — độ tuổi cần sàng lọc ung thư vú ở phụ nữ nhiễm HIV | 2024-10-12 |
| F-hiv_pmtct-190 | EU_UK | duration — khoảng cách sàng lọc ung thư vú ở phụ nữ nhiễm HIV 50–70 tuổi | 2023-10 |
| F-hiv_pmtct-191 | US | duration — khoảng cách sàng lọc ung thư vú ở phụ nữ nhiễm HIV 50–70 tuổi | 2024-10-12 |
| F-hiv_pmtct-192 | EU_UK | duration — khoảng cách sàng lọc ung thư hậu môn ở người nhiễm HIV là MSM hoặc có loạn sản  | 2023-10 |
| F-hiv_pmtct-193 | EU_UK | threshold — độ tuổi cần sàng lọc ung thư trực tràng (đại trực tràng) ở người nhiễm HIV | 2023-10 |
| F-hiv_pmtct-194 | EU_UK | threshold — tiên lượng sống tối thiểu để sàng lọc ung thư trực tràng (đại trực tràng) ở ng | 2023-10 |
| F-hiv_pmtct-195 | EU_UK | threshold — tuổi cần sàng lọc ung thư tiền liệt tuyến ở nam giới nhiễm HIV có tiên lượng s | 2023-10 |
| F-hiv_pmtct-196 | EU_UK | threshold — tiên lượng sống tối thiểu để sàng lọc ung thư tiền liệt tuyến ở nam giới nhiễm | 2023-10 |
| F-hiv_pmtct-197 | US | threshold — tuổi cần sàng lọc ung thư tiền liệt tuyến ở nam giới nhiễm HIV có tiên lượng s | 2024-10-12 |
| F-hiv_pmtct-198 | US | threshold — tiên lượng sống tối thiểu để sàng lọc ung thư tiền liệt tuyến ở nam giới nhiễm | 2024-10-12 |
| F-hiv_pmtct-199 | EU_UK | threshold — ngưỡng huyết áp tâm thu chẩn đoán tăng huyết áp ở người nhiễm HIV | 2023-10 |
| F-hiv_pmtct-200 | EU_UK | threshold — ngưỡng huyết áp tâm trương chẩn đoán tăng huyết áp ở người nhiễm HIV | 2023-10 |
| F-hiv_pmtct-201 | US | threshold — ngưỡng huyết áp tâm thu chẩn đoán tăng huyết áp (người trưởng thành, dân số ch | 2025-08-14 |
| F-hiv_pmtct-202 | US | threshold — ngưỡng huyết áp tâm trương chẩn đoán tăng huyết áp (người trưởng thành, dân số | 2025-08-14 |
| F-hiv_pmtct-203 | WHO_global | threshold — ngưỡng huyết áp tâm thu chẩn đoán tăng huyết áp (người trưởng thành, dân số ch | 2021-08-24 |
| F-hiv_pmtct-204 | WHO_global | threshold — ngưỡng huyết áp tâm trương chẩn đoán tăng huyết áp (người trưởng thành, dân số | 2021-08-24 |
| F-hiv_pmtct-205 | EU_UK | threshold — ngưỡng đường máu lúc đói chẩn đoán đái tháo đường ở người nhiễm HIV | 2023-10 |
| F-hiv_pmtct-206 | EU_UK | threshold — ngưỡng đường huyết 2 giờ nghiệm pháp dung nạp glucose chẩn đoán đái tháo đường | 2023-10 |
| F-hiv_pmtct-207 | US | threshold — ngưỡng đường máu lúc đói chẩn đoán đái tháo đường (người trưởng thành, dân số  | 2026-01-01 |
| F-hiv_pmtct-208 | US | threshold — ngưỡng đường huyết 2 giờ nghiệm pháp dung nạp glucose chẩn đoán đái tháo đường | 2026-01-01 |
| F-hiv_pmtct-209 | WHO_global | threshold — ngưỡng đường máu lúc đói chẩn đoán đái tháo đường (người trưởng thành, dân số  | 2006 |
| F-hiv_pmtct-210 | WHO_global | threshold — ngưỡng đường huyết 2 giờ nghiệm pháp dung nạp glucose chẩn đoán đái tháo đường | 2006 |
| F-hiv_pmtct-211 | EU_UK | threshold — ngưỡng triglyceride (TG) liên quan nguy cơ tim mạch ở người nhiễm HIV (rối loạ | 2023-10 |
| F-hiv_pmtct-212 | EU_UK | threshold — ngưỡng BMI suy dinh dưỡng là yếu tố nguy cơ bệnh lý xương ở người nhiễm HIV | 2023-10 |
| F-hiv_pmtct-213 | US | threshold — ngưỡng BMI tư vấn can thiệp giảm cân (béo phì) ở người trưởng thành | 2018 |
| F-hiv_pmtct-214 | WHO_global | threshold — ngưỡng BMI béo phì (phân loại WHO) ở người trưởng thành | 2000 |
| F-hiv_pmtct-215 | WHO_global | threshold — khoảng BMI thừa cân (tiền béo phì) ở người trưởng thành, phân loại WHO | 2000 |
| F-hiv_pmtct-216 | US | threshold — tuổi bắt đầu sàng lọc đái tháo đường ở người thừa cân/béo phì (yếu tố nguy cơ  | 2021-08-24 |
| F-hiv_pmtct-217 | US | threshold — ngưỡng BMI thừa cân/béo phì trong chỉ định sàng lọc đái tháo đường | 2021-08-24 |
| F-hiv_pmtct-218 | US | threshold — tuổi bắt đầu sàng lọc đái tháo đường (yếu tố nguy cơ đái tháo đường) | 2026-01-01 |
| F-hiv_pmtct-219 | US | threshold — ngưỡng BMI thừa cân/béo phì trong chỉ định sàng lọc đái tháo đường | 2026-01-01 |
| F-hiv_pmtct-220 | EU_UK | threshold — ngưỡng tổng điểm 2 câu đầu (lo âu) gợi ý rối loạn lo âu ở người nhiễm HIV (sàn | 2023-10 |
| F-hiv_pmtct-221 | EU_UK | threshold — nhóm tuổi tiêm vắc xin HPV ở người nhiễm HIV | 2023-10 |
| F-hiv_pmtct-222 | US | threshold — nhóm tuổi tiêm vắc xin HPV ở người nhiễm HIV | 2024-10-12 |
| F-hiv_pmtct-223 | WHO_global | threshold — ngưỡng CD4 (điều trị ARV ổn định) để tiêm BCG cho trẻ nhiễm HIV dưới 5 tuổi | 2018-02-23 |
| F-hiv_pmtct-224 | US | duration — khoảng cách tiêm nhắc lại vắc xin bạch hầu – ho gà – uốn ván ở người lớn | 2018-04-27 |
| F-hiv_pmtct-225 | US | duration — khoảng cách giữa hai mũi vắc xin viêm gan A ở người lớn nhiễm HIV | 2020-07-03 |
| F-hiv_pmtct-226 | WHO_global | duration — khoảng cách giữa hai mũi vắc xin viêm gan A (dân số chung, kể cả người nhiễm HI | 2022-10-07 |
| F-hiv_pmtct-227 | WHO_global | threshold — lứa tuổi phù hợp nhất để bộc lộ toàn phần tình trạng nhiễm HIV cho trẻ | 2011 |
| F-hiv_pmtct-228 | WHO_global | duration — khoảng cách giữa các lần dùng paracetamol giảm đau ở trẻ sơ sinh | 2010 |
| F-hiv_pmtct-229 | WHO_global | duration — khoảng cách giữa các lần dùng paracetamol giảm đau ở trẻ dưới 3 tháng tuổi | 2013 |
| F-hiv_pmtct-230 | WHO_global | duration — khoảng cách giữa các lần dùng codeine uống giảm đau ở trẻ em | 2010 |
| F-hiv_pmtct-231 | EU_UK | duration — khoảng cách giữa hai liều emtricitabine (FTC) khi mức lọc cầu thận 30–49 mL/phú | 2023-10 |
| F-hiv_pmtct-232 | EU_UK | duration — khoảng cách giữa hai liều emtricitabine (FTC) khi mức lọc cầu thận < 10 mL/phút | 2023-10 |
| F-hiv_pmtct-233 | EU_UK | duration — khoảng cách giữa hai liều emtricitabine (FTC) khi lọc máu | 2023-10 |
| F-hiv_pmtct-234 | EU_UK | duration — khoảng cách giữa hai liều tenofovir disoproxil fumarate (TDF) khi mức lọc cầu t | 2023-10 |
| F-hiv_pmtct-235 | EU_UK | duration — khoảng cách giữa hai liều TDF khi không có thuốc thay thế, mức lọc cầu thận 10– | 2023-10 |
| F-hiv_pmtct-236 | EU_UK | duration — khoảng cách giữa hai liều tenofovir disoproxil fumarate (TDF) khi lọc máu | 2023-10 |
| F-hiv_pmtct-237 | WHO_global | duration — thời gian điều trị ức chế tái phát herpes sinh dục (acyclovir, famciclovir) ở n | 2021-07-09 |
| F-hiv_pmtct-238 | WHO_global | duration — thời gian điều trị ức chế tái phát herpes sinh dục (acyclovir, famciclovir) ở n | 2016-11-03 |
| F-hiv_pmtct-239 | US | duration — thời gian điều trị ức chế tái phát herpes sinh dục (acyclovir, famciclovir) ở n | 2021-07-23 |
| F-hiv_pmtct-240 | US | threshold — ngưỡng cân nặng dưới đó không dùng ivermectin điều trị ghẻ ở trẻ | 2021-07-23 |
| F-hiv_pmtct-241 | WHO_global | threshold — cân nặng dưới mức này không dùng EFV ở trẻ em | 2021-07-16 |
| F-hiv_pmtct-242 | EU_UK | threshold — tuổi tối thiểu dùng LPV/r ở trẻ sơ sinh (tuổi sau sinh) | 2023-10 |
| F-hiv_pmtct-243 | EU_UK | threshold — tuổi (tuần tuổi sau kinh) từ đó được dùng LPV/r ở trẻ sinh non | 2023-10 |
| F-hiv_pmtct-244 | EU_UK | threshold — tuổi tối thiểu dùng TDF ở trẻ em | 2023-10 |
| F-hiv_pmtct-245 | EU_UK | schedule — số lần uống DTG mỗi ngày ở trẻ em đồng mắc lao đang dùng rifampicin | 2023-10 |
| F-hiv_pmtct-246 | US | duration — thời gian pyrimethamine giai đoạn 2 (dùng hằng ngày) trong nhiễm Toxoplasma bẩm | 2009-09-04 |
| F-hiv_pmtct-247 | US | threshold — ngưỡng tỉ lệ % CD4 để ngừng điều trị duy trì CMV ở trẻ nhiễm HIV dưới 6 tuổi | 2009-09-04 |
| F-hiv_pmtct-248 | US | threshold — tuổi dưới đó điều trị dự phòng co-trimoxazole (PCP) cho tất cả trẻ nhiễm HIV b | 2009-09-04 |
| F-hiv_pmtct-249 | US | schedule — số lần dùng itraconazole mỗi ngày (duy trì/phòng tái phát) trong bệnh do Histop | 2009-09-04 |
| F-hiv_pmtct-250 | US | schedule — số lần dùng primaquine mỗi ngày trong PCP ở trẻ em nhiễm HIV dị ứng sulfamide | 2009-09-04 |
| F-hiv_pmtct-251 | US | schedule — số lần dùng clindamycin mỗi ngày trong PCP ở trẻ em nhiễm HIV dị ứng sulfamide | 2009-09-04 |
| F-hiv_pmtct-252 | US | threshold — ngưỡng tuổi dưới đó không ngừng điều trị duy trì (dự phòng thứ phát) cryptococ | 2009-09-04 |
| F-hiv_pmtct-253 | US | duration — khoảng cách tiêm nhắc lại vắc xin thương hàn ở người lớn (kể cả người nhiễm HIV | 2015-03-27 |
| F-hiv_pmtct-254 | US | threshold — tuổi chuyển tiếp sang cơ sở điều trị người lớn đối với trẻ vị thành niên nhiễm | 2024-10-12 |
