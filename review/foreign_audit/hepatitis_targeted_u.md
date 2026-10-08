# Thu thập có đích vòng 2 — nhóm `hepatitis` (VGB + VGC), câu hỏi chưa có đối chiếu

- **Ngày:** 2026-10-08 · **Người làm:** agent AI (counterpart-matcher), không phải bác sĩ hay người. Nhiệm vụ: `scripts/workflows/prompts/foreign_targeted_collect.md`.
- **Đầu vào:** `logs/wf/collect/hepatitis_targets_u.md` (100 câu hỏi: 63 thuốc đầu tay, 37 ngưỡng; không kèm giá trị Bộ Y tế — tôi không mở giá trị Bộ Y tế của các mẩu này; chỉ xem record_id các ứng viên đã bị loại để không thêm bản trùng, và chạy `candidates.compatible` trong bộ nhớ, chỉ in có/không). Nguồn đã có/bị chặn: `review/foreign_audit/hepatitis_update.md`.
- **Trạng thái:** XONG — đã xét đủ 100/100 câu hỏi (không còn câu "chưa xét"); 5 đoạn ghi (3 đoạn bản ghi chính, 1 đoạn bổ sung, 1 đoạn chỉ sổ nguồn).
- **Kết quả:** 101 bản ghi mới F-hepatitis-148…248 — theo system: **US 41** (AASLD HBV 2018: 31; AASLD/IDSA HBV 2025 bộ slide chính thức: 7; AASLD-IDSA HCV: 3), **WHO_global 35** (WHO HBV 2024: 21; WHO hợp nhất 2026: 8; WHO HCV 2016: 4; WHO HIV 2021 và 2016: 2), **EU_UK 24** (EASL HBV 2017: 18; EASL HCV 2020: 6), **OTHER 1** (KDIGO HCV-CKD 2022), **WHO_WPRO 0** (WPRO không có hướng dẫn điều trị VGB/VGC riêng — sổ nguồn `not_found`). population_match: full 63, partial 38. Theo câu hỏi: **82 câu có bản ghi mới**, **18 câu không tìm được** (danh sách ở dưới). A-2855_2024-237/238/239 còn có F-hepatitis-137 (AASLD) từ vòng cập nhật nhưng chưa sinh ứng viên.
- **Tệp đã ghi:** `data/interim/foreign_parts/hepatitis.jsonl` (248 dòng, trước 147; chỉ nối thêm 101 dòng, 147 dòng cũ giữ nguyên từng byte; sha256 `f70287d94542…`), `data/interim/foreign_sources/hepatitis.jsonl` (47 dòng, trước 41; thêm 6 hàng, sửa ghi chú 2 hàng; sha256 `26dd09a6e42c…`). Bản gốc trước lượt này: kho `f46f4b7e981e…`, sổ `1644f0732eec…` (lưu trong thư mục tạm). Không đổi/xóa bản ghi cũ. Không commit.
- **Quy tắc đã giữ:** chỉ lưu giá trị + nguồn + vị trí (mọi trường chữ ≤ 200 ký tự; không chuỗi 9 từ nào trùng văn bản nguồn); không dùng nhãn thuốc (FDA/EMA/DailyMed); mỗi phác đồ một mục `drugs`, key_drugs đủ mọi thuốc, text không có "hoặc"; mỗi `note` ghi atom_id đầy đủ; mốc và chiều so sánh ghi đúng như nguồn; mỗi số/thuốc có trên đúng trang PDF ghi trong locator (bản HTML: trong toàn văn); không ESC/ESH; không sửa `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`; không đọc `data/runs/`.
- **Cổng mỗi lần ghi** (`apply.py`, chỉ ghi khi 0 lỗi): `foreign_store.check_record` (schema, đơn vị chuẩn, nhãn thuốc, bằng chứng trong bản đệm đã băm, OCR/trang chống bot); record_id không trùng mọi tệp kho; url/page_sha256 khớp chỉ mục bản đệm; số/thuốc có trên trang locator; kiểm chuỗi 9 từ. Sau mỗi đoạn: `foreign_store --only hepatitis` → 0 bị loại; `compat.py` → mọi cặp (bản ghi, atom_id trong note) đều `compatible=True`.
- **Tự kiểm cuối:** `PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only hepatitis` → **262 bản ghi (248 + 14 pilot), 0 bị loại**; `python -m vnsoc.schemas foreign data/interim/foreign_parts/hepatitis.jsonl` → OK.

## Lưu ý về danh sách đích
`match_candidates.jsonl` sinh 2/10 07:00, TRƯỚC vòng cập nhật (2/10 12:54). Vì vậy A-2855_2024-236…239 đã có F-hepatitis-137 (AASLD, điều trị lại xơ gan mất bù) mà chưa từng được xét cặp; tôi không thêm bản trùng cùng nguồn, chỉ thêm EASL 2020 (F-hepatitis-237). Việc cho người điều phối: gộp kho, sinh lại ứng viên rồi xét cặp các mẩu dưới đây với bản ghi mới F-148…248 (và F-128…147 của vòng cập nhật).

## Các đoạn đã ghi
- **Đoạn 1 — thuốc VGB** (54 bản ghi, F-148…201): VGB cấp; HBV/HIV; VGD; thai kỳ; dự phòng tái hoạt; thất bại/kháng thuốc (WHO 2024/2026 chương bậc hai; AASLD 2018 Bảng 8 tách "đổi thuốc (ưu tiên)" và "bổ sung 2 thuốc không kháng chéo" đúng như các mẩu 2388; EASL 2017 Bảng 7); suy thận/loãng xương; phác đồ thay thế khi không có TDF đơn trị; vị thành niên, trẻ 2–11 tuổi; ghép tạng không phải gan; đồng nhiễm HBV/HCV. Tự kiểm: 215 bản ghi, 0 bị loại.
- **Đoạn 2 — ngưỡng VGB** (30 bản ghi, F-202…231): WHO 2024 Ch.8 (vị thành niên, trẻ 2–11 tuổi), Ch.17 (yếu tố nguy cơ thận, Hộp 17.1, Bảng 17.1 liều theo CrCl), thuật toán trì hoãn điều trị (2024 tr.46, 2026 tr.69); AASLD 2018 (hoạt động miễn dịch, xơ gan, tuổi > 40, theo dõi người chưa điều trị, viremia thấp kéo dài, bilirubin trực tiếp); AASLD/IDSA 2025 slide (điều trị lại sau ngừng NA, ETV ≥ 2 tuổi, TAF ≥ 25 kg). Tự kiểm: 245 bản ghi, 0 bị loại. Bỏ 1 bản ghi đúng nguồn nhưng không qua cổng (xem Ghi chú hệ thống).
- **Đoạn 3 — VGC và VGC ở BN BTM** (15 bản ghi, F-232…246): EASL 2020 (VGC mới mắc; xơ gan mất bù; mất bù + eGFR < 30; điều trị lại mất bù; RBV theo Hb ở xơ gan mất bù); AASLD-IDSA xơ gan mất bù (mọi kiểu gen; kiểu gen 1, 4, 5, 6); WHO 2026 (phác đồ mọi kiểu gen, mọi giai đoạn); WHO HCV 2016 (giảm/ngừng RBV theo Hb, bệnh tim mạch, chống chỉ định tương đối); AASLD-IDSA quên thuốc (< 7 ngày, chỉ từ câu chữ); KDIGO 2022 (protein niệu ghép thận). Sổ nguồn: thêm KDIGO 2022, trang AASLD-IDSA ghép thận (tải 8/10, không có giá trị); sửa ghi chú hàng WHO HCV 2016 và hàng AASLD quên thuốc. Tự kiểm: 260 bản ghi, 0 bị loại.
- **Đoạn 4 — bổ sung A-1740_2026-p022-046** (2 bản ghi, F-247…248): WHO HIV 2021 (Bảng 4.10 chú thích c, tr.192: giữ TDF khi đổi phác đồ do thất bại) và WHO HIV 2016 (tr.202, ấn bản trước) — bản đệm chung với nhóm hiv_pmtct; thêm 2 hàng sổ nguồn. Tự kiểm: 262 bản ghi, 0 bị loại.
- **Đoạn 5 — sổ nguồn** (0 bản ghi): thêm 2 hàng `blocked` (EASL HDV 2023; NIH/HHS ARV người lớn — mục HBV/HIV).

