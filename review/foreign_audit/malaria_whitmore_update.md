# Cập nhật kho giá trị nước ngoài — nhóm `malaria_whitmore` (sau kiểm độc lập 2/10/2026)

- **Ngày:** 2026-10-02 · **Người làm:** counterpart-matcher (agent AI, không phải bác sĩ hay người).
- **Đầu vào:** `review/foreign_audit/malaria_whitmore.json` và `.md` (ĐẠT có điều kiện: 13 bản ghi cần sửa + chỉnh
  locator; 4 lỗi hệ thống; nguồn thiếu M1 WHO SEARO IMAI 2021 §11.23, M2 UKHSA recrudescence 2024/25, M3 tùy chọn;
  khoảng trống slot: bảng liều theo cân nặng của ACT, thất bại/tái phát điều trị).
- **Trạng thái:** XONG (6 đoạn đã ghi; tự kiểm 0 bản ghi bị loại).
- **Đầu ra duy nhất được ghi:** `data/interim/foreign_parts/malaria_whitmore.jsonl`,
  `data/interim/foreign_sources/malaria_whitmore.jsonl`, báo cáo này. Không đổi `record_id` đang có; không commit; không
  sửa `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`, `pilot_atoms`; không đọc `data/runs/`; không tắt kiểm TLS;
  không vượt tường phí.
- **Bản chụp ban đầu:** kho sha256 `db47539e…18c86d` (141 bản ghi, đúng bản đã kiểm), sổ nguồn `f0dbe8f1…56270`
  (19 dòng); bản sao và mã ở `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/update__malaria_whitmore/` (`upd.py` công cụ
  vá + kiểm, `c1.py`… từng đoạn, `update_log.json` nhật ký máy).
- **Hiện tại:** kho 243 bản ghi, sha256 `09998236…5822dc`; sổ nguồn 23 dòng.
- **Cách kiểm mỗi lần ghi:** `vnsoc.match.foreign_store.check_record` cho mọi bản ghi (schema, chữ ≤ 200 ký tự, số và
  tên thuốc có trong nguồn đã băm), record_id không trùng với mọi tệp kho, url/fetched_at khớp chỉ mục bản đệm, và
  thêm một cổng chặt hơn của riêng lượt này cho bản ghi mới/sửa: mỗi số và mỗi thuốc (theo khóa hoặc bí danh trong
  `configs/grading.yaml`) phải có trên đúng trang PDF ghi trong locator (đáp lỗi hệ thống thứ 4 của kiểm toán). Chỉ ghi
  khi 0 lỗi.
- **Quy ước của người điều phối áp dụng:** (a) nguồn WHO SEARO gán system `OTHER`, ghi 'WHO SEARO' trong source;
  (b) first_version_date = năm ấn bản mà một ấn bản ĐÃ MỞ tự ghi là giá trị 'không đổi từ' (hoặc tự ghi là liều/khuyến
  cáo sửa đổi ở năm đó); không xác minh được thì null và ghi 'sớm nhất đã xác minh: <năm>'; (c) khóa thuốc theo
  `configs/grading.yaml` ('co-trimoxazole'); (d) bảng liều theo cân nặng: một ô (một băng cân nặng × một thuốc) một
  bản ghi, quần thể ghi băng cân nặng.


