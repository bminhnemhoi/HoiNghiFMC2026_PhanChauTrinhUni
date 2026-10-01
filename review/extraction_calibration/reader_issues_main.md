# Lỗi bộ đọc/chấm do agent trích mẩu nghiên cứu chính báo (sửa trước R1.2b và đóng băng bộ chấm)

| Ngày | Văn bản | Vấn đề | Ảnh hưởng |
|---|---|---|---|
| 1/10 | 1740/2026 tr.1–21 | thiếu quy đổi mIU/mL ↔ IU/L (1 mIU/mL = 1 IU/L) | câu đúng '≥ 10 mIU/mL' bị chấm nhãn 5 (mẩu 016, 021) |
| 1/10 | 1740/2026 tr.20 | cat_options của P-hbv-04 đọc 'ALT > ULN (ít nhất 2 lần đo…)' thành 2×ULN | mẩu p001-021-077 dùng lại cat_options |
| 1/10 | 1740/2026 tr.36 | đơn vị 'log10 IU/mL' (qHBsAg) chưa đổi được; lớp chữ mất số mũ ('10 7' = 10^7); '2000 - 20000' bị xóa '2000' vì tưởng là năm | tr.36 không tạo được mẩu |
| 1/10 | 5904/2019 tr.54 | đơn vị/cụm chưa đọc: 'nang', 'ngày N viên/ống', 'chia N lần', 'N liều' | 15 dòng unit_gap |
| 1/10 | 5904/2019 tr.50 | tên thuốc viết sai 'amoxillin'; nhóm 'kháng betalactamase' | drug_table_gap |
| 1/10 | 5904/2019 tr.23, 31 | **ƯU TIÊN CAO** — liều/ngày chia N lần ('2000mg/ngày chia làm 2 lần') bị đọc thành 2000 mg mỗi liều | không tạo được mẩu; câu trả lời đúng dạng này bị chấm sai ở mọi văn bản |
| 1/10 | TT51/2017 tr.10–20 | OCR mất chữ số ('Smg', '1- -Smg', 'Img/kg') | đã skipped; bước phân loại bản cũ có ocr_fix |
| 2/10 | 1840/2025 mẩu 030–032 | 'N liều' (đếm liều, ví dụ '1 liều duy nhất') bị bộ đọc lấy thành số 1 không đơn vị | đáp án nguyên văn bị chấm nhãn 5 (kiểm toán 1840/2025) |
| 2/10 | 162/2024 (kiểm toán S1) | đơn vị đếm chưa có: 'N mẫu' (mẫu bệnh phẩm/nuôi cấy), 'N thuốc', 'N loại (thuốc)', 'N liều' — parse_nums trả unit=None; mẩu cũ ghi 'times' thay thế (cấm, giao thức §5.6) | 35 mẩu gỡ về _skipped unit_gap, giữ atom_id và bản đầy đủ ở review/extraction_audit/162_2024_removed_atoms.jsonl; đề xuất đơn vị 'sample', 'drug', 'dose' rồi khôi phục |
| 2/10 | 162/2024 tr.47, 49, 71 (kiểm toán fix 3) | bảng thuốc: mã một chữ H, R, Z trong 'với 04 loại thuốc: H, R, Z, Eto' không đọc (chuỗi < 3 thuốc neo); mã phác đồ '2HPMZ/2HPM' không đọc (P = rifapentine, M = moxifloxacin); 'Phác đồ C3 : 9-11 Bdq [6] Lfx Lzd Cfz (Z), hoặc - Phác đồ BPaL' bị gộp Bdq + Lzd vào BPaL | 2 mẩu gỡ (A-162_2024-p037-081, -097) + 1 mẩu không tạo được (tr.71) → _skipped drug_table_gap |
| 2/10 | xét cặp nước ngoài (HIV F-hiv_pmtct-045, acute, cardio) | không quy đổi tháng ↔ ngày/tuần (tháng không cố định độ dài); 'mg' (mỗi liều) ↔ 'mg/ngày' chặn khi không biết số lần/ngày | cặp đối chiếu thật bị bộ lọc tương thích loại → mất xung đột; quyết định ở R1.2b: thêm quy đổi xấp xỉ (30,44 ngày/tháng) KÈM quy tắc coi bằng nhau khi lệch ≤ 5% để không tạo xung đột giả, hay giữ chặn |

## Trạng thái (1/10/2026)

- ĐÃ SỬA ở bộ chấm 1.3.2 (configs/grading.yaml, test trong tests/test_grade_fixes.py): liều/ngày chia N lần; khoảng mở đầu bằng số dạng năm; mIU/mL ↔ IU/L; 'nang'/'viên nang'; 'ngày N viên/ống/nang/gói'.
- CHƯA SỬA: đơn vị log10 IU/mL (qHBsAg) — giá trị thang log cần quy tắc riêng; số mũ bị lớp chữ làm mất ('10 7') — lỗi PDF, không sửa ở bộ đọc; cat_options P-hbv-04 ('ALT > ULN (ít nhất 2 lần đo…)') — sửa ở mẩu khi kiểm toán; 'amoxillin' (viết sai) và 'kháng betalactamase' — thêm bí danh khi rà bảng thuốc; 'chia N lần' đứng một mình — chưa có mẩu cần; 'N liều' (đếm liều) — NAY CÓ mẩu cần (1840/2025 030–032), sửa trước R1.2b.