## Bản ghi mới (101)
| record_id | câu hỏi (atom_id) | giá trị | nguồn · vị trí | system · population_match |
|---|---|---|---|---|
| F-hepatitis-148 | A-1740_2026-p001-036 | ETV; TDF; TAF | AASLD HBV 2018 · Mục 6E Symptomatic acute hepatitis B, guidance statements | US · full |
| F-hepatitis-149 | A-1740_2026-p001-036 | ETV; TDF | WHO HBV 2024 · Mục 20.5 Acute hepatitis B, PDF tr.233 | WHO_global · partial |
| F-hepatitis-150 | A-1740_2026-p022-045 | TDF + 3TC; TDF + FTC | WHO HBV 2024 · Mục 6.1, Note: HIV and HBV coinfection, PDF tr.102 | WHO_global · full |
| F-hepatitis-151 | A-1740_2026-p022-045 | TDF + 3TC; TDF + FTC; TAF + 3TC; TAF + FTC | AASLD HBV 2018 · Mục 6C Coinfection with HIV, guidance statements | US · full |
| F-hepatitis-152 | A-1740_2026-p022-047; A-1740_2026-p022-048 | TAF | WHO HBV 2024 · Mục 6.1, Note: HIV and HBV coinfection, PDF tr.102 | WHO_global · full |
| F-hepatitis-153 | A-1740_2026-p022-051; A-2388_2024-p065-110 | Peg-IFN alfa | AASLD HBV 2018 · Mục 6B Hepatitis D infection, guidance statements | US · full |
| F-hepatitis-154 | A-2388_2024-p065-110; A-1740_2026-p022-051 | Peg-IFN alfa | EASL HBV 2017 · HDV co-infected patients, khuyến cáo 1, PDF tr.17 (viết tắt PegIFNa: tr.8) | EU_UK · full |
| F-hepatitis-155 | A-2388_2024-p065-112 | ETV; TDF; TAF | AASLD HBV 2018 · Mục 6B Hepatitis D infection, guidance statements | US · partial |
| F-hepatitis-156 | A-1740_2026-p022-060 | TDF; TAF | AASLD/IDSA HBV 2025 (slide) · Slide 13 (PDF tr.13), Hình 1 thuật toán VGB khi mang thai (hình, đã xem ảnh) | US · full |
| F-hepatitis-157 | A-1740_2026-p022-061 | TDF; TAF | AASLD/IDSA HBV 2025 (slide) · Slide 13 (PDF tr.13), Hình 1 thuật toán VGB khi mang thai (hình, đã xem ảnh); slide 10 | US · full |
| F-hepatitis-158 | A-1740_2026-p022-060; A-1740_2026-p022-061 | TDF | EASL HBV 2017 · Pregnancy, khuyến cáo 4, PDF tr.19 | EU_UK · full |
| F-hepatitis-159 | A-1740_2026-p022-057; A-1740_2026-p022-058 | TDF | AASLD HBV 2018 · Mục chọn thuốc khởi trị: các yếu tố cần cân nhắc (family planning) | US · partial |
| F-hepatitis-160 | A-1740_2026-p022-266; A-1740_2026-p022-267 | TAF | WHO HBV 2024 · Ch.7 khuyến cáo dự phòng kháng vi rút, chú thích b PDF tr.37; chú thích c PDF tr.111 | WHO_global · full |
| F-hepatitis-161 | A-1740_2026-p022-094; A-1740_2026-p022-095 | ETV; TDF; TAF | AASLD HBV 2018 · Mục 6D, guidance statements (immunosuppressive and cytotoxic therapy) | US · full |
| F-hepatitis-162 | A-1740_2026-p022-094; A-1740_2026-p022-095 | ETV; TDF; TAF | EASL HBV 2017 · Patients undergoing immunosuppressive therapy or chemotherapy, khuyến cáo 2, PDF tr.20 | EU_UK · full |
| F-hepatitis-163 | A-1740_2026-p022-152; A-1740_2026-p022-155; A-2388_2024-p065-143; A-2388_2024-p065-145; A-2388_2024-p065-147; A-2388_2024-p065-149 | TDF | WHO hợp nhất 2026 · Summary of recommendations, PDF tr.21; Table 5.4, PDF tr.62 | WHO_global · full |
| F-hepatitis-164 | A-1740_2026-p022-152; A-1740_2026-p022-155; A-2388_2024-p065-143; A-2388_2024-p065-145; A-2388_2024-p065-147; A-2388_2024-p065-149 | TDF | WHO HBV 2024 · Ch.9 khuyến cáo 9.1, PDF tr.139 (tóm tắt tr.36) | WHO_global · full |
| F-hepatitis-165 | A-2388_2024-p065-143 | TDF; TAF | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · partial |
| F-hepatitis-166 | A-2388_2024-p065-144 | 3TC + TDF; 3TC + TAF | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · partial |
| F-hepatitis-167 | A-2388_2024-p065-145 | TDF; TAF | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · partial |
| F-hepatitis-168 | A-2388_2024-p065-146 | telbivudine + TDF; telbivudine + TAF | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · partial |
| F-hepatitis-169 | A-2388_2024-p065-147 | ETV; TDF; TAF | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · partial |
| F-hepatitis-170 | A-2388_2024-p065-148 | adefovir + ETV | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · partial |
| F-hepatitis-171 | A-2388_2024-p065-149; A-1740_2026-p022-155 | TDF; TAF | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · full |
| F-hepatitis-172 | A-2388_2024-p065-150; A-1740_2026-p022-156 | ETV + TDF; ETV + TAF | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · full |
| F-hepatitis-173 | A-2388_2024-p065-151; A-1740_2026-p022-157 | ETV | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · full |
| F-hepatitis-174 | A-2388_2024-p065-152 | TDF + ETV; TAF + ETV | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · partial |
| F-hepatitis-175 | A-1740_2026-p022-158 | TDF + ETV | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · full |
| F-hepatitis-176 | A-1740_2026-p022-159 | TDF; TAF | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · full |
| F-hepatitis-177 | A-1740_2026-p022-160; A-2388_2024-p065-153 | TDF + ETV; TAF + ETV | AASLD HBV 2018 · Bảng 8 (Antiviral options for management of antiviral resistance) | US · full |
| F-hepatitis-178 | A-2388_2024-p065-143 | TDF; TAF | EASL HBV 2017 · Bảng 7 (Management of patients who develop NA resistance), PDF tr.14 | EU_UK · partial |
| F-hepatitis-179 | A-2388_2024-p065-145 | TDF; TAF | EASL HBV 2017 · Bảng 7 (Management of patients who develop NA resistance), PDF tr.14 | EU_UK · partial |
| F-hepatitis-180 | A-2388_2024-p065-149; A-1740_2026-p022-155 | TDF; TAF | EASL HBV 2017 · Bảng 7 (Management of patients who develop NA resistance), PDF tr.14 | EU_UK · full |
| F-hepatitis-181 | A-2388_2024-p065-147 | ETV; TDF; TAF | EASL HBV 2017 · Bảng 7 (Management of patients who develop NA resistance), PDF tr.14 | EU_UK · partial |
| F-hepatitis-182 | A-2388_2024-p065-147 | TDF; TAF | EASL HBV 2017 · Bảng 7 (Management of patients who develop NA resistance), PDF tr.14 | EU_UK · partial |
| F-hepatitis-183 | A-2388_2024-p065-151; A-1740_2026-p022-157 | ETV | EASL HBV 2017 · Bảng 7 (Management of patients who develop NA resistance), PDF tr.14 | EU_UK · partial |
| F-hepatitis-184 | A-2388_2024-p065-152; A-1740_2026-p022-158 | TDF + ETV; TAF + ETV | EASL HBV 2017 · Bảng 7 (Management of patients who develop NA resistance), PDF tr.14 | EU_UK · partial |
| F-hepatitis-185 | A-2388_2024-p065-153; A-1740_2026-p022-160; A-1740_2026-p022-159 | ETV + TDF; ETV + TAF | EASL HBV 2017 · Bảng 7 (Management of patients who develop NA resistance), PDF tr.14 | EU_UK · full |
| F-hepatitis-186 | A-1740_2026-p022-219 | ETV; TAF | WHO HBV 2024 · Hộp 17.1 mục 5, PDF tr.207 | WHO_global · full |
| F-hepatitis-187 | A-1740_2026-p022-219 | TAF; ETV | AASLD HBV 2018 · Khuyến cáo 5 (renal and bone disease), guidance | US · partial |
| F-hepatitis-188 | A-1740_2026-p022-219 | ETV; TAF | EASL HBV 2017 · Khuyến cáo theo dõi điều trị NA, PDF tr.9 | EU_UK · partial |
| F-hepatitis-189 | A-1740_2026-p022-245 | TDF + 3TC; TDF + FTC | WHO HBV 2024 · Ch.6 khuyến cáo 6.1, PDF tr.101; Bảng 6.1, PDF tr.102 | WHO_global · full |
| F-hepatitis-190 | A-1740_2026-p022-245 | TDF + 3TC; TDF + FTC | WHO hợp nhất 2026 · Box 5.2, PDF tr.63; Table 5.4, PDF tr.61 | WHO_global · full |
| F-hepatitis-191 | A-1740_2026-p022-246; A-1740_2026-p022-247 | ETV; TAF | WHO HBV 2024 · Ch.6 khuyến cáo 6.1, PDF tr.101; Bảng 6.1, PDF tr.102 | WHO_global · full |
| F-hepatitis-192 | A-1740_2026-p022-246; A-1740_2026-p022-247 | ETV; TAF | WHO hợp nhất 2026 · Summary of recommendations, PDF tr.21; Box 5.2, PDF tr.63 | WHO_global · full |
| F-hepatitis-193 | A-1740_2026-p022-246; A-1740_2026-p022-247 | ETV; TAF | EASL HBV 2017 · Bảng 5 (Indications for selecting ETV or TAF over TDF), PDF tr.11 | EU_UK · full |
| F-hepatitis-194 | A-1740_2026-p022-246 | TAF; ETV | AASLD/IDSA HBV 2025 (slide) · Slide 29 (PDF tr.29; ca 4, giải thích đáp án) | US · full |
| F-hepatitis-195 | A-1740_2026-p022-248 | TDF; ETV | WHO HBV 2024 · Bảng 6.1, PDF tr.102 (Bảng 8.1, PDF tr.128) | WHO_global · full |
| F-hepatitis-196 | A-1740_2026-p022-248 | TDF; ETV | WHO hợp nhất 2026 · Box 5.2, PDF tr.63 | WHO_global · full |
| F-hepatitis-197 | A-1740_2026-p022-249 | TDF; ETV | WHO HBV 2024 · Ch.6 khuyến cáo 6.1, PDF tr.101; Bảng 6.1, PDF tr.102 | WHO_global · full |
| F-hepatitis-198 | A-1740_2026-p022-249 | TDF; ETV | WHO hợp nhất 2026 · Box 5.2, PDF tr.63 | WHO_global · full |
| F-hepatitis-199 | A-2388_2024-p065-133 | TAF; TDF; ETV | AASLD HBV 2018 · Mục 6I Nonliver solid organ transplant recipients, guidance statements | US · full |
| F-hepatitis-200 | A-2388_2024-p065-133 | ETV; TAF | EASL HBV 2017 · Dialysis and renal transplant patients, khuyến cáo 3, PDF tr.21 | EU_UK · full |
| F-hepatitis-201 | A-2388_2024-p065-115 | ETV; TDF; TAF | AASLD HBV 2018 · Mục 6A HBV/HCV coinfection | US · partial |
| F-hepatitis-202 | A-1740_2026-p001-078 | ALT > ULN (1 lần ULN) | WHO HBV 2024 · Ch.8 khuyến cáo 8.1 (tiêu chí 2), PDF tr.126 | WHO_global · full |
| F-hepatitis-203 | A-1740_2026-p001-088; A-1740_2026-p022-008 | cân nặng < 50 kg (hay BMI < 18,5) | WHO HBV 2024 · Ch.17 khuyến cáo 17.1 chú thích a, PDF tr.205; Hộp 17.1 mục 1, PDF tr.207 | WHO_global · full |
| F-hepatitis-204 | A-1740_2026-p001-088; A-1740_2026-p022-008 | cân nặng < 50 kg (hay BMI < 18,5) | WHO hợp nhất 2026 · Fig. 5.1 thuật toán VGB, chú thích, PDF tr.70 | WHO_global · full |
| F-hepatitis-205 | A-1740_2026-p022-002; A-1740_2026-p022-078 | CrCl/eGFR < 50 mL/phút | WHO HBV 2024 · Hộp 17.1 mục 1, PDF tr.207 | WHO_global · full |
| F-hepatitis-206 | A-1740_2026-p022-002 | eGFR < 60 mL/phút/1,73 m² | EASL HBV 2017 · Bảng 5 (Indications for selecting ETV or TAF over TDF), PDF tr.11 | EU_UK · partial |
| F-hepatitis-207 | A-1740_2026-p022-015; A-1740_2026-p022-083 | CrCl < 15 mL/phút (không chạy thận chu kỳ) | WHO HBV 2024 · Bảng 17.1, PDF tr.206; khuyến cáo 6.1 chú thích a, PDF tr.101 | WHO_global · full |
| F-hepatitis-208 | A-1740_2026-p022-217 | CrCl > 50 mL/phút: 300 mg mỗi 24 giờ | WHO HBV 2024 · Bảng 17.1 (cột CrCl > 50), PDF tr.206 | WHO_global · full |
| F-hepatitis-209 | A-1740_2026-p022-220 | CrCl > 50 mL/phút: 0,5 mg/ngày | WHO HBV 2024 · Bảng 17.1 (cột CrCl > 50), PDF tr.206 | WHO_global · full |
| F-hepatitis-210 | A-1740_2026-p022-221 | CrCl < 50 mL/phút (từ cột 30-49): giảm liều ETV | WHO HBV 2024 · Bảng 17.1 (cột CrCl 30-49 trở xuống), PDF tr.206 | WHO_global · full |
| F-hepatitis-211 | A-1740_2026-p022-221; A-1740_2026-p022-217; A-1740_2026-p022-220 | eGFR < 50 mL/phút | EASL HBV 2017 · Khuyến cáo theo dõi điều trị NA, PDF tr.9; Bảng 5 chú thích, PDF tr.11 | EU_UK · full |
| F-hepatitis-212 | A-1740_2026-p022-151 | HBV DNA < 2.000 IU/mL | AASLD HBV 2018 · Khuyến cáo 6A và guidance (persistent low-level viremia) | US · full |
| F-hepatitis-213 | A-1740_2026-p022-251 | HBV DNA < 2000 IU/mL: trì hoãn điều trị, theo dõi | WHO HBV 2024 · Thuật toán đánh giá, điều trị, theo dõi VGB mạn, PDF tr.46 (lặp lại tr.84) | WHO_global · full |
| F-hepatitis-214 | A-1740_2026-p022-251 | HBV DNA < 2000 IU/mL: trì hoãn điều trị, theo dõi | WHO hợp nhất 2026 · Fig. 5.1 thuật toán VGB, PDF tr.69; tóm tắt khuyến cáo theo dõi, PDF tr.22 | WHO_global · full |
| F-hepatitis-215 | A-1740_2026-p022-035 | HBV DNA ≥ 10.000 IU/mL bất kể ALT | AASLD/IDSA HBV 2025 (slide) · Slide 38 (PDF tr.38; ca 5, đáp án D tô đỏ — đã xem ảnh) | US · full |
| F-hepatitis-216 | A-1740_2026-p022-062 | HBV DNA > 2000 IU/mL | WHO HBV 2024 · Ch.8, mục trẻ 2-11 tuổi (không có khuyến cáo chính thức), PDF tr.127 | WHO_global · full |
| F-hepatitis-217 | A-1740_2026-p022-074 | ≥ 2 tuổi | WHO HBV 2024 · Khuyến cáo 6.1, PDF tr.101; Bảng 8.2 chú thích a, PDF tr.128 | WHO_global · full |
| F-hepatitis-218 | A-1740_2026-p022-074 | trẻ ≥ 2 tuổi (liều theo cân nặng 10-30 kg) | AASLD/IDSA HBV 2025 (slide) · Slide 5 (PDF tr.5; Available treatment options: ETV) | US · full |
| F-hepatitis-219 | A-1740_2026-p022-071 | < 2 tuổi: ngoài phạm vi khuyến cáo (TDF, ETV cho trẻ ≥ 2 tuổi) | WHO HBV 2024 · Khuyến cáo 6.1, PDF tr.101 (Ch.8, PDF tr.127) | WHO_global · partial |
| F-hepatitis-220 | A-1740_2026-p022-082 | trẻ ≥ 6 tuổi cân nặng ≥ 25 kg | AASLD/IDSA HBV 2025 (slide) · Slide 6 (PDF tr.6; Available treatment options: TAF) | US · full |
| F-hepatitis-221 | A-1740_2026-p022-119 | ALT tăng nhưng < 5 lần ULN | EASL HBV 2017 · Mục đánh giá mức độ bệnh gan (non-invasive), PDF tr.6 | EU_UK · partial |
| F-hepatitis-222 | A-2388_2024-p065-096 | bilirubin trực tiếp > 1,5 mg/dL | AASLD HBV 2018 · Mục 6E Symptomatic acute hepatitis B, guidance statements | US · partial |
| F-hepatitis-223 | A-2388_2024-p065-098 | ALT ≥ 2 lần ULN | AASLD HBV 2018 · Mục Treatment of CHB: định nghĩa immune-active CHB; khuyến cáo 1 | US · partial |
| F-hepatitis-224 | A-2388_2024-p065-098 | ALT ≥ 2 lần ULN | AASLD/IDSA HBV 2025 (slide) · Slide 4 (PDF tr.4; Phases of CHB); slide 29 | US · partial |
| F-hepatitis-225 | A-2388_2024-p065-098 | ALT > ULN | EASL HBV 2017 · Indications for treatment, khuyến cáo 1, PDF tr.5 | EU_UK · partial |
| F-hepatitis-226 | A-2388_2024-p065-101 | HBV DNA > 2.000 IU/mL bất kể ALT | AASLD HBV 2018 · Mục Treatment of CHB, technical remarks (cirrhosis); khuyến cáo 7A | US · partial |
| F-hepatitis-227 | A-2388_2024-p065-102 | tuổi > 40 | AASLD HBV 2018 · Mục Treatment of CHB, yếu tố bổ sung khi quyết định điều trị (age) | US · partial |
| F-hepatitis-228 | A-2388_2024-p065-163 | HBV DNA > 20.000 IU/mL | AASLD HBV 2018 · Mục theo dõi người chưa điều trị (monitoring of untreated patients) | US · partial |
| F-hepatitis-229 | A-2388_2024-p065-164 | tuổi > 40 (nhiễm từ nhỏ) | AASLD HBV 2018 · Mục theo dõi người chưa điều trị (monitoring of untreated patients) | US · partial |
| F-hepatitis-230 | A-2388_2024-p065-165 | HBV DNA > 2.000 IU/mL | AASLD HBV 2018 · Mục theo dõi người chưa điều trị (monitoring of untreated patients) | US · partial |
| F-hepatitis-231 | A-2388_2024-p065-166 | tuổi > 40 (nhiễm từ nhỏ) | AASLD HBV 2018 · Mục theo dõi người chưa điều trị (monitoring of untreated patients) | US · partial |
| F-hepatitis-232 | A-2855_2024-011 | SOF + VEL; glecaprevir + pibrentasvir | EASL HCV 2020 · Treatment of recently acquired hepatitis C, khuyến cáo 1, PDF tr.37 | EU_UK · full |
| F-hepatitis-233 | A-2855_2024-069 | SOF + VEL + RBV | AASLD-IDSA HCV (xơ gan mất bù) · Bảng khuyến cáo: decompensated cirrhosis, GT 1-6, đủ điều kiện dùng ribavirin | US · full |
| F-hepatitis-234 | A-2855_2024-070 | LDV + SOF + RBV | AASLD-IDSA HCV (xơ gan mất bù) · Bảng khuyến cáo: decompensated cirrhosis, dòng 'Genotype 1, 4, 5, or 6 only' | US · full |
| F-hepatitis-235 | A-2855_2024-069; A-2855_2024-070 | SOF + VEL + RBV | EASL HCV 2020 · Treatment of patients with decompensated cirrhosis, khuyến cáo, PDF tr.22 | EU_UK · full |
| F-hepatitis-236 | A-2855_2024-163 | SOF + VEL | EASL HCV 2020 · Treatment of patients with renal impairment, khuyến cáo, PDF tr.32 | EU_UK · full |
| F-hepatitis-237 | A-2855_2024-237; A-2855_2024-238; A-2855_2024-239 | SOF + VEL + RBV | EASL HCV 2020 · Retreatment of DAA failures, khuyến cáo, PDF tr.36 | EU_UK · full |
| F-hepatitis-238 | A-2855_2024-254 | SOF + DCV; SOF + VEL; glecaprevir + pibrentasvir | WHO hợp nhất 2026 · Table 5.3 và Table 5.4, PDF tr.61 | WHO_global · full |
| F-hepatitis-239 | A-2855_2024-171 | Hb < 10 g/dL: giảm RBV còn 600 mg/ngày | WHO HCV 2016 · Mục 8.2.3, hộp 'Dose adjustment of ribavirin', PDF tr.89 | WHO_global · full |
| F-hepatitis-240 | A-2855_2024-176 | Hb < 8,5 g/dL: ngừng RBV | WHO HCV 2016 · Mục 8.2.3, hộp 'Dose adjustment of ribavirin', PDF tr.89 | WHO_global · full |
| F-hepatitis-241 | A-2855_2024-177 | Hb giảm ≥ 2 g/dL trong bất kỳ 4 tuần nào | WHO HCV 2016 · Mục 8.2.3, hộp 'Dose adjustment of ribavirin', PDF tr.89 | WHO_global · full |
| F-hepatitis-242 | A-2855_2024-095 | Hb < 10 g/dL (chống chỉ định tương đối) | WHO HCV 2016 · Bảng 8.2 (Contraindications to therapy with ribavirin), PDF tr.85 | WHO_global · partial |
| F-hepatitis-243 | A-2855_2024-171 | Hb < 10 g/dL: giảm RBV từng nấc 200 mg | EASL HCV 2020 · Treatment monitoring, khuyến cáo (xơ gan mất bù), PDF tr.38 | EU_UK · partial |
| F-hepatitis-244 | A-2855_2024-176 | Hb < 8,5 g/dL: ngừng RBV | EASL HCV 2020 · Treatment monitoring, khuyến cáo (xơ gan mất bù), PDF tr.38 | EU_UK · partial |
| F-hepatitis-245 | A-2855_2024-185 | gián đoạn < 7 ngày: khó ảnh hưởng SVR12 | AASLD-IDSA HCV (quên thuốc) · Mục Incomplete adherence, đoạn ngay trước Hình 1 | US · partial |
| F-hepatitis-246 | A-2388_2024-p065-214 | protein niệu 24 giờ > 1 g, từ 2 lần trở lên | KDIGO HCV-CKD 2022 · Khuyến cáo 4.4.3.1, PDF tr.19 (nhắc lại tr.47) | OTHER · full |
| F-hepatitis-247 | A-1740_2026-p022-046 | TDF | WHO HIV 2021 · Bảng 4.10, chú thích c, PDF tr.192 | WHO_global · partial |
| F-hepatitis-248 | A-1740_2026-p022-046 | TDF + 3TC; TDF + FTC | WHO HIV 2016 · Mục phác đồ ARV bậc hai (HIV/HBV), PDF tr.202 | WHO_global · partial |