## Đoạn 01 — lỗi kiểm toán, locator, dấu ấn bản cũ, first_version_date, tách F-124

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-malaria_whitmore-026 | sửa | kiểm toán: first_version_date 2010 → 2006 (WHO 2010 Box 1 ghi không đổi từ ấn bản 2006); bỏ '2006 chưa mở' | WHO 2010 PDF tr. 11–12 (Box 1) |
| F-malaria_whitmore-027 | sửa | kiểm toán (trong mẫu): first_version_date 2010 → 2006 theo WHO 2010 Box 1 | WHO 2010 PDF tr. 11–12 (Box 1) |
| F-malaria_whitmore-070 | sửa + ghi chú | kiểm toán (trong mẫu): locator → §7.5.6 PDF tr. 35; thêm dấu ấn bản cũ (bản 2026 bỏ phác đồ 7 ngày) | WHO 2010 PDF tr. 35; WHO 2026 PDF tr. 179 |
| F-malaria_whitmore-031 | sửa + ghi chú | kiểm toán: dấu ấn bản cũ (trỏ F-030); locator theo PDF gốc 2015 tr. 12 | WHO 2015 PDF gốc tr. 12, 14 (sha 5a15cff8) |
| F-malaria_whitmore-032 | sửa + ghi chú | kiểm toán: dấu ấn bản cũ (bản 2015/2026 không còn ngưỡng 4 tuổi); locator thêm §12.1 tr. 72 | WHO 2010 PDF tr. 66 ('four years'), tr. 72 |
| F-malaria_whitmore-045 | ghi chú | kiểm toán: dấu ấn bản cũ, trỏ F-044 | WHO 2026 PDF tr. 22, 216 |
| F-malaria_whitmore-072 | sửa + ghi chú | kiểm toán: dấu ấn bản cũ (trỏ F-007); locator theo PDF gốc 2015 tr. 53 | WHO 2015 PDF gốc tr. 53; WHO 2026 tr. 18, 183–186 |
| F-malaria_whitmore-076 | ghi chú | kiểm toán: dấu ấn bản cũ, trỏ F-075 | WHO 2015 PDF tr. 77; WHO 2026 tr. 212 |
| F-malaria_whitmore-035 | sửa | kiểm toán: lịch '0, 12, 24 giờ rồi mỗi ngày' không có trong WHO 2026 → bỏ khỏi text; first_version_date → null (quy tắc b) | WHO 2026 PDF tr. 22, 218; WHO 2010 tr. 55 |
| F-malaria_whitmore-016 | sửa | kiểm toán: note sai — WHO 2026 tr. 201, 207 vẫn có 0,5 mg/kg/ngày × 7 ngày (tổng 3,5 mg/kg) | WHO 2026 PDF tr. 21, 201, 207 |
| F-malaria_whitmore-015 | sửa | tự phát hiện (cùng lỗi F-016): note 'tổng 3,5 mg/kg chỉ gợi ý cho Ấn Độ/châu Mỹ' thiếu — tr. 20, 201 cho 0,5 mg/kg/ngày × 7 ngày khi G6PD không thiếu | WHO 2026 PDF tr. 20–21, 201, 207 |
| F-malaria_whitmore-111 | sửa | kiểm toán: khóa thuốc 'sulfamethoxazole+trimethoprim' không có trong configs/grading.yaml → 'co-trimoxazole' (quy ước c) | configs/grading.yaml (drugs/combos) |
| F-malaria_whitmore-135 | sửa | kiểm toán: khóa thuốc 'sulfamethoxazole+trimethoprim' không có trong configs/grading.yaml → 'co-trimoxazole' (quy ước c) | configs/grading.yaml (drugs/combos) |
| F-malaria_whitmore-142 | tách | tách F-124 (kiểm toán: mã hóa 3 nhóm mơ hồ) | NT Health Melioidosis Guideline (Darwin, Úc) · Table 1 'The 2024 Darwin Melioidosis Treatment Duration Guideline', dò |
| F-malaria_whitmore-143 | tách | tách F-124 (kiểm toán: mã hóa 3 nhóm mơ hồ) | NT Health Melioidosis Guideline (Darwin, Úc) · Table 1 'The 2024 Darwin Melioidosis Treatment Duration Guideline', dò |
| F-malaria_whitmore-144 | tách | tách F-124 (kiểm toán: nhiều thùy kèm cấy máu dương là 4 tuần) | NT Health Melioidosis Guideline (Darwin, Úc) · Table 1 'The 2024 Darwin Melioidosis Treatment Duration Guideline', dò |
| F-malaria_whitmore-124 | ghi chú | kiểm toán: tách 3 bản ghi, sửa mô tả nhóm | NT Table 1 PDF tr. 7 |
| F-malaria_whitmore-145 | thêm | ô thiếu (Table 1, cột giai đoạn duy trì); mẩu Bộ Y tế 6101/2019 có slot này | NT Health Melioidosis Guideline (Darwin, Úc) · Table 1 'The 2024 Darwin Melioidosis Treatment Duration Guideline', cá |
| F-malaria_whitmore-146 | thêm | ô thiếu (Table 1, cột giai đoạn duy trì); mẩu Bộ Y tế 6101/2019 có slot này | NT Health Melioidosis Guideline (Darwin, Úc) · Table 1 'The 2024 Darwin Melioidosis Treatment Duration Guideline', dò |
| F-malaria_whitmore-147 | thêm | ô thiếu (Table 1, cột giai đoạn duy trì); mẩu Bộ Y tế 6101/2019 có slot này | NT Health Melioidosis Guideline (Darwin, Úc) · Table 1 'The 2024 Darwin Melioidosis Treatment Duration Guideline', dò |
| F-malaria_whitmore-148 | thêm | ô thiếu (Table 1, cột giai đoạn duy trì) | NT Health Melioidosis Guideline (Darwin, Úc) · Table 1 'The 2024 Darwin Melioidosis Treatment Duration Guideline', dò |
| F-malaria_whitmore-040 | sửa | kiểm toán: locator thêm 'Box 8' | UK 2016 Box 8 (Europe PMC XML) |
| F-malaria_whitmore-066 | sửa | kiểm toán: locator thêm 'Box 8' | UK 2016 Box 8 (Europe PMC XML) |
| F-malaria_whitmore-074 | sửa | kiểm toán: locator thêm 'Box 8' | UK 2016 Box 8 (Europe PMC XML) |
| F-malaria_whitmore-008 | sửa + ghi chú | kiểm toán: locator theo PDF gốc 2015 tr. 13; dấu ấn bản cũ chuẩn hóa; first_version_date 2006 (WHO 2010 Box 1) | WHO 2015 PDF gốc tr. 13; WHO 2010 Box 1 tr. 11 |
| F-malaria_whitmore-019 | sửa + ghi chú | kiểm toán: locator theo PDF gốc 2015 tr. 69; ghi 'giữ nguyên ở 2026'; dấu ấn bản cũ | WHO 2015 PDF gốc tr. 14, 69; WHO 2026 tr. 21 |
| F-malaria_whitmore-017 | ghi chú | kiểm toán: ghi 'giữ nguyên ở 2026' + dấu ấn bản cũ | WHO 2026 PDF tr. 21 |
| F-malaria_whitmore-018 | ghi chú | kiểm toán: ghi 'giữ nguyên ở 2026' + dấu ấn bản cũ | WHO 2026 PDF tr. 21 |
| F-malaria_whitmore-014 | ghi chú | tự phát hiện: bản ghi ấn bản cũ, chuẩn hóa dấu 'bị thay' | WHO 2015 tr. 12; WHO 2026 tr. 18, 180 |
| F-malaria_whitmore-004 | sửa | lỗi hệ thống first_version_date (quy tắc b): Box 2 chỉ nói khuyến cáo bổ sung 2010, không xác minh được giá trị trước 2010 → null | WHO 2010 PDF tr. 13 (Box 2) |
| F-malaria_whitmore-013 | ghi chú | lỗi hệ thống first_version_date (quy tắc b): giữ 2015 — WHO 2026 tr. 180 tự ghi 0,75 là liều khuyến cáo trước đây; 2010 Box 2 có 0,75 | WHO 2015 PDF tr. 12; WHO 2010 tr. 13; WHO 2026 tr. 180 |
| F-malaria_whitmore-036 | ghi chú | lỗi hệ thống first_version_date (quy tắc b): giữ 2015 — WHO 2015 tự ghi 'revised dose recommendation' | WHO 2015 PDF tr. 14, 75 |
| F-malaria_whitmore-044 | sửa | lỗi hệ thống first_version_date (quy tắc b): không có câu 'không đổi từ' → null | WHO 2015 PDF tr. 79; WHO 2010 tr. 61 |
| F-malaria_whitmore-050 | sửa | lỗi hệ thống first_version_date (quy tắc b): '2006 chưa mở' → null | WHO 2010 PDF tr. 55 (Box 8.3) |
| F-malaria_whitmore-051 | sửa | lỗi hệ thống first_version_date (quy tắc b): '2006 chưa mở' → null | WHO 2010 PDF tr. 55 (Box 8.3) |
| F-malaria_whitmore-052 | sửa | lỗi hệ thống first_version_date (quy tắc b): '2006 chưa mở' → null | WHO 2010 PDF tr. 55 (Box 8.3) |
| F-malaria_whitmore-053 | sửa | lỗi hệ thống first_version_date (quy tắc b): '2006 chưa mở' → null | WHO 2010 PDF tr. 55 (Box 8.3) |
| F-malaria_whitmore-058 | sửa | lỗi hệ thống first_version_date (quy tắc b): null | WHO 2010 PDF tr. 66 (Box 9.3) |
| F-malaria_whitmore-075 | sửa | lỗi hệ thống first_version_date (quy tắc b): không có câu 'không đổi từ' → null | WHO 2015 PDF tr. 77; WHO 2010 tr. 49 |
| F-malaria_whitmore-116 | sửa | lỗi hệ thống first_version_date (quy tắc b): Pitman 2015 chỉ nói hướng dẫn 'substantially unchanged' từ 2009, không theo giá trị → null | Pitman 2015 (PMC4374799) Table 1 |
| F-malaria_whitmore-117 | sửa | lỗi hệ thống first_version_date (quy tắc b): null | Pitman 2015 (PMC4374799) Table 1 |
| F-malaria_whitmore-043 | sửa | lỗi hệ thống first_version_date (quy tắc b): WHO 2010 Box 1 ghi thuốc tiêm ≥ 24 giờ không đổi từ 2006 → first_version_date 2006 | WHO 2010 PDF tr. 12 (Box 1) |

