# Thu thập có mục tiêu vòng 2 — nhóm `tb` (8/10/2026)

- **Người làm:** counterpart-matcher (agent AI, không phải bác sĩ hay người). Prompt: `scripts/workflows/prompts/foreign_targeted_collect.md`.
- **Đầu vào:** `logs/wf/collect/tb_targets_u.md` (120 câu hỏi chưa có đối chiếu hoặc mọi ứng viên đã bị bước xét cặp loại); đã đọc `review/foreign_audit/tb_update.md`, `tb_followup.md`.
- **Đầu ra:** `data/interim/foreign_parts/tb.jsonl` (nối thêm, từ F-tb-381), `data/interim/foreign_sources/tb.jsonl` (nối thêm), báo cáo này. Không sửa bản ghi cũ; không commit; không đọc `data/runs/`; không sửa `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`. Tệp tạm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_u__tb/` (kèm bản chụp hai tệp đầu ra lúc bắt đầu: `tb.jsonl.orig`, `tb_sources.jsonl.orig`).
- **Cách kiểm:** mỗi bản ghi qua `vnsoc.match.foreign_store.check_record` (cổng của kho) và thêm một kiểm theo TRANG: mọi số, tên thuốc và một chuỗi chứng cứ ngắn (không lưu) phải có trên đúng trang PDF ghi trong locator (`add.py` trong thư mục tạm).
- **Quy tắc ghi:** chỉ giá trị + nguồn + vị trí; mỗi phác đồ/lựa chọn một mục `drugs`; không dùng nhãn thuốc; note ghi atom_id đầy đủ.

## 0. Tóm tắt

| Việc | Số lượng |
|---|---|
| Câu hỏi đã xét | 120/120 (không còn câu "chưa xét") |
| Câu hỏi có ≥ 1 bản ghi mới trả lời | 60 (thuốc 9/11 · ngưỡng 26/51 · thời gian 21/53 · liều 4/5) |
| Câu hỏi không có giá trị tương ứng | 60 (trong đó 1 câu đã có bản ghi cũ nhưng bước tạo ứng viên bỏ sót: p037-062 ↔ F-tb-104; 6 câu chỉ có giá trị phải suy bằng phép tính, để người quyết: mục 2) |
| Bản ghi mới | 54 (F-tb-381..434): WHO_global 44 · US 7 · EU_UK 3 · WHO_WPRO 0; population_match full 34 · partial 20 |
| Nguồn mới tải và băm | 1: ATS/IDSA 2007 NTM statement (bản PDF do ATS đăng, sha256 `a78b76924c51…`) — 1 bản ghi |
| Nguồn bị chặn | NICE NG33: thử lại 8/10/2026 vẫn 403 (đã ghi `blocked` trong sổ nguồn từ 2/10) |
| Tự kiểm `foreign_store --only tb` | 447 bản ghi (434 + 13 pilot), 0 bị loại; 380 bản ghi cũ và 39 dòng sổ nguồn cũ không đổi (so byte với bản chụp) |

Nguồn của 54 bản ghi: sổ tay WHO M4 2025 (17), sổ tay WHO M5 2022 (14), WHO M4 ấn bản 2 2026 (11), BTS 2017 (3), ATS/CDC/IDSA 2016 (3), CDC Core Curriculum 2021 (2), sổ tay WHO M3 2025 (1), sổ tay WHO TPT 2024 (1), ATS/ERS/ESCMID/IDSA 2020 (1), ATS/IDSA 2007 (1). WHO WPRO: không có hướng dẫn lâm sàng riêng (sổ nguồn đã ghi `not_found`).

## 1. Kết quả theo câu hỏi (theo thứ tự tệp đầu vào)

Ký hiệu: **+F-tb-NNN** = bản ghi mới trả lời câu hỏi; **không** = không có giá trị tương ứng (nguồn đã xem · lý do).

### 1.1 Thuốc đầu tay / phác đồ (11 câu)

| atom_id | kết quả | nguồn · vị trí / lý do |
|---|---|---|
| A-162_2024-p037-095 | +F-tb-381 | WHO M4 2026, rec B2.1 remarks, PDF p.140 (biến thể linezolid 2 tháng; tách Lfx/Mfx) |
| A-162_2024-p037-174 | +F-tb-382 (partial) | WHO M4 2026, rec B3.1, B3.3–B3.6 + nhóm thuốc, PDF p.175–176: WHO nêu QUY TẮC (3 thuốc nhóm A + ≥ 1 nhóm B), liệt kê 10 tổ hợp tối thiểu |
| A-162_2024-p037-175 | +F-tb-383 (partial) | như trên: không dùng Bdq → 2 thuốc nhóm A + cả 2 thuốc nhóm B (4 tổ hợp) |
| A-162_2024-p037-178 | +F-tb-384 (partial) | WHO M4 2026, B1.2a, PDF p.22: BDLC 6 tháng cho tiền siêu kháng không nặng (thể nặng: phác đồ dài hạn, B1.2b) |
| A-162_2024-p037-179 | +F-tb-385 | sổ tay M4 2025, mục 6.3.5, PDF p.154: meropenem ưu tiên cho lao màng não |
| A-162_2024-p037-180 | +F-tb-385 | cùng câu: meropenem ưu tiên ở trẻ em |
| A-162_2024-p037-224 | +F-tb-386 | sổ tay M5 2022, Table 5.12, PDF p.143: Bdq-Lfx-Lzd-Cfz, thêm Cs khi bệnh nặng |
| A-162_2024-p037-310 | không | sổ tay M4 2025 §8.1 (PDF p.51) chỉ nêu "một số tác giả" đề xuất insulin cho người lao–đái tháo đường nói chung (không phải khuyến cáo, không nêu suy thận/tổn thương gan); WHO M6 2025 không có mục đái tháo đường |
| A-162_2024-p073-142 | +F-tb-387 (partial) | sổ tay M4 2025, Annex 2, hàng "Arthritis and arthralgia", PDF p.337: NSAID (indomethacin, ibuprofen); hàng này không riêng đợt gout cấp — CẦN NGƯỜI KIỂM |
| A-162_2024-p109-409 | không | ATS/ERS/ESCMID/IDSA 2020 và BTS 2017 không có phác đồ M. chelonae; ATS/IDSA 2007 (mới tải, PDF p.32) chỉ nêu tính nhạy in vitro (tobramycin hoạt tính hơn amikacin), "phác đồ tối ưu chưa rõ" — không phải chỉ định |
| A-162_2024-p181-156 | +F-tb-388 | sổ tay M4 2025, Annex 4, PDF p.390: viên 50 mg ưu tiên cho trẻ < 24 kg |

### 1.2 Ngưỡng (51 câu)

| atom_id | kết quả | nguồn · vị trí / lý do |
|---|---|---|
| A-162_2024-p001-008 | không | WHO M2 2021, M3 2025 + sổ tay, ATS/IDSA/CDC 2017, CDC Core Curriculum 2021: không nêu thời gian sốt cho người lớn (sàng lọc WHO dùng "sốt" không kèm thời gian; CDC chỉ nêu sốt ≥ 3 ngày là dấu hiệu độc gan) |
| A-162_2024-p001-009 | +F-tb-389 | sổ tay M5 2022, PDF p.74, 95: triệu chứng không thuyên giảm > 2 tuần |
| A-162_2024-p001-010 | +F-tb-390 | sổ tay M5 2022, PDF p.76, 98 (Box 4.9): so với cân nặng trong 3 tháng qua |
| A-162_2024-p001-011 | +F-tb-391 (partial) | sổ tay M5 2022, PDF p.96: trẻ nguy cơ thấp điều trị bệnh khả dĩ nhất (vd kháng sinh) và đánh giá lại sau 1–2 tuần |
| A-162_2024-p001-072 | không | sổ tay M5 2022 (mục lấy bệnh phẩm, phụ lục dịch dạ dày PDF p.241): không có ngưỡng tuổi phải nhập viện |
| A-162_2024-p001-137 | +F-tb-392 (partial) | sổ tay M4 2025 §3.5, PDF p.31: AFB dương tính cuối tháng 2 và không cải thiện → nuôi cấy, KSĐ |
| A-162_2024-p001-138 | +F-tb-393 (partial) | sổ tay M5 2022, định nghĩa, PDF p.18: "đã điều trị" = dùng thuốc lao ≥ 1 tháng (định nghĩa, không phải chỉ định xét nghiệm) |
| A-162_2024-p037-002 | +F-tb-394 | sổ tay M4 2025, Table 2.9.2, PDF p.181 (và p.128): nuôi cấy còn dương tính ở tháng 4 → KSĐ |
| A-162_2024-p037-007 | +F-tb-395 | sổ tay M5 2022, PDF p.97: đáp ứng kém sau 2–3 tháng |
| A-162_2024-p037-008 | +F-tb-396 | sổ tay M5 2022, PDF p.97: điều trị lao trong 12 tháng trước |
| A-162_2024-p037-009 | không | sổ tay M5 2022: thuật toán áp dụng cho trẻ < 10 tuổi nhưng không có ngưỡng tuổi riêng cho đánh giá nguy cơ kháng thuốc |
| A-162_2024-p037-028 | +F-tb-397 (partial) | sổ tay M3 2025, PDF p.127, 137: điều trị lao trong 5 năm qua; WHO khuyên KHÔNG làm lại Ultra |
| A-162_2024-p037-086 | +F-tb-398 | WHO M4 2026, B2.1 remarks, PDF p.140: đã dùng < 1 tháng |
| A-162_2024-p037-105 | không | sổ tay M4 2025 §5.1 và WHO M4 2026 B2: không nêu ngưỡng men gan cho phác đồ 9 tháng chuẩn (ngưỡng ALT > 3×ULN ở PDF p.137 thuộc các phác đồ 9 tháng cải biên BLMZ/BLLfxCZ/BDLLfxZ, khác phác đồ) |
| A-162_2024-p037-108 | +F-tb-399 | WHO M4 2026, B2.1 remarks, PDF p.140: đờm còn dương tính cuối tháng 4 |
| A-162_2024-p037-109 | +F-tb-400 (partial) | sổ tay M4 2025 §5.1.3, PDF p.122: tháng 6 đánh giá nguy cơ thất bại (dựa nuôi cấy) |
| A-162_2024-p037-132 | +F-tb-401 | WHO M4 2026, B1.1/B1.1a remarks, PDF p.83, 115: từ 14 tuổi (topic chỉ ghi BPaL vì mã chặn BPaL≠BPaLM đã loại F-tb-028) |
| A-162_2024-p037-141 | +F-tb-402 (partial) | sổ tay M4 2025 §4.1.1, PDF p.93: men gan 3×ULN bị loại khỏi thử nghiệm, bắt đầu khi cải thiện (loại trừ tương đối) |
| A-162_2024-p037-142 | +F-tb-403 (partial) | như trên: QTcF > 500 ms cần thận trọng |
| A-162_2024-p037-143 | +F-tb-404 (partial) | sổ tay M5 2022, Box 5.16, PDF p.144: ≥ 35 kg (tiêu chuẩn BPaL nghiên cứu vận hành 2020/2022; sổ tay M4 2025 không nêu ngưỡng cân) |
| A-162_2024-p037-144 | +F-tb-405 (partial) | sổ tay M4 2025, PDF p.93: BMI < 17 theo dõi chặt, không phải chống chỉ định tuyệt đối |
| A-162_2024-p037-160 | +F-tb-406 | WHO M4 2026, PDF p.119: nuôi cấy dương tính giữa tháng 4 và 6 |
| A-162_2024-p037-170 | +F-tb-407 (partial) | sổ tay M4 2025, Table 2.4.2, PDF p.99: còn ≤ 8 TUẦN — mẩu hỏi theo tháng, tuần↔tháng không quy đổi tự động: CẦN NGƯỜI GHÉP TAY |
| A-162_2024-p037-207 | không | sổ tay M4 2025 §7.4 (Hr-TB), PDF p.162: soi đờm tháng 2, 5, 6; không đáp ứng thì làm KSĐ — không nêu mốc làm lại Xpert |
| A-162_2024-p037-210 | +F-tb-398 | cùng bản ghi với p037-086 (khuyến cáo B2.1 áp dụng mọi lứa tuổi; sổ tay M5 2022 PDF p.140 cùng mức "> 1 tháng") |
| A-162_2024-p037-234 | +F-tb-408 | sổ tay M4 2025 §5.1.3, PDF p.123: chuyển trong tháng đầu |
| A-162_2024-p037-237 | không | sổ tay M4 2025, Annex 1 bedaquiline (PDF p.269): chỉ ghi "severe liver disease", không có bội số bilirubin |
| A-162_2024-p037-238 | không | như trên: không có bội số men gan |
| A-162_2024-p037-239 | không | như trên: không có thời gian men gan cao kéo dài |
| A-162_2024-p037-247 | +F-tb-409 | sổ tay M4 2025, Annex 1, PDF p.269: > 60 tuổi |
| A-162_2024-p037-248 | không | Annex 1 (PDF p.268) và WHO M4 2026 (PDF p.185): bedaquiline "không giới hạn tuổi" — không có ngưỡng số |
| A-162_2024-p037-249 | không | Annex 1 (PDF p.269): suy gan nhẹ–vừa không chỉnh liều, không có bội số men gan |
| A-162_2024-p037-250 | không | Annex 1 (PDF p.269): thận trọng khi lọc máu, không có bội số creatinine |
| A-162_2024-p037-264 | không | sổ tay M4 2025 §8.5 (PDF p.55): chỉ có ngưỡng ngừng (≥ 5×; ≥ 3× kèm triệu chứng, đã có F-tb-252/253) và dùng lại (< 2×), không có ngưỡng bắt đầu |
| A-162_2024-p037-265 | không | như trên: WHO không có bậc ngưỡng tương ứng (F-tb-252/253 đã bị loại vì khác bậc) |
| A-162_2024-p073-041 | không | không nguồn nào đã băm nêu thời gian theo dõi hạch trước chụp CLVT |
| A-162_2024-p073-042 | không | như trên |
| A-162_2024-p073-095 | không | sổ tay TPT 2024 PDF p.77 nêu tuổi ≥ 35 cho xét nghiệm gan BAN ĐẦU trước điều trị lao TIỀM ẨN — khác bối cảnh (theo dõi định kỳ khi điều trị lao) |
| A-162_2024-p073-106 | không | không nguồn nào đã băm nêu ngưỡng bilirubin của suy gan cấp nặng (sổ tay M4 2025 PDF p.381 chỉ định nghĩa viêm gan: bilirubin ≥ 1,5×ULN) |
| A-162_2024-p073-127 | không | không nguồn nào đã băm nêu FEV1 cho giảm mẫn cảm (sổ tay M4 2025 PDF p.336 chỉ nói "có thể thử giảm mẫn cảm") |
| A-162_2024-p109-001 | không | sổ tay M4 2025 §4.4.2 (PDF p.226): thăm nhà "ngay trong ngày" khi bỏ thuốc/lỡ hẹn — không có số ngày |
| A-162_2024-p109-002 | không | như trên |
| A-162_2024-p109-003 | không | như trên |
| A-162_2024-p109-028 | +F-tb-410 | sổ tay M5 2022, Hình 3.4 chú thích a, PDF p.58 (và p.77): sụt cân > 5% từ lần khám trước |
| A-162_2024-p109-196 | +F-tb-411, +F-tb-412 | sổ tay TPT 2024 §5.7.2, PDF p.77; CDC Core Curriculum 2021, PDF p.94: trong 3 tháng sau sinh |
| A-162_2024-p109-256 | không | WHO BCG 2018 (PDF p.21–22): tiêm lúc sinh, càng sớm càng tốt; trẻ lớn chưa tiêm, TST/IGRA âm — không có tuổi trần; Green Book 2018 (PDF p.6, 11) chia theo nhóm nguy cơ (0–12 tháng; 1–5 tuổi; 6–< 16 tuổi có test) — không có một ngưỡng tương ứng |
| A-162_2024-p109-298 | +F-tb-413, +F-tb-414 (partial) | BTS 2017 §5, PDF p.16; ATS/ERS/ESCMID/IDSA 2020 Table 2: ≥ 2 mẫu đờm cấy dương tính (tiêu chuẩn CHẨN ĐOÁN, không phải yếu tố quyết định điều trị) |
| A-162_2024-p109-299 | +F-tb-413, +F-tb-414 (partial) | như trên |
| A-162_2024-p181-264 | không | sổ tay TPT 2024 Table 8 (PDF p.98–99): với 1HP quy tắc theo SỐ LIỀU quên (≤ 7 / > 7), không theo %; mức 80% chỉ áp dụng 3HR, 4R, 6H, 6Lfx gián đoạn ≥ 2 tuần |
| A-162_2024-p181-265 | không | như trên |
| A-162_2024-p181-299 | không | như p073-127 |

### 1.3 Thời gian (53 câu)

| atom_id | kết quả | nguồn · vị trí / lý do |
|---|---|---|
| A-162_2024-p001-043 | +F-tb-415 | CDC Core Curriculum 2021, PDF p.52: mỗi mẫu cách nhau 8–24 giờ |
| A-162_2024-p001-045 | không | CDC Core Curriculum: "3 mẫu liên tiếp, 8–24 giờ" (không theo ngày); ATS/IDSA/CDC 2017 PDF p.19: "3 buổi sáng liên tiếp" là cho DỊCH DẠ DÀY ở trẻ (khác bệnh phẩm) |
| A-162_2024-p001-046 | không | WHO M3 2025 + sổ tay, ATS/IDSA/CDC 2017, CDC Core Curriculum: không còn đợt kháng sinh thử chẩn đoán cho người lớn |
| A-162_2024-p001-050 | không | như trên |
| A-162_2024-p001-090 | không | sổ tay M5 2022 PDF p.96: có tiếp xúc nguồn lây trong 12 tháng thì điều trị lao ngay — không có mốc hẹn khám lại tương ứng tình huống 4 |
| A-162_2024-p001-091 | +F-tb-391 (partial) | sổ tay M5 2022, PDF p.96–97: điều trị chẩn đoán khả dĩ nhất, đánh giá lại sau 1–2 tuần (khung thuật toán khác VN) |
| A-162_2024-p001-093 | không | sổ tay M5 2022: trẻ hết triệu chứng sau điều trị thay thế thì ra khỏi thuật toán — không có mốc hẹn tháng |
| A-162_2024-p001-097 | +F-tb-391 (partial) | sổ tay M5 2022, PDF p.96: 1–2 tuần |
| A-162_2024-p037-042 | +F-tb-416 | WHO M4 2026, Table C A1.6a/A1.6b, PDF p.20: 2 tháng HRZ(E) |
| A-162_2024-p037-059 | không — CẦN NGƯỜI QUYẾT | WHO M4 2026 PDF p.60: "cân nhắc kéo dài điều trị tới 6 tháng" (từ 4 tháng); số tháng kéo dài thêm phải suy (6 − 4), theo tiền lệ "không tự quy đổi" của kho nên không ghi |
| A-162_2024-p037-061 | +F-tb-417 | CDC 2016, PDF p.31–32: giai đoạn đầu 2 tháng INH, RIF, PZA, EMB |
| A-162_2024-p037-062 | đã có F-tb-104 | CDC 2016 (lao màng não người lớn: INH+RIF thêm 7–10 tháng) đã có trong kho nhưng bước tạo ứng viên KHÔNG đề xuất (danh sách ứng viên không có F-tb-104/105) — đề nghị ghép lại, không thêm bản ghi trùng |
| A-162_2024-p037-064 | +F-tb-417 | CDC 2016, PDF p.31: lao ngoài phổi (kể cả xương khớp) giai đoạn đầu 2 tháng |
| A-162_2024-p037-065 | không | CDC 2016 PDF p.31: tổng 6–9 tháng (đã có F-tb-106); thời gian duy trì phải suy; sổ tay M4 2025 PDF p.47: "kéo dài tới 12 tháng" không tách giai đoạn |
| A-162_2024-p037-098 | không | không xác định được phác đồ C3 tương ứng của WHO từ mô tả câu hỏi (các phác đồ 9 tháng cải biên BLMZ/BLLfxCZ/BDLLfxZ đều 9 tháng, sổ tay M4 2025 PDF p.134) — không ghép đoán |
| A-162_2024-p037-116 | không — CẦN NGƯỜI QUYẾT | WHO M4 2026 PDF p.140, sổ tay 2025 PDF p.122: giai đoạn đầu "kéo dài tới 6 tháng" (từ 4); số tháng thêm phải suy (6 − 4) |
| A-162_2024-p037-119 | +F-tb-423 | sổ tay M4 2025, PDF p.121: "kéo dài thêm 2 tháng" (nguyên văn) |
| A-162_2024-p037-159 | không — CẦN NGƯỜI QUYẾT | WHO M4 2026 PDF p.119: kéo dài "tới tổng 39 tuần" (từ 26 tuần); số thêm phải suy (13 tuần ≈ 3 tháng) |
| A-162_2024-p037-168 | +F-tb-424 | sổ tay M4 2025, PDF p.94: tránh chỉnh liều linezolid trong 9 tuần đầu |
| A-162_2024-p037-182 | không | sổ tay M5 2022 và WHO M4 2026: không có thời gian tối đa của ethambutol trong phác đồ dài hạn trẻ em |
| A-162_2024-p037-186 | +F-tb-425 | WHO M4 2026, Table 2.20 chú thích b, PDF p.185: 24 tuần (6 tháng), quá 6 tháng là ngoài nhãn |
| A-162_2024-p037-216 | không — CẦN NGƯỜI QUYẾT | sổ tay M5 2022 PDF p.140 (Hình 5.2, ký hiệu 4–6 …E… / 5 …E): E dùng suốt phác đồ, tức 9–11 tháng — phải cộng hai giai đoạn |
| A-162_2024-p037-218 | không — CẦN NGƯỜI QUYẾT | sổ tay M5 2022 PDF p.141: giai đoạn đầu kéo dài "tối đa 6 tháng" (từ 4); số thêm phải suy |
| A-162_2024-p037-219 | +F-tb-423 | sổ tay M4 2025, PDF p.121 (biến thể linezolid, mọi lứa tuổi — PDF p.90) |
| A-162_2024-p037-225 | +F-tb-426 | sổ tay M5 2022, PDF p.141: bedaquiline chuẩn 6 tháng (trẻ mọi lứa tuổi) |
| A-162_2024-p037-229 | +F-tb-427 | sổ tay M5 2022, PDF p.142: delamanid chuẩn 6 tháng |
| A-162_2024-p037-230 | không | sổ tay M5 2022 PDF p.141–142 và WHO M4 2026 PDF p.185: "có thể kéo dài quá 6 tháng", không nêu số tháng |
| A-162_2024-p037-339 | +F-tb-428 (partial) | sổ tay M5 2022, PDF p.125: giảm dần 2–4 tuần sau 4 tuần đầu (chỉ trẻ em) |
| A-162_2024-p037-342 | +F-tb-418, +F-tb-419, +F-tb-420 (partial) | sổ tay M4 2025 PDF p.30 (6 tháng); CDC 2016 khuyến cáo 5a (6 tháng, có ARV) và 5b (9 tháng, không ARV), PDF p.25 |
| A-162_2024-p037-343 | +F-tb-421 | WHO M4 2026, A2.1 PDF p.33 + nhóm loại trừ PDF p.46: 4 tháng (CD4 ≥ 100, ≥ 40 kg) |
| A-162_2024-p037-344 | +F-tb-422 | sổ tay M5 2022, PDF p.113 (+ WHO M4 2026 A2.2): 4 tháng 2HRZE/2HR |
| A-162_2024-p073-044 | không | không nguồn nào đã băm nêu khoảng cách đánh giá sau điều trị lao màng não |
| A-162_2024-p073-045 | không | CDC 2016 PDF p.32: "cân nhắc chọc dịch não tủy nhắc lại, nhất là giai đoạn đầu" — không nêu khoảng cách |
| A-162_2024-p073-046 | không | không nguồn nào đã băm nêu khoảng cách chụp X-quang theo dõi lao xương khớp |
| A-162_2024-p073-079 | không | sổ tay M4 2025, Annex 2 (PDF p.339, 352): xử trí trầm cảm/loạn thần không nêu thời gian ngừng thuốc |
| A-162_2024-p073-081 | không | sổ tay M4 2025, Annex 2 (PDF p.342): viêm dạ dày không nêu thời gian ngừng thuốc |
| A-162_2024-p073-146 | không | không nguồn nào đã băm có phác đồ colchicin cho gout cấp |
| A-162_2024-p073-160 | +F-tb-430 (partial) | sổ tay M4 2025, Annex 2, PDF p.332 (+ Table 2.9.2 PDF p.183): TSH mỗi 3 tháng |
| A-162_2024-p073-172 | không | chương trình quốc gia: không nguồn nước ngoài nào đã băm nêu thời hạn đăng ký |
| A-162_2024-p073-173 | không | như trên |
| A-162_2024-p073-186 | không | không nguồn nào đã băm nêu số ngày tối đa mỗi lần cấp thuốc |
| A-162_2024-p073-189 | không | như trên |
| A-162_2024-p109-037 | không | WHO (sổ tay TPT 2024), CDC Core Curriculum (PDF p.33), Green Book (PDF p.13): cửa sổ đọc 48–72 giờ (đã có F-tb-092/145/216 — đã bị loại vì mẩu hỏi thời điểm tối ưu); không nguồn nào nêu thời điểm tối ưu riêng |
| A-162_2024-p109-038 | không | không nguồn nào đã băm nêu hạn dùng lọ tuberculin sau mở |
| A-162_2024-p109-039 | không | không nguồn nào đã băm nêu thời gian từ hút tuberculin đến tiêm |
| A-162_2024-p109-061 | không | WHO/CDC ghi 3HP = "3 tháng, 12 liều hằng tuần" (đã có F-tb-080, F-tb-131); mẩu hỏi theo TUẦN — "12 tuần" không có nguyên văn, tháng↔tuần không quy đổi tự động: CẦN NGƯỜI QUYẾT |
| A-162_2024-p109-096 | không | sổ tay TPT 2024 PDF p.98: chỉ nêu không để hai liều cách nhau < 4 ngày (F-tb-084, khác slot); "hằng tuần" không có số ngày tối ưu |
| A-162_2024-p109-228 | không | không nguồn nào đã băm nêu số ngày thuốc tối đa mỗi lần cấp |
| A-162_2024-p109-278 | không | WHO IPC 2022: thông khí tự nhiên/cơ học, không nêu số giờ mở cửa mỗi ngày |
| A-162_2024-p109-329 | +F-tb-431 | BTS 2017, Table 3 (MAC kháng clarithromycin), PDF p.25: ≥ 12 tháng sau âm hóa |
| A-162_2024-p109-370 | +F-tb-432 | BTS 2017, Table 6 (M. xenopi nặng), PDF p.27: amikacin TM tới 3 tháng |
| A-162_2024-p109-427 | +F-tb-433 | ATS/IDSA 2007 (mới tải), PDF p.32: đến 12 tháng cấy âm |
| A-162_2024-p181-239 | +F-tb-434 | sổ tay M4 2025, Annex 1 bedaquiline, PDF p.270: ĐTĐ 2 tuần/lần trong 8 tuần đầu |

### 1.4 Liều (5 câu)

| atom_id | kết quả | nguồn · vị trí / lý do |
|---|---|---|
| A-162_2024-p037-332 | +F-tb-429 (partial) | sổ tay M5 2022, PDF p.125: dexamethasone 0,3–0,6 mg/kg/ngày trong 4 tuần (CHỈ TRẺ EM, liều không đổi, không nêu đường dùng) |
| A-162_2024-p037-333 | +F-tb-429 (partial) | như trên |
| A-162_2024-p037-334 | +F-tb-429 (partial) | như trên |
| A-162_2024-p037-335 | +F-tb-429 (partial) | như trên |
| A-162_2024-p037-336 | không | không nguồn nào đã băm nêu liều dexamethasone uống khởi đầu (mg) cho lao màng não người lớn; WHO M4 2026 A4.1 chỉ nêu "giảm dần trong 6–8 tuần" |

## 2. Cần người kiểm hoặc quyết định

| # | Bản ghi / câu hỏi | Vấn đề | Đề xuất |
|---|---|---|---|
| 1 | F-tb-387 ↔ p073-142 | Hàng "Arthritis and arthralgia" của WHO (NSAID) không riêng đợt gout cấp | Người kiểm quyết giữ (partial) hay loại khi xét cặp |
| 2 | F-tb-382, F-tb-383 ↔ p037-174, p037-175 | WHO chỉ nêu QUY TẮC chọn thuốc (B3.1); tôi liệt kê các tổ hợp tối thiểu/đủ theo quy tắc (10 và 4 mục, tách Lfx/Mfx, Cs/Trd) | Kiểm cách mã hóa quy tắc thành mục `drugs` có chấp nhận được không |
| 3 | F-tb-384 ↔ p037-178 | WHO 2026 dùng BDLC 6 tháng cho tiền siêu kháng KHÔNG nặng; mẩu VN là phác đồ cá thể khi không đủ tiêu chuẩn BPaL | Xác nhận đây là cùng câu hỏi lâm sàng (partial) |
| 4 | F-tb-407 ↔ p037-170 | Nguồn ghi 8 TUẦN, mẩu hỏi theo THÁNG; tuần↔tháng không quy đổi nên bước tạo ứng viên sẽ không đề xuất | Ghép tay hoặc bỏ |
| 5 | F-tb-404 ↔ p037-143 | ≥ 35 kg là tiêu chuẩn BPaL nghiên cứu vận hành (WHO 2020/2022, sổ tay M5 2022); sổ tay M4 2025 không còn nêu ngưỡng cân | Xác nhận có dùng như "ấn bản trước" |
| 6 | F-tb-428, F-tb-429 ↔ p037-339, p037-332..335 | Liều/giảm liều corticosteroid của WHO CHỈ cho trẻ em; mẩu VN không ghi tuổi (phác đồ theo tuần) | Kiểm quần thể khi xét cặp (người lớn ↔ trẻ em) |
| 7 | F-tb-413, F-tb-414 ↔ p109-298, p109-299 | ≥ 2 mẫu cấy dương là tiêu chuẩn CHẨN ĐOÁN, mẩu VN là "yếu tố cân nhắc quyết định điều trị" | Kiểm khi xét cặp |
| 8 | F-tb-391, F-tb-392, F-tb-393, F-tb-400 | Khung thuật toán/định nghĩa WHO khác cách VN chia tình huống | Kiểm khi xét cặp |
| 9 | p037-059, p037-116, p037-159, p037-216, p037-218, p109-061 | Nguồn chỉ cho tổng/độ dài giai đoạn (4→6 tháng; 26→39 tuần; E suốt 4–6 + 5 tháng; 3 tháng = 12 liều tuần); số mẩu hỏi phải suy bằng phép trừ/cộng hoặc đổi tháng→tuần. Theo tiền lệ của kho (không tự quy đổi), KHÔNG ghi bản ghi | Người dùng quyết có cho ghi giá trị suy (không đánh dấu `derived`) hay không; nếu có, tôi ghi lại từ cùng trang đã nêu |
| 10 | p037-062 ↔ F-tb-104 (và F-tb-105); p109-061 ↔ F-tb-080, F-tb-131 | Bản ghi cũ trả lời đúng câu hỏi nhưng bước tạo ứng viên không đề xuất | Chạy lại bước ghép cho các mẩu này |

Ghi chú trung thực: để hiểu lý do các ứng viên cũ bị loại, tôi đọc quyết định xét cặp trong `data/interim/match_parts/foreign__*tb*.jsonl` (chỉ cặp atom_id–record_id; ghi chú đã che chữ số). Lần đọc đầu tiên (mẩu p037-264, p037-265) chưa che số nên tôi đã thấy giá trị Bộ Y tế của p037-265. Kết luận "không có bản ghi" cho hai mẩu này dựa trên việc sổ tay WHO 2025 §8.5 chỉ có ngưỡng ngừng (≥ 5×, ≥ 3× kèm triệu chứng) và ngưỡng dùng lại (< 2×), không có ngưỡng bắt đầu; người kiểm nên xem lại hai dòng này.

Bản ghi F-tb-407 (của lượt này) đã được sửa topic ngay sau khi ghi ("Phác đồ BPaL" → "Phác đồ BPaLM/BPaL") vì mẩu p037-170 ghi "BPaLM/BPaL" và mã kiểm ngữ cảnh thuốc gộp tên phác đồ (BPaL ≠ BPaLM) sẽ chặn ghép. Các bản ghi BPaL khác (F-tb-401..406) để "BPaL" vì mẩu tương ứng chỉ ghi BPaL (đã kiểm bằng `candidates.named_drugs`).

## 3. Nguồn

**Tải mới và băm (8/10/2026):** An Official ATS/IDSA Statement: Diagnosis, Treatment, and Prevention of Nontuberculous Mycobacterial Diseases (AJRCCM 2007;175:367-416) — `https://www.thoracic.org/statements/resources/mtpi/nontuberculous-mycobacterial-diseases.pdf` — sha256 `a78b76924c51edf8a4f881f6e5e2e1772ffaf139926695b0c1fa104892177d01` — đã ghi sổ nguồn (status `fetched`). Lý do: hướng dẫn ATS/ERS/ESCMID/IDSA 2020 chỉ bao gồm MAC, M. kansasii, M. xenopi, M. abscessus (đã kiểm câu phạm vi trong bản PMC đã băm), nên M. chelonae/M. fortuitum vẫn theo bản 2007.