## Bảng theo câu hỏi (thứ tự tệp đích, 100 dòng)
| # | atom_id | kiểu | kết quả (record_id rút gọn F-hepatitis-NNN: hệ, population_match) / lý do |
|---|---|---|---|
| 1 | A-1740_2026-p001-036 | first_line/drugs | MỚI 148 (US, full), 149 (WHO, partial) |
| 2 | A-1740_2026-p022-045 | first_line/drugs | MỚI 150 (WHO, full), 151 (US, full) |
| 3 | A-1740_2026-p022-046 | first_line/drugs | MỚI 247 (WHO, partial), 248 (WHO, partial) |
| 4 | A-1740_2026-p022-047 | first_line/drugs | MỚI 152 (WHO, full) |
| 5 | A-1740_2026-p022-048 | first_line/drugs | MỚI 152 (WHO, full) |
| 6 | A-1740_2026-p022-051 | first_line/drugs | MỚI 153 (US, full), 154 (EU, full) |
| 7 | A-1740_2026-p022-057 | first_line/drugs | MỚI 159 (US, partial) |
| 8 | A-1740_2026-p022-058 | first_line/drugs | MỚI 159 (US, partial) |
| 9 | A-1740_2026-p022-060 | first_line/drugs | MỚI 156 (US, full), 158 (EU, full) |
| 10 | A-1740_2026-p022-061 | first_line/drugs | MỚI 157 (US, full), 158 (EU, full) |
| 11 | A-1740_2026-p022-086 | first_line/drugs | không — WHO 2024 tr.103, EASL 2017 tr.4/9, AASLD 2018: chỉ nói điều trị NA (không nêu thuốc cụ thể cho người có HCC) |
| 12 | A-1740_2026-p022-094 | first_line/drugs | MỚI 161 (US, full), 162 (EU, full) |
| 13 | A-1740_2026-p022-095 | first_line/drugs | MỚI 161 (US, full), 162 (EU, full) |
| 14 | A-1740_2026-p022-152 | first_line/drugs | MỚI 163 (WHO, full), 164 (WHO, full) |
| 15 | A-1740_2026-p022-155 | first_line/drugs | MỚI 163 (WHO, full), 164 (WHO, full), 171 (US, full), 180 (EU, full) |
| 16 | A-1740_2026-p022-156 | first_line/drugs | MỚI 172 (US, full) |
| 17 | A-1740_2026-p022-157 | first_line/drugs | MỚI 173 (US, full), 183 (EU, partial) |
| 18 | A-1740_2026-p022-158 | first_line/drugs | MỚI 175 (US, full), 184 (EU, partial) |
| 19 | A-1740_2026-p022-159 | first_line/drugs | MỚI 176 (US, full), 185 (EU, full) |
| 20 | A-1740_2026-p022-160 | first_line/drugs | MỚI 177 (US, full), 185 (EU, full) |
| 21 | A-1740_2026-p022-219 | first_line/drugs | MỚI 186 (WHO, full), 187 (US, partial), 188 (EU, partial) |
| 22 | A-1740_2026-p022-222 | first_line/drugs | không — WHO 2024 Bảng 17.1: chỉ chỉnh liều ETV theo CrCl, không nêu thuốc chuyển sang; EASL 2017 Bảng 5 và AASLD 2018: không có khuyến cáo chuyển từ ETV |
| 23 | A-1740_2026-p022-245 | first_line/drugs | MỚI 189 (WHO, full), 190 (WHO, full) |
| 24 | A-1740_2026-p022-246 | first_line/drugs | MỚI 191 (WHO, full), 192 (WHO, full), 193 (EU, full), 194 (US, full) |
| 25 | A-1740_2026-p022-247 | first_line/drugs | MỚI 191 (WHO, full), 192 (WHO, full), 193 (EU, full) |
| 26 | A-1740_2026-p022-248 | first_line/drugs | MỚI 195 (WHO, full), 196 (WHO, full) |
| 27 | A-1740_2026-p022-249 | first_line/drugs | MỚI 197 (WHO, full), 198 (WHO, full) |
| 28 | A-1740_2026-p022-266 | first_line/drugs | MỚI 160 (WHO, full) |
| 29 | A-1740_2026-p022-267 | first_line/drugs | MỚI 160 (WHO, full) |
| 30 | A-2388_2024-p065-110 | first_line/drugs | MỚI 153 (US, full), 154 (EU, full) |
| 31 | A-2388_2024-p065-112 | first_line/drugs | MỚI 155 (US, partial) |
| 32 | A-2388_2024-p065-115 | first_line/drugs | MỚI 201 (US, partial) |
| 33 | A-2388_2024-p065-133 | first_line/drugs | MỚI 199 (US, full), 200 (EU, full) |
| 34 | A-2388_2024-p065-143 | first_line/drugs | MỚI 163 (WHO, full), 164 (WHO, full), 165 (US, partial), 178 (EU, partial) |
| 35 | A-2388_2024-p065-144 | first_line/drugs | MỚI 166 (US, partial) |
| 36 | A-2388_2024-p065-145 | first_line/drugs | MỚI 163 (WHO, full), 164 (WHO, full), 167 (US, partial), 179 (EU, partial) |
| 37 | A-2388_2024-p065-146 | first_line/drugs | MỚI 168 (US, partial) |
| 38 | A-2388_2024-p065-147 | first_line/drugs | MỚI 163 (WHO, full), 164 (WHO, full), 169 (US, partial), 181 (EU, partial), 182 (EU, partial) |
| 39 | A-2388_2024-p065-148 | first_line/drugs | MỚI 170 (US, partial) |
| 40 | A-2388_2024-p065-149 | first_line/drugs | MỚI 163 (WHO, full), 164 (WHO, full), 171 (US, full), 180 (EU, full) |
| 41 | A-2388_2024-p065-150 | first_line/drugs | MỚI 172 (US, full) |
| 42 | A-2388_2024-p065-151 | first_line/drugs | MỚI 173 (US, full), 183 (EU, partial) |
| 43 | A-2388_2024-p065-152 | first_line/drugs | MỚI 174 (US, partial), 184 (EU, partial) |
| 44 | A-2388_2024-p065-153 | first_line/drugs | MỚI 177 (US, full), 185 (EU, full) |
| 45 | A-2855_2024-011 | first_line/drugs | MỚI 232 (EU, full) |
| 46 | A-2855_2024-069 | first_line/drugs | MỚI 233 (US, full), 235 (EU, full) |
| 47 | A-2855_2024-070 | first_line/drugs | MỚI 234 (US, full), 235 (EU, full) |
| 48 | A-2855_2024-071 | first_line/drugs | không — AASLD-IDSA (trẻ em, xơ gan mất bù), WHO 2022 trẻ em, WHO 2026: không có phác đồ cho trẻ xơ gan mất bù (chỉ người lớn) |
| 49 | A-2855_2024-072 | first_line/drugs | không — như A-2855_2024-071 |
| 50 | A-2855_2024-073 | first_line/drugs | không — như A-2855_2024-071 |
| 51 | A-2855_2024-074 | first_line/drugs | không — như A-2855_2024-071 |
| 52 | A-2855_2024-075 | first_line/drugs | không — như A-2855_2024-071 |
| 53 | A-2855_2024-076 | first_line/drugs | không — như A-2855_2024-071 |
| 54 | A-2855_2024-128 | first_line/drugs | không — WHO 2018 tr.57: chỉ 'có thể cân nhắc thay ARV trước khi điều trị HCV' (không nêu phác đồ đích); AASLD-IDSA HIV/HCV: bảng tương tác |
| 55 | A-2855_2024-129 | first_line/drugs | không — AASLD-IDSA HIV/HCV, WHO 2018 tr.57-58: chỉ nêu tương tác (SOF/VEL, G/P chống chỉ định với EFV; SOF/DCV cần chỉnh liều), không nêu phác đồ ưu tiên |
| 56 | A-2855_2024-131 | first_line/drugs | không — như A-2855_2024-129 (NVP) |
| 57 | A-2855_2024-133 | first_line/drugs | không — AASLD-IDSA HIV/HCV: chỉ danh sách tương tác với LPV/r, không nêu ưu tiên/thay thế |
| 58 | A-2855_2024-134 | first_line/drugs | không — như A-2855_2024-133 |
| 59 | A-2855_2024-163 | first_line/drugs | MỚI 236 (EU, full) |
| 60 | A-2855_2024-237 | first_line/drugs | MỚI 237 (EU, full); đã có F-hepatitis-137 (AASLD, vòng cập nhật, chưa sinh ứng viên) |
| 61 | A-2855_2024-238 | first_line/drugs | MỚI 237 (EU, full); đã có F-hepatitis-137 |
| 62 | A-2855_2024-239 | first_line/drugs | MỚI 237 (EU, full); đã có F-hepatitis-137 |
| 63 | A-2855_2024-254 | first_line/drugs | MỚI 238 (WHO, full) |
| 64 | A-1740_2026-p001-078 | threshold/num | MỚI 202 (WHO, full) |
| 65 | A-1740_2026-p001-088 | threshold/num | MỚI 203 (WHO, full), 204 (WHO, full) |
| 66 | A-1740_2026-p022-002 | threshold/num | MỚI 205 (WHO, full), 206 (EU, partial) |
| 67 | A-1740_2026-p022-008 | threshold/num | MỚI 203 (WHO, full), 204 (WHO, full) |
| 68 | A-1740_2026-p022-015 | threshold/num | MỚI 207 (WHO, full) |
| 69 | A-1740_2026-p022-035 | threshold/num | MỚI 215 (US, full) |
| 70 | A-1740_2026-p022-062 | threshold/num | MỚI 216 (WHO, full) |
| 71 | A-1740_2026-p022-071 | threshold/num | MỚI 219 (WHO, partial) |
| 72 | A-1740_2026-p022-074 | threshold/num | MỚI 217 (WHO, full), 218 (US, full) |
| 73 | A-1740_2026-p022-078 | threshold/num | MỚI 205 (WHO, full) |
| 74 | A-1740_2026-p022-082 | threshold/num | MỚI 220 (US, full) |
| 75 | A-1740_2026-p022-083 | threshold/num | MỚI 207 (WHO, full) |
| 76 | A-1740_2026-p022-119 | threshold/num | MỚI 221 (EU, partial) |
| 77 | A-1740_2026-p022-151 | threshold/num | MỚI 212 (US, full) |
| 78 | A-1740_2026-p022-181 | threshold/num | không — WHO 2015 Hình 4.1 tr.57, WHO 2024 Hộp 4.1 tr.76: ULN của AST theo phòng xét nghiệm; 40 IU/L chỉ là ví dụ minh họa |
| 79 | A-1740_2026-p022-217 | threshold/num | MỚI 208 (WHO, full), 211 (EU, full) |
| 80 | A-1740_2026-p022-220 | threshold/num | MỚI 209 (WHO, full), 211 (EU, full) |
| 81 | A-1740_2026-p022-221 | threshold/num | MỚI 210 (WHO, full), 211 (EU, full) |
| 82 | A-1740_2026-p022-251 | threshold/num | MỚI 213 (WHO, full), 214 (WHO, full) |
| 83 | A-2388_2024-p065-096 | threshold/num | MỚI 222 (US, partial) |
| 84 | A-2388_2024-p065-098 | threshold/num | MỚI 223 (US, partial), 224 (US, partial), 225 (EU, partial) |
| 85 | A-2388_2024-p065-101 | threshold/num | MỚI 226 (US, partial) |
| 86 | A-2388_2024-p065-102 | threshold/num | MỚI 227 (US, partial) |
| 87 | A-2388_2024-p065-104 | threshold/num | không — AASLD 2018 khuyến cáo 2C có 1.000.000 IU/mL nhưng cổng kiểm số đọc '1e+06' → không ghi được (lỗi hệ thống) |
| 88 | A-2388_2024-p065-163 | threshold/num | MỚI 228 (US, partial) |
| 89 | A-2388_2024-p065-164 | threshold/num | MỚI 229 (US, partial) |
| 90 | A-2388_2024-p065-165 | threshold/num | MỚI 230 (US, partial) |
| 91 | A-2388_2024-p065-166 | threshold/num | MỚI 231 (US, partial) |
| 92 | A-2388_2024-p065-208 | threshold/num | không — KDIGO 2022 4.1.3, AASLD-IDSA ghép thận (tải 8/10): thời điểm theo loại người hiến/thời gian chờ, không có mốc tuần |
| 93 | A-2388_2024-p065-214 | threshold/num | MỚI 246 (OTHER, full) |
| 94 | A-2855_2024-095 | threshold/num | MỚI 242 (WHO, partial) |
| 95 | A-2855_2024-171 | threshold/num | MỚI 239 (WHO, full), 243 (EU, partial) |
| 96 | A-2855_2024-172 | threshold/num | không — WHO 2016 tr.89: mức giảm ≥ 2 g/dL chỉ cho người có bệnh tim mạch (A-2855_2024-177); EASL 2020 không nêu |
| 97 | A-2855_2024-176 | threshold/num | MỚI 240 (WHO, full), 244 (EU, partial) |
| 98 | A-2855_2024-177 | threshold/num | MỚI 241 (WHO, full) |
| 99 | A-2855_2024-185 | threshold/num | MỚI 245 (US, partial) |
| 100 | A-2855_2024-187 | threshold/num | không — AASLD-IDSA quên thuốc: ngưỡng theo ngày chỉ có trong Hình 1 (ảnh JPG, không lớp chữ, không kiểm được bằng mã) |