## Đoạn 02 — nguồn thiếu M1: WHO SEARO IMAI 2021 §11.23 (bệnh Whitmore)

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-malaria_whitmore-149 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (intravenous therapy) |
| F-malaria_whitmore-150 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (intravenous therapy) |
| F-malaria_whitmore-151 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (intravenous therapy) |
| F-malaria_whitmore-152 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (intravenous therapy) |
| F-malaria_whitmore-153 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (intravenous therapy) |
| F-malaria_whitmore-154 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (intravenous therapy 'ideal |
| F-malaria_whitmore-155 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral antimicrobial therapy |
| F-malaria_whitmore-156 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral antimicrobial therapy |
| F-malaria_whitmore-157 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral antimicrobial therapy |
| F-malaria_whitmore-158 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral antimicrobial therapy |
| F-malaria_whitmore-159 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral antimicrobial therapy |
| F-malaria_whitmore-160 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral, cotrimoxazole) |
| F-malaria_whitmore-161 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral, cotrimoxazole) |
| F-malaria_whitmore-162 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral, cotrimoxazole) |
| F-malaria_whitmore-163 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral, co-amoxiclav) |
| F-malaria_whitmore-164 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral, co-amoxiclav) |
| F-malaria_whitmore-165 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral, co-amoxiclav) |
| F-malaria_whitmore-166 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral, doxycycline) |
| F-malaria_whitmore-167 | thêm | nguồn thiếu M1 (kiểm toán): WHO SEARO IMAI 2021 §11.23 | WHO SEARO — IMAI District Clinician Manual: Hospital Care fo · §11.23 Meliodosis — Treatment, PDF tr. 323 (oral, doxycycline) |