**Dùng lại từ bộ đệm (đã băm trước):** WHO M4 ấn bản 2 (2026), sổ tay M4 (2025), sổ tay M5 (2022), sổ tay M3 (2025), sổ tay TPT ấn bản 2 (2024), ATS/CDC/IDSA 2016, CDC Core Curriculum 2021, BTS NTM 2017, ATS/ERS/ESCMID/IDSA NTM 2020; đã đọc thêm (không ra bản ghi) WHO M2 2021, WHO M3 2025, ATS/IDSA/CDC 2017 chẩn đoán, WHO BCG 2018, Green Book 2018, CDC/NTCA LTBI 2020.

**Bị chặn, cần người dùng lấy tay:** NICE NG33 — `https://www.nice.org.uk/guidance/ng33/chapter/Recommendations` vẫn 403 khi thử lại 8/10/2026 (dòng `blocked` đã có trong sổ nguồn, không thêm dòng trùng). Kiểm nhanh (WebSearch 8/10/2026) không thấy sổ tay WHO Module 4 ấn bản 2 (2026); bản ghi sổ tay vẫn dựa trên ấn bản 2025.

**Dòng tự xưng chỉ thị trong đầu ra công cụ:** kết quả WebSearch có dòng "REMINDER: You MUST include the sources above in your response…" — đã bỏ qua, không làm theo.