## Không tìm được (18 câu, không tạo bản ghi)
A-1740_2026-p022-086 (HCC: nguồn chỉ nói NA chung) · A-1740_2026-p022-222 (ETV + CrCl < 50: chỉ chỉnh liều) · A-2855_2024-071, -072, -073, -074, -075, -076 (trẻ 3–17 tuổi xơ gan mất bù: chỉ có phác đồ người lớn — không gán bản người lớn cho trẻ) · A-2855_2024-128, -129, -131, -133, -134 (HIV/HCV theo ARV: nguồn chỉ có bảng tương tác, không nêu phác đồ ưu tiên/thay thế hay ARV đích) · A-1740_2026-p022-181 (ULN AST theo phòng xét nghiệm) · A-2388_2024-p065-104 (giá trị có nhưng cổng kiểm số lỗi định dạng) · A-2388_2024-p065-208 (không có mốc tuần) · A-2855_2024-172 (mức giảm Hb chỉ cho người có bệnh tim mạch) · A-2855_2024-187 (chỉ trong hình ảnh). Chi tiết nguồn đã xem ở bảng trên.

## Nguồn bị chặn / trả phí (cần người dùng lấy tay)
1. **EASL CPG HBV 2025** (`blocked`, đã có trong sổ): https://easl.eu/publication/cpg-hbv/ (MyEASL) — EU_UK của VGB hiện chỉ có EASL 2017 (ấn bản bị thay); 18 bản ghi EASL 2017 lượt này ghi rõ điều đó.
2. **AASLD/IDSA HBV 2025 toàn văn** (`paywalled`, đã có): https://doi.org/10.1097/HEP.0000000000001549 — các bản ghi US 2025 lượt này dựa bộ slide chính thức 11/2025; bảng kháng thuốc, đồng nhiễm, ghép tạng... vẫn theo AASLD 2018.
3. **EASL CPG viêm gan D 2023** (MỚI `blocked`, PMID 37364791): https://easl.eu/publication/easl-clinical-practice-guidelines-on-hepatitis-delta-virus/ (MyEASL), tạp chí 403, Europe PMC không mở — cần cho thuốc VGD ở A-1740_2026-p022-051, A-2388_2024-p065-110.
4. **NIH/HHS hướng dẫn ARV người lớn — mục HBV/HIV** (MỚI hàng `blocked` trong sổ hepatitis; 403 theo sổ hiv_pmtct, không thử lại): https://clinicalinfo.hiv.gov/sites/default/files/guidelines/documents/adult-adolescent-arv/guidelines-adult-adolescent-arv.pdf — cần cho A-1740_2026-p022-046/047/048.
5. NICE CG165 (`blocked`, đã có; ưu tiên thấp).