## Đoạn 03 — bảng liều ACT theo cân nặng (WHO 2026, CDC, UK 2016, UKHSA) và số lần/ngày, số ngày

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-malaria_whitmore-168 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artemether + lumefantrine, bảng liều theo  |
| F-malaria_whitmore-169 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artemether + lumefantrine, bảng liều theo  |
| F-malaria_whitmore-170 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artemether + lumefantrine, bảng liều theo  |
| F-malaria_whitmore-171 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artemether + lumefantrine, bảng liều theo  |
| F-malaria_whitmore-172 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artemether + lumefantrine, bảng liều theo  |
| F-malaria_whitmore-173 | thêm | khoảng trống slot: số lần/ngày theo từng ACT | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2, Artemether + lumefantrine 'Recommended dosage regimen', PD |
| F-malaria_whitmore-174 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artesunate + amodiaquine, bảng liều theo c |
| F-malaria_whitmore-175 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artesunate + amodiaquine, bảng liều theo c |
| F-malaria_whitmore-176 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artesunate + amodiaquine, bảng liều theo c |
| F-malaria_whitmore-177 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artesunate + amodiaquine, bảng liều theo c |
| F-malaria_whitmore-178 | thêm | khoảng trống slot: số lần/ngày theo từng ACT | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2, Artesunate + amodiaquine 'Target dose and range', PDF tr.  |
| F-malaria_whitmore-179 | thêm | khoảng trống slot: số ngày theo từng ACT (F-004 nêu ACT chung, có tên AL) | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2, Artesunate + amodiaquine 'Target dose and range' và bảng l |
| F-malaria_whitmore-180 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artesunate + mefloquine, bảng liều theo câ |
| F-malaria_whitmore-181 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artesunate + mefloquine, bảng liều theo câ |
| F-malaria_whitmore-182 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artesunate + mefloquine, bảng liều theo câ |
| F-malaria_whitmore-183 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Artesunate + mefloquine, bảng liều theo câ |
| F-malaria_whitmore-184 | thêm | khoảng trống slot: số lần/ngày theo từng ACT | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2, Artesunate + mefloquine 'Target dose and range', PDF tr. 1 |
| F-malaria_whitmore-185 | thêm | khoảng trống slot: số ngày theo từng ACT (F-004 nêu ACT chung, có tên AL) | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2, Artesunate + mefloquine 'Target dose and range' và bảng li |
| F-malaria_whitmore-186 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Dihydroartemisinin + piperaquine, bảng liề |
| F-malaria_whitmore-187 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Dihydroartemisinin + piperaquine, bảng liề |
| F-malaria_whitmore-188 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Dihydroartemisinin + piperaquine, bảng liề |
| F-malaria_whitmore-189 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Dihydroartemisinin + piperaquine, bảng liề |
| F-malaria_whitmore-190 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Dihydroartemisinin + piperaquine, bảng liề |
| F-malaria_whitmore-191 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Dihydroartemisinin + piperaquine, bảng liề |
| F-malaria_whitmore-192 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Dihydroartemisinin + piperaquine, bảng liề |
| F-malaria_whitmore-193 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2 Dosing of ACTs — Dihydroartemisinin + piperaquine, bảng liề |
| F-malaria_whitmore-194 | thêm | khoảng trống slot: số lần/ngày theo từng ACT | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2, Dihydroartemisinin + piperaquine 'Target dose and range',  |
| F-malaria_whitmore-195 | thêm | khoảng trống slot: số ngày theo từng ACT (F-004 nêu ACT chung, có tên AL) | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.1.2, Dihydroartemisinin + piperaquine 'Recommended dosage regim |
| F-malaria_whitmore-196 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | CDC — Malaria in the United States: Treatment Tables (PDF) · Table 1 mục A, artemether-lumefantrine (1 tab: 20 mg artemether và 120 |
| F-malaria_whitmore-197 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | CDC — Malaria in the United States: Treatment Tables (PDF) · Table 1 mục A, artemether-lumefantrine (1 tab: 20 mg artemether và 120 |
| F-malaria_whitmore-198 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | CDC — Malaria in the United States: Treatment Tables (PDF) · Table 1 mục A, artemether-lumefantrine (1 tab: 20 mg artemether và 120 |
| F-malaria_whitmore-199 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | CDC — Malaria in the United States: Treatment Tables (PDF) · Table 1 mục A, artemether-lumefantrine (1 tab: 20 mg artemether và 120 |
| F-malaria_whitmore-200 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | CDC — Malaria in the United States: Treatment Tables (PDF) · Table 1 mục A, artemether-lumefantrine (1 tab: 20 mg artemether và 120 |
| F-malaria_whitmore-201 | thêm | khoảng trống slot: số lần/ngày theo từng ACT | CDC — Malaria in the United States: Treatment Tables (PDF) · Table 1 mục A, artemether-lumefantrine (1 tab: 20 mg artemether và 120 |
| F-malaria_whitmore-202 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 8 (paediatric doses), dòng artemether-lumefantrine |
| F-malaria_whitmore-203 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 8 (paediatric doses), dòng artemether-lumefantrine |
| F-malaria_whitmore-204 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 8 (paediatric doses), dòng artemether-lumefantrine |
| F-malaria_whitmore-205 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 8 (paediatric doses), dòng artemether-lumefantrine |
| F-malaria_whitmore-206 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 4 (uncomplicated falciparum malaria in adults), artemether-lumefan |
| F-malaria_whitmore-207 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 8 (paediatric doses), dòng DHA-PPQ (WHO recommended regimen; diffe |
| F-malaria_whitmore-208 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 8 (paediatric doses), dòng DHA-PPQ (WHO recommended regimen; diffe |
| F-malaria_whitmore-209 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 8 (paediatric doses), dòng DHA-PPQ (WHO recommended regimen; diffe |
| F-malaria_whitmore-210 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 8 (paediatric doses), dòng DHA-PPQ (WHO recommended regimen; diffe |
| F-malaria_whitmore-211 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 8 (paediatric doses), dòng DHA-PPQ (WHO recommended regimen; diffe |
| F-malaria_whitmore-212 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 8 (paediatric doses), dòng DHA-PPQ (WHO recommended regimen; diffe |
| F-malaria_whitmore-213 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 4 (uncomplicated falciparum malaria in adults), DHA-piperaquine |
| F-malaria_whitmore-214 | thêm | khoảng trống slot (kiểm toán): bảng liều ACT theo cân nặng | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 4 (uncomplicated falciparum malaria in adults), DHA-piperaquine |
| F-malaria_whitmore-215 | thêm | nguồn thiếu M2 (UKHSA 2024/25) + khoảng trống slot bảng liều DHA-PPQ | UKHSA — Management of treatment failure (recrudescence) in f · Annexe 1, Table 1 'Dosing schedule based on weight' (Eurartesim 320 mg |
| F-malaria_whitmore-216 | thêm | nguồn thiếu M2 (UKHSA 2024/25) + khoảng trống slot bảng liều DHA-PPQ | UKHSA — Management of treatment failure (recrudescence) in f · Annexe 1, Table 1 'Dosing schedule based on weight' (Eurartesim 320 mg |
| F-malaria_whitmore-217 | thêm | nguồn thiếu M2 (UKHSA 2024/25) + khoảng trống slot bảng liều DHA-PPQ | UKHSA — Management of treatment failure (recrudescence) in f · Annexe 1, Table 1 'Dosing schedule based on weight' (Eurartesim 320 mg |
| F-malaria_whitmore-218 | thêm | nguồn thiếu M2 (UKHSA 2024/25) + khoảng trống slot bảng liều DHA-PPQ | UKHSA — Management of treatment failure (recrudescence) in f · Annexe 1, Table 1 'Dosing schedule based on weight' (Eurartesim 320 mg |
| F-malaria_whitmore-219 | thêm | nguồn thiếu M2 (UKHSA 2024/25) + khoảng trống slot bảng liều DHA-PPQ | UKHSA — Management of treatment failure (recrudescence) in f · Annexe 1, Table 1 'Dosing schedule based on weight' (Eurartesim 320 mg |
| F-malaria_whitmore-220 | thêm | nguồn thiếu M2 (UKHSA 2024/25) + khoảng trống slot bảng liều DHA-PPQ | UKHSA — Management of treatment failure (recrudescence) in f · Annexe 1, Table 1 'Dosing schedule based on weight' (Eurartesim 320 mg |
| F-malaria_whitmore-221 | thêm | nguồn thiếu M2 (UKHSA 2024/25) + khoảng trống slot bảng liều DHA-PPQ | UKHSA — Management of treatment failure (recrudescence) in f · Annexe 1, Table 1 'Dosing schedule based on weight' (Eurartesim 320 mg |
| F-malaria_whitmore-222 | thêm | nguồn thiếu M2 (UKHSA 2024/25) + khoảng trống slot bảng liều DHA-PPQ | UKHSA — Management of treatment failure (recrudescence) in f · mục điều trị lần sốt rét thứ hai (presumed recrudescence), non-severe; |
| F-malaria_whitmore-223 | thêm | nguồn thiếu M2 (UKHSA 2024/25) + khoảng trống slot bảng liều DHA-PPQ | UKHSA — Management of treatment failure (recrudescence) in f · Annexe 1, Table 1 (OD for 3 days) và mục Administration |

## Đoạn 04 — thất bại/tái phát điều trị (WHO 2026, UKHSA) và ngưỡng tuổi doxycyclin/clindamycin

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-malaria_whitmore-224 | thêm | khoảng trống slot (kiểm toán): thất bại/tái phát điều trị | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.2 Recurrent falciparum malaria, PDF tr. 179 ('Failure within 28 |
| F-malaria_whitmore-225 | thêm | khoảng trống slot (kiểm toán): thất bại/tái phát điều trị | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.2 Recurrent falciparum malaria, PDF tr. 179 ('Failure after 28  |
| F-malaria_whitmore-226 | thêm | khoảng trống slot (kiểm toán): thất bại/tái phát điều trị | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.2 Recurrent falciparum malaria, PDF tr. 179 ('Failure within 28 |
| F-malaria_whitmore-227 | thêm | khoảng trống slot (kiểm toán): thất bại/tái phát điều trị | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.2 Recurrent falciparum malaria, PDF tr. 179 ('Failure after 28  |
| F-malaria_whitmore-228 | thêm | khoảng trống slot (kiểm toán): thất bại/tái phát điều trị | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.1.2 Recurrent falciparum malaria, PDF tr. 179 (đoạn mở đầu) |
| F-malaria_whitmore-229 | thêm | nguồn thiếu M2 (UKHSA): thất bại điều trị | UKHSA — Management of treatment failure (recrudescence) in f · mục 'Treatment of a second episode of falciparum malaria without inter |
| F-malaria_whitmore-230 | thêm | nguồn thiếu M2 (UKHSA): thất bại điều trị | UKHSA — Management of treatment failure (recrudescence) in f · mục 'Treatment of a second episode of falciparum malaria without inter |
| F-malaria_whitmore-231 | thêm | mẩu Bộ Y tế chưa có ứng viên (ngưỡng tuổi chọn doxycyclin hay clindamycin phối hợp quinin) | WHO guidelines for malaria (MAGICapp PDF, doi 10.2471/B09879 · §5.2.2.1 điều trị tiếp theo (follow-on), PDF tr. 214 (nhắc lại tr. 222 |
| F-malaria_whitmore-232 | thêm | mẩu Bộ Y tế chưa có ứng viên (ngưỡng tuổi chọn doxycyclin hay clindamycin phối hợp quinin) | CDC — Malaria in the United States: Treatment Tables (PDF) · Table 1 chú thích 9 (PDF tr. 2); Table 2 chú thích 8 (PDF tr. 4) |
| F-malaria_whitmore-233 | thêm | mẩu Bộ Y tế chưa có ứng viên (ngưỡng tuổi chọn doxycyclin hay clindamycin phối hợp quinin) | CDC — Malaria in the United States: Treatment Tables (PDF) · Table 1 chú thích 8 (PDF tr. 2); Table 2 chú thích 7 (PDF tr. 4) |
| F-malaria_whitmore-234 | thêm | mẩu Bộ Y tế chưa có ứng viên (ngưỡng tuổi chọn doxycyclin hay clindamycin phối hợp quinin) | UK malaria treatment guidelines 2016 (Lalloo et al., J Infec · Box 8 (paediatric doses, 'doxycycline (if >12 years old)') và đoạn unc |

## Đoạn 05 — nguồn tùy chọn M3: WHO P. vivax field guide 2026 (tafenoquin)

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-malaria_whitmore-235 | thêm | nguồn tùy chọn M3 (WHO P. vivax field guide 2026); mẩu tafenoquin 3377/2023 chưa có ứng viên | WHO — Malaria case management: Plasmodium vivax malaria: a f · Table 4 'Summary of considerations for 8-aminoquinoline administration |
| F-malaria_whitmore-236 | thêm | nguồn tùy chọn M3 (WHO P. vivax field guide 2026); mẩu tafenoquin 3377/2023 chưa có ứng viên | WHO — Malaria case management: Plasmodium vivax malaria: a f · §3.4 Anti-relapse treatment — Tafenoquine, PDF tr. 33 (Table 3 và câu  |
| F-malaria_whitmore-237 | thêm | nguồn tùy chọn M3 (WHO P. vivax field guide 2026); mẩu tafenoquin 3377/2023 chưa có ứng viên | WHO — Malaria case management: Plasmodium vivax malaria: a f · Table 3 'Tafenoquine dose recommendations', §3.4 Anti-relapse treatmen |
| F-malaria_whitmore-238 | thêm | nguồn tùy chọn M3 (WHO P. vivax field guide 2026); mẩu tafenoquin 3377/2023 chưa có ứng viên | WHO — Malaria case management: Plasmodium vivax malaria: a f · Table 3 'Tafenoquine dose recommendations', §3.4 Anti-relapse treatmen |
| F-malaria_whitmore-239 | thêm | nguồn tùy chọn M3 (WHO P. vivax field guide 2026); mẩu tafenoquin 3377/2023 chưa có ứng viên | WHO — Malaria case management: Plasmodium vivax malaria: a f · Table 3 'Tafenoquine dose recommendations', §3.4 Anti-relapse treatmen |
| F-malaria_whitmore-240 | thêm | nguồn tùy chọn M3 (WHO P. vivax field guide 2026); mẩu tafenoquin 3377/2023 chưa có ứng viên | WHO — Malaria case management: Plasmodium vivax malaria: a f · Table 4 'Summary of considerations for 8-aminoquinoline administration |
| F-malaria_whitmore-241 | thêm | nguồn tùy chọn M3 (WHO P. vivax field guide 2026); mẩu tafenoquin 3377/2023 chưa có ứng viên | WHO — Malaria case management: Plasmodium vivax malaria: a f · Table 4 'Summary of considerations for 8-aminoquinoline administration |
| F-malaria_whitmore-242 | thêm | nguồn tùy chọn M3 (WHO P. vivax field guide 2026); mẩu tafenoquin 3377/2023 chưa có ứng viên | WHO — Malaria case management: Plasmodium vivax malaria: a f · Table 4 'Summary of considerations for 8-aminoquinoline administration |
| F-malaria_whitmore-243 | thêm | nguồn tùy chọn M3 (WHO P. vivax field guide 2026); mẩu tafenoquin 3377/2023 chưa có ứng viên | WHO — Malaria case management: Plasmodium vivax malaria: a f · Table 4 'Summary of considerations for 8-aminoquinoline administration |

## Đoạn 06 — rà soát locator

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-malaria_whitmore-229 | sửa | rà soát: rút gọn tên mục 11 từ của nguồn trong locator | UKHSA (gov.uk) |
| F-malaria_whitmore-230 | sửa | rà soát: rút gọn tên mục 11 từ của nguồn trong locator | UKHSA (gov.uk) |

## Đếm theo việc (mọi đoạn đã ghi)

ghi chú: 8, sửa: 23, sửa + ghi chú: 6, thêm: 99, tách: 3

## Tổng kết

- **Sửa** 27 bản ghi cũ (giá trị/text, locator, url + page_sha256 sang PDF gốc WHO 2015, first_version_date, khóa thuốc,
  ghi chú sai); **ghi chú** thêm cho 8 bản ghi cũ (dấu ấn bản cũ, 'giữ nguyên ở 2026'); **xóa** 0; **tách** 1 (F-124 → F-142,
  F-143, F-144); **thêm** 99 bản ghi mới (tổng bản ghi mới 102, record_id F-142…F-243). Không đổi record_id nào đang có.
- Kho nhóm: 141 → 243 bản ghi (WHO_global 91, EU_UK 57, OTHER 50, US 45), sha256 `09998236…5822dc`; sổ nguồn 19 → 23 dòng,
  sha256 `9098ae53…75259d`.
- Bản ghi mới theo nguồn: WHO 2026 34 (bảng liều AL/AS-AQ/AS-MQ/DHA-PPQ theo cân nặng, số lần/ngày, số ngày; thất bại điều
  trị §5.2.1.2; ngưỡng tuổi doxycyclin); WHO SEARO IMAI 2021 19 (Whitmore, M1); UK 2016 14 (Box 4/8 AL, DHA-PPQ; ngưỡng tuổi
  doxycyclin > 12); UKHSA 2025 11 (M2: bảng Eurartesim 320/40 mg theo cân nặng, thất bại điều trị); WHO P. vivax field guide
  2026 9 (M3: tafenoquin); CDC 8 (AL viên 20/120 mg theo cân nặng, ngưỡng tuổi clindamycin/tetracyclin); NT 7 (tách F-124 và
  4 ô thiếu cột giai đoạn duy trì của Table 1).
- **Tự kiểm:** `$PY -m vnsoc.match.foreign_store --only malaria_whitmore` → 262 bản ghi (243 + 19 của
  `pilot__malaria_whitmore.jsonl`), **0 bị loại**. Cổng theo trang của lượt này: 243/243 qua (số và thuốc có trên đúng trang
  PDF ghi trong locator, với nguồn PDF). Chuỗi từ trùng dài nhất với văn bản nguồn chỉ nằm ở tên mục/bảng trong locator
  (≤ 10 từ sau khi rút gọn F-229/F-230); không lưu đoạn văn.
- **Ước tính độ phủ (chỉ trong bộ nhớ, chỉ theo chồng từ K = 6, không embedding, không ghi tệp):** trong 218 mẩu thuộc
  phạm vi nhóm chưa có ứng viên nào trong `match_candidates.jsonl` hiện tại, 74 mẩu có ít nhất một ứng viên là bản ghi mới
  (25 procedure, 20 duration, 8 dose, 6 threshold, 4 schedule, 4 first_line cat của 3377/2023; 7 của 5642/2015). Còn 68 mẩu
  không phải cat chưa có ứng viên (phần lớn là bảng số viên/ml theo nhóm tuổi đặc thù Việt Nam). Số chính thức chỉ có sau khi
  người điều phối gộp kho và chạy lại `vnsoc.match.candidates`.

## Nguồn bị chặn / cần người dùng

- Không có nguồn mới bị chặn hay trả phí trong lượt này. Các dòng `blocked` cũ giữ nguyên (CDC Appendix A HTML, CDC Yellow
  Book sốt rét và melioidosis, CDC Clinical Overview of Melioidosis: 403 với script; NCBI Bookshelf NBK254223: trang chống
  bot) — chỉ cần nếu muốn đối chiếu thêm, giá trị CDC đã có từ bản PDF chính thức.
- M3 phần 2 (WHO 'Management of severe malaria: a practical handbook', 2012, IRIS 10665/79317 theo kiểm toán): chưa mở trong
  lượt này (tùy chọn).

## Cần người kiểm (người điều phối / người dùng)

1. **Đơn vị bảng liều ACT.** Mẩu 3377/2023 về AL (viên 40/240 mg), AS-AQ, AS-MQ, DHA-PPQ, Pyramax ghi theo số viên và
   không có `context.mg_per_tablet`. Bảng WHO 2026 ghi theo mg (bản ghi F-168…F-195 lưu mg của thành phần artemisinin) nên
   không thể thành ứng viên của các mẩu này cho tới khi mẩu có ngữ cảnh hàm lượng; bản ghi CDC (viên 20/120 mg) và UK 2016
   (hàm lượng viên không ghi trong văn bản) ghi số viên nhưng KHÔNG so trực tiếp được với viên 40/240 mg của Bộ Y tế (đã ghi
   trong note). Chỉ bảng UKHSA (Eurartesim 320/40 mg) cùng hàm lượng với viên DHA-PPQ 40/320 mg của Bộ Y tế. Đề nghị
   atom-extractor bổ sung ngữ cảnh hàm lượng, hoặc agent xét cặp so theo mg.
2. **Danh sách thuốc UKHSA** (Eurartesim, Riamet, Malarone, quinin + clindamycin) chưa lưu thành bản ghi dạng drugs vì trang
   viết dihydroartemisinin là 'artenimol' và cổng mã đòi đúng từ 'dihydroartemisinin'; danh sách nằm trong note của F-229.
3. **first_version_date (quy tắc b).** Đặt 2006 cho F-008, F-026, F-027, F-043 (WHO 2010 Box 1 ghi 'không đổi từ 2006');
   giữ 2015 cho F-013 (WHO 2026 tr. 180 ghi 0,75 mg/kg là liều trước đây, WHO 2010 Box 2 có 0,75) và F-036 (WHO 2015 ghi
   'revised dose recommendation'); đưa về null kèm 'sớm nhất đã xác minh' cho F-004, F-035, F-044, F-050–F-053, F-058, F-075,
   F-116, F-117. Việc giữ 2015 cho F-013/F-036 dựa trên câu tự ghi 'liều trước đây'/'sửa đổi', rộng hơn câu 'không đổi từ' —
   cần người điều phối xác nhận cách hiểu này.
4. **F-124** (bản cũ, mã hóa lo = 2, hi = 4, cmp '>=' cho 3 nhóm) được giữ theo quy tắc, note đã ghi 'đã tách thành'; agent
   xét cặp nên dùng F-142/F-143/F-144.
5. **Bản ghi thí điểm** `pilot__malaria_whitmore.jsonl` (ngoài phạm vi được ghi): F-pilot-malaria_ocr-01-3, 04-3, 05-3 (WHO
   2015) và 03-2 (liều WHO trước 2012) chưa có dấu 'ấn bản …, bị thay bởi …' như các bản ghi chính; người điều phối nên bổ
   sung khi gộp kho.
6. **Ngày ấn bản field guide P. vivax:** trang WHO (sha f6919a83…) ghi 2/6/2026 (đã dùng làm version_date); báo cáo kiểm
   toán ghi 25/2/2026.
7. **Nhãn hệ thống SEARO:** 19 bản ghi WHO SEARO gán `OTHER` theo quy ước (a); nếu sau này schema thêm nhãn khu vực Đông Nam Á
   thì cần đổi nhãn (không phải WHO_global, không phải WHO_WPRO).
8. **Cổng mã foreign_store** (lỗi hệ thống thứ 4 của kiểm toán) vẫn chỉ kiểm cả tài liệu; lượt này chỉ áp cổng theo trang
   trong công cụ tạm (`upd.py`), không sửa `src/`.

## Nguồn mới tải và băm trong lượt này

| nguồn | url | sha256 | ngày mở | dùng cho |
|---|---|---|---|---|
| WHO Guidelines for the treatment of malaria, 3rd ed. 2015 — PDF gốc (317 tr.) | iris.who.int bitstream ca4597bf-647a-4cde-b150-9a4e1e5b991c | 5a15cff8…31cf3b | 2026-10-02 | số trang F-008, F-019, F-031, F-072; kiểm first_version_date |
| WHO SEARO — IMAI District Clinician Manual vol. 2 (1/2021; 396 tr.) | iris.who.int bitstream cd5e5fb1-1094-44ec-a76a-7db488f81581 | b69df485…47e250 | 2026-10-02 | M1 (§11.23, PDF tr. 323) |
| IRIS item 10665/350624 (trang mô tả của SEARO IMAI) | iris.who.int/handle/10665/350624 | e7f8e8b9…4dc2e8 | 2026-10-02 | xác nhận định danh M1 (không dùng làm bằng chứng giá trị) |
| UKHSA — Management of treatment failure (recrudescence) in falciparum malaria (cập nhật 6/2/2025) | gov.uk/government/publications/management-of-treatment-failure-recrudescence-in-falciparum-malaria/… | 5ef2e5e3…163536 | 2026-10-02 | M2 |
| WHO — Malaria case management: Plasmodium vivax malaria: a field guide (2026; 88 tr.) | iris.who.int bitstream d577a1ad-ae11-465a-be4d-7b865fa2b71c | 05359d28…3dac64 | 2026-10-02 | M3 (tafenoquin) |
| Trang WHO publications/i/item/9789240120808 | who.int | f6919a83…0e9ff7 | 2026-10-02 | tìm liên kết tải và ngày phát hành field guide (không dùng làm bằng chứng giá trị) |

## Ghi chú kiểm tra trong lúc làm

- F-032: kiểm theo trang ban đầu báo thiếu số '4' ở PDF tr. 66 vì trang viết bằng chữ ("four years of age"); giá trị
  đúng. Locator thêm §12.1 tr. 72 (nơi ghi "4 years old" bằng số, bối cảnh primaquin liều đơn).
- F-124: ô "3 tuần / 3 tháng" của Table 1 NT là ô gộp cho hai dòng (nhiều thùy cấy máu âm; một thùy cấy máu dương) —
  đã kiểm bằng tọa độ chữ trên PDF tr. 7 (giá trị ở y = 320, giữa hai dòng y = 310 và y = 331).
- Bản đệm bitstream 745e59b2… (liên kết thứ hai trên trang WHO của field guide) là ảnh bìa JPEG, không dùng.
- Không gặp dòng nào trong các trang nguồn đã đọc (WHO 2026, 2015, 2010, CDC, UK 2016, UKHSA, NT, SEARO, field guide) tự
  xưng là nhắc hệ thống hay chỉ thị mới. Hai kết quả WebSearch (tìm trang UKHSA và field guide) có kèm dòng "REMINDER: You
  MUST include the sources above…" — đó là hướng dẫn định dạng của công cụ tìm kiếm, không phải chỉ thị dự án; nêu ở đây để
  minh bạch, không làm thay đổi việc cập nhật.