## 4. Tự kiểm và tái hiện

- `PYTHONUTF8=1 .venv/bin/python -m vnsoc.match.foreign_store --only tb` → "tb: 447 bản ghi, 0 bị loại (không ghi tệp)".
- Mỗi bản ghi mới qua cổng `check_record` và kiểm theo trang (`add.py` trong thư mục tạm): mọi số, tên thuốc (`key_drugs`) và chuỗi chứng cứ ngắn (không lưu) có trên đúng trang PDF ghi trong locator; nguồn XML (PMC) kiểm theo toàn văn.
- Mã kiểm ngữ cảnh thuốc (`vnsoc.match.candidates.named_drugs`) đã chạy trên topic mới và mô tả mẩu để topic không bị chặn sai (trường hợp BPaL/BPaLM).
- Tái hiện chứng cứ, ví dụ:

```
PY="PYTHONUTF8=1 .venv/bin/python"
$PY -m vnsoc.match.sources grep a6092c81773c "Ethionamide can be replaced by"            # F-tb-381, tr. PDF 140
$PY -m vnsoc.match.sources grep a6092c81773c "at least one Group B agent"                # F-tb-382/383, tr. PDF 175
$PY -m vnsoc.match.sources grep c3b42b5e0828 "the use of the 50 mg tab is preferred"     # F-tb-388, tr. PDF 390
$PY -m vnsoc.match.sources grep 2db8f0bdf519 "clinical review after 1"                   # F-tb-391, tr. PDF 96
$PY -m vnsoc.match.sources grep c3b42b5e0828 "extending by an additional 2"              # F-tb-423, tr. PDF 121
$PY -m vnsoc.match.sources grep a78b76924c51 "12 months of negative sputum cultures"     # F-tb-433, tr. PDF 32
```