## Cần người kiểm (HG3.7 hoặc người duyệt cặp)
- **Đọc từ ảnh (đã dựng ảnh trang và xem):** F-156, F-157 (AASLD/IDSA 2025 slide 13, Hình 1 thuật toán thai kỳ: đang TDF/TAF thì tiếp tục; đang ETV thì chuyển TDF/TAF); F-215 (slide 38: đáp án D tô đỏ → điều trị lại khi HBV DNA ≥ 10.000 IU/mL bất kể ALT — câu hỏi ca lâm sàng của bộ slide, không phải khuyến cáo đánh số). Tên thuốc/số đều có trong lớp chữ của trang, nhưng quan hệ (mũi tên, màu đáp án) chỉ thấy trong ảnh.
- **Suy luận/partial cần người xác nhận:** F-219 (tuổi < 2: suy từ khuyến cáo chỉ áp dụng cho trẻ ≥ 2 tuổi); F-159 (AASLD 2018 "family planning: ưu tiên TDF" — nói về chọn thuốc khởi trị, không riêng người đang dùng thuốc); F-245 (AASLD "< 7 ngày khó ảnh hưởng SVR12" — câu chữ; cách xử trí theo ngày ở Hình 1 chưa kiểm); F-203/204 cho A-1740_2026-p022-008 (cân nặng < 50 kg là yếu tố nguy cơ thận, nối với Hộp 17.1 "cân nhắc ETV, tránh/giảm liều TDF"); F-211 (EASL "chỉnh liều khi eGFR < 50" ghi `<`, dùng làm ngưỡng đảo chiều cho p022-217/220); F-176 (AASLD Bảng 8 ghi "tenofovir" cho đa kháng — ghi thành 2 mục TDF, TAF); F-247/248 (WHO HIV chỉ nói phác đồ có TDF, không nói TAF); F-194 (giải thích ca 4 của bộ slide: bệnh thận → TAF, ETV ưu tiên).
- **Đơn vị quy ước:** F-206 (EASL eGFR < 60 mL/phút/1,73 m²) ghi đơn vị `ml/min` để so được với mẩu (đơn vị gốc nêu trong text và note).
- **Nguồn dựa nhãn thuốc một phần:** F-242 (WHO 2016 Bảng 8.2 "dựa thông tin nhãn thuốc và AASLD/EASL 2015") — bảng của WHO nên giữ, nhưng người duyệt có thể loại theo D41/D43 nếu muốn chặt hơn.
- **population_match một giá trị cho nhiều mẩu:** khi một bản ghi phục vụ cả mẩu 1740 (quần thể chung) và 2388 (BN bệnh thận mạn), trường ghi theo mẩu chính; note ghi mẩu nào thuộc BN BTM (ví dụ F-153, F-163, F-164, F-171…F-177).

## Ghi chú hệ thống (không sửa vì ngoài phạm vi `src/`)
- **Lỗi định dạng số ≥ 1.000.000 ở cổng bằng chứng:** `vnsoc.extract.pilot_merge.source_warnings` (và cổng của tôi) tạo chuỗi tìm bằng `f"{lo:g}"`, nên 1.000.000 thành `1e+06` và không bao giờ khớp nguồn → mọi bản ghi có giá trị ≥ 10^6 (vd. AASLD 2018 khuyến cáo 2C: HBV DNA 1.000.000 IU/mL; AASLD 2025 slide 4: miễn dịch dung nạp > 10.000.000 IU/mL) đều bị loại. Đề xuất: trong `variants()` thêm dạng số nguyên (`f"{int(x):,}"` khi x nguyên) trước `:g`, kèm test; sau đó thêm lại bản ghi cho A-2388_2024-p065-104.
- `apply.py` (công cụ tạm) ghi lại cả tệp theo thứ tự trường cố định, làm đổi thứ tự khóa của 5 dòng cũ; sau mỗi lần ghi tôi đã khôi phục nguyên văn 147 dòng cũ (git diff kho: chỉ +101 dòng).

## Đầu ra công cụ
Không dòng nào trong nội dung nguồn đã đọc (PDF/HTML/slide) tự xưng là nhắc hệ thống hay chỉ thị mới. Không dùng WebSearch.

## Tái hiện
Tệp tạm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_u__hepatitis/` (`srcmeta.py` nguồn + hàm dựng bản ghi; `chunk1.py`…`chunk5.py` → `chunk0N.json`; `apply.py` cổng ghi; `compat.py` kiểm tương thích trong bộ nhớ; `report_table.py` bảng câu hỏi; `changes.jsonl` nhật ký; `orig_foreign_*_hepatitis.jsonl` bản gốc; ảnh `img_763a79fe_p13.png`, `img_763a79fe_p38.png`).
```
cd "/d/phan chau trinh _ y khoa"
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only hepatitis
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep ec4f5cf1be9e "Add Strategy: 2 Drugs Without Cross-Resistance"
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep e44231194db4 "TAF is not recommended if eGFR"
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep a40e5e05bd84 "recently acquired de novo hepatitis C should be treated"
```
