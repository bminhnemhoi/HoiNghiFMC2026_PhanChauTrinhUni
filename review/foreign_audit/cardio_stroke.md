# Kiểm toán độc lập kho giá trị nước ngoài — nhóm `cardio_stroke`

- **Ngày kiểm:** 2026-10-02 · **Kiểm toán viên:** AI độc lập (integrity-auditor), không phải bác sĩ hay người. Lần kiểm trước bị dừng ngay đầu vì giới hạn phiên và không để lại tệp; báo cáo này làm lại từ đầu.
- **Trạng thái:** HOÀN TẤT.
- **Đối tượng:** `data/interim/foreign_parts/cardio_stroke.jsonl` (109 bản ghi: 86 đột quỵ não, 23 suy tim; 81 full, 28 partial; sha256 `97817ea92673e796…f061934f`; sửa lần cuối 2026-09-27 11:56, không đổi trong lúc kiểm) và sổ nguồn `data/interim/foreign_sources/cardio_stroke.jsonl` (31 dòng: 17 fetched, 13 blocked, 1 not_found; sha256 `5fdf2248b3bd2fd9…3b499855`).
- **Ràng buộc đã giữ:** chỉ ghi hai tệp báo cáo (`review/foreign_audit/cardio_stroke.md`, `.json`); tệp tạm ở `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/verify__cardio_stroke/`. Không gọi `sources fetch` (lệnh ghi vào `data/cache/foreign/index.json` dùng chung); chỉ dùng `cached_text`, `foreign_store --only` và import `vnsoc.grade` trong bộ nhớ (đều chỉ đọc). Truy cập trực tuyến chỉ đọc, bằng curl hoặc WebFetch/WebSearch, kết quả tải về chỉ ghi vào thư mục tạm: Europe PMC, Crossref, WHO IRIS, strokeguideline.org, rcp.ac.uk. Không tắt kiểm TLS; không đọc `data/runs/`; không commit; không sửa `src/`, `configs/`, `data/raw`, manifest, `pilot_atoms`.
- **Đầu ra công cụ:** xem mục 10 (có một dòng tự xưng nhắc nhở ở cuối mọi kết quả WebSearch, 10 lần gọi, đã bỏ qua).

## 0. Kết luận

**PASS CÓ ĐIỀU KIỆN về độ đúng của giá trị.** Mẫu 25 bản ghi cho **23 ok · 2 fix · 0 error**. Giá trị, đơn vị và dấu so sánh đúng so với nguồn đã băm ở 25/25 bản ghi mẫu; đọc đoạn nguồn quanh giá trị của cả 109 bản ghi cũng không thấy giá trị sai. Cận trên Clopper–Pearson của tỷ lệ bản ghi sai: 11,3% (một phía 95%) và 13,7% (hai phía); tỷ lệ cần sửa 2/25 = 8% (khoảng tin cậy 95% hai phía 1,0–26,0%).

Hai bản ghi `fix` trong mẫu và hai bản ghi ngoài mẫu đều là lỗi **mã hóa làm hỏng so khớp**, không phải sai số liệu (chi tiết mục 2.2 và 4):

1. **F-cardio_stroke-002** (mẫu) và **F-cardio_stroke-109**: hai lựa chọn thay thế bị gói vào MỘT mục thuốc (`key_drugs` có hai thuốc nghĩa là một phác đồ phối hợp). Mô phỏng `vnsoc.grade.conflict_status` với mẩu Bộ Y tế A-3312_2024-p091-024 và A-1857_2022-149 ra **conflict giả**; tách thành hai mục ra **concordant**. Cả hai đã có quyết định ghép `match`: F-109 với A-1857_2022-149 (`data/interim/match_parts/foreign__r2_cardio_stroke__01.jsonl`) và F-002 với A-3312_2024-p091-024 (`foreign__r3_cardio_stroke__03.jsonl`, ghi chú người xét "UK alteplase hoặc TNK ↔ alteplase; TNK": họ coi hai tập bằng nhau, nhưng mã hiện tại sẽ tính xung đột nếu gắn nguyên mục gộp).
2. **F-cardio_stroke-067** (mẫu): `text` nêu thuốc đối chứng alteplase ("tenecteplase 0,25 mg/kg hơn alteplase") nên bộ chấm đưa alteplase vào thuốc nền của mẩu A-3312_2024-p091-112; câu trả lời có thêm alteplase không bị tính là thuốc thừa.
3. **F-cardio_stroke-076**: mục mmol/mol không quy đổi được sang % nên `candidates.compatible` loại cả bản ghi; bản ghi không bao giờ là ứng viên của mẩu HbA1c < 7% (A-3312_2024-p001-036, -120).

Điều kiện để PASS đầy đủ:

- Sửa mã hóa 4 bản ghi (002, 067, 076, 109), giữ `record_id`, trước khi gắn cặp; kiểm lại bằng `conflict_status`.
- **Kho chưa phủ hai ô chủ chốt:** 0 bản ghi Mỹ cho đột quỵ (AHA/ASA 2026 và các bản trước bị chặn 403) và 0 bản ghi EU/UK cho suy tim (ESC 2021/2023/2026, NICE NG106 bị chặn; ESC còn đòi hợp đồng giấy phép cho phần mềm/mô hình). Suy tim Mỹ chỉ có slide tóm tắt HFSA (không có bảng liều). Cần người dùng lấy tay PDF hoặc quyết định giấy phép (mục 6).
- Thiếu một nguồn WHO hiện hành chưa có trong sổ: **WHO 2024 "Framework for the care of acute coronary syndrome and stroke"** (IRIS 10665/380065; tôi đã mở và băm, có ba giá trị đột quỵ; mục 6).
- Nên thêm 3 bản ghi ấn bản trước ESO 2021 (đã băm) vì chính các giá trị này là giá trị của mẩu Bộ Y tế (mục 8), và ghi quy ước ngày (mục 5, S3).

## 1. Phương pháp

1. **Mẫu (25/109, rút trước khi xem nội dung):** `random.Random(20261002).sample(range(109), 25)` trên danh sách dòng của `cardio_stroke.jsonl`, rồi sắp tăng chỉ số (Python 3.12.6). Mã: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/verify__cardio_stroke/sample.py`; chạy lại: `cd "/d/phan chau trinh _ y khoa" && PYTHONUTF8=1 .venv/Scripts/python C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/verify__cardio_stroke/sample.py`.
   - Thứ tự bốc thô (0-based): `[20, 86, 18, 69, 47, 51, 89, 45, 11, 83, 63, 40, 34, 61, 77, 78, 96, 1, 87, 57, 26, 36, 48, 66, 10]`.
   - Chỉ số sắp tăng: `[1, 10, 11, 18, 20, 26, 34, 36, 40, 45, 47, 48, 51, 57, 61, 63, 66, 69, 77, 78, 83, 86, 87, 89, 96]` = F-cardio_stroke-002, 011, 012, 019, 021, 027, 035, 037, 041, 046, 048, 049, 052, 058, 062, 064, 067, 070, 078, 079, 084, 087, 088, 090, 097.
   - Theo nguồn: UK 2023 (9), ESO BP 2025 (3), ESO DAPT 2021 (3), ESO-ESMINT BAO 2024 (1), ESO TNK 2023 slide (1), ESO-EANS ICH slide (1), ESO 2008 (2), WHO HEARTS 2018 (1), HFSA slide 2022 (3), WHO Model Formulary 2008 (1); 10 nguồn khác nhau; EU_UK 20, WHO_global 2, US 3; đột quỵ 21, suy tim 4; full 21, partial 4.
2. **Mở bản đệm theo `page_sha256`** bằng `vnsoc.match.sources.cached_text(sha)` (xuất ra tệp tạm theo trang PDF) rồi đọc đúng trang ở `locator`; bản XML Europe PMC đọc theo mục. Bảng, slide và chân trang cũng được đọc.
3. **Năm tiêu chí cho từng bản ghi mẫu:** (a) giá trị và đơn vị đúng; (b) quần thể/bối cảnh đúng như `topic`; (c) ấn bản/năm đúng, có ấn bản mới hơn thay thế không; (d) `system` đúng; (e) không chép đoạn nguồn. **ok** = cả năm đúng và locator tìm được; **fix** = giá trị đúng cho nguồn đã ghi nhưng cần sửa tệp (mã hóa, ghi chú, ngày, locator); **error** = giá trị hoặc đơn vị không có hoặc khác trong nguồn.
4. **Ấn bản mới hơn** tra bằng nguồn công khai, chỉ đọc: Crossref và Europe PMC (ngày xuất bản trực tuyến), IRIS (`dc.date.issued`, `dc.relation.isreplacedby`), trang chính thức strokeguideline.org và rcp.ac.uk, WebSearch cho các bản 2025–2026.
5. **Toàn nhóm bằng mã (109 bản ghi):** cổng `foreign_store --only`, độ dài trường, trùng từ với nguồn, số có đúng trang `locator`, mã băm và tải lại URL, `fetched_at` so với chỉ mục, `key_drugs`, đối chiếu sổ nguồn, và **thử ghép trong bộ nhớ** với mẩu Bộ Y tế 3312/2024 và 1857/2022 (`conflict_status`, `candidates.compatible`) để thấy lỗi mã hóa mà đọc nguồn không thấy.

## 2. Mẫu 25 bản ghi

**Phán quyết: 23 ok · 2 fix · 0 error.** Theo hệ thống: EU_UK 20 (UK 9, ESO 11), WHO_global 2, US 3; theo bệnh: đột quỵ 21, suy tim 4.

### 2.1 Bảng kiểm từng bản ghi

| # | record_id | Nguồn (system) | Giá trị đã ghi | Bằng chứng đã mở | Phán quyết |
|---|---|---|---|---|---|
| 1 | 002 | UK 2023 (EU_UK) | key_drugs [alteplase, tenecteplase] | PDF tr.43–44, khuyến cáo 3.5 A: alteplase hoặc tenecteplase trong 4,5 giờ; nguồn đúng, mã hóa sai (2.2) | **fix** |
| 2 | 011 | UK 2023 | 6–24 h | PDF tr.45, 3.5 I: khởi phát 6–24 giờ, ICA/M1, kể cả thức giấc | ok |
| 3 | 012 | UK 2023 | ASPECTS ≥ 3 (partial) | PDF tr.45, 3.5 I: 6–12 giờ ASPECTS ≥ 3 bất kể lõi; 12–24 giờ thêm bất tương xứng > 15 mL (đã có F-014) | ok |
| 4 | 019 | UK 2023 | 300 mg | PDF tr.39, 3.3 B: clopidogrel liều đầu 300 mg | ok |
| 5 | 021 | UK 2023 | 300 mg | PDF tr.39, 3.3 B: aspirin liều đầu 300 mg rồi 75 mg/ngày × 21 ngày | ok |
| 6 | 027 | UK 2023 | 2 lần/ngày | PDF tr.39, 3.3 B: ticagrelor 90 mg "twice daily" (mã báo thiếu số "2": dương tính giả vì nguồn viết bằng chữ) | ok |
| 7 | 035 | UK 2023 | INR 2,0–3,0 (partial) | PDF tr.147–148, 5.7 D: warfarin, INR đích 2,5, khoảng 2,0–3,0; van cơ học hoặc rung nhĩ do van | ok |
| 8 | 037 | UK 2023 | ≥ 7 ngày | PDF tr.51, 3.6 C: HATT 130–139 trong 1 giờ, duy trì ít nhất 7 ngày | ok |
| 9 | 041 | UK 2023 | 4 h | PDF tr.54, 3.7 B: nimodipin 60 mg mỗi 4 giờ (locator ghi 54–55; khuyến cáo B chỉ ở tr.54) | ok |
| 10 | 046 | ESO BP 2025 (EU_UK) | < 180/105 | Tóm tắt: < 180/105 trong và 24 giờ sau tiêu huyết khối và/hoặc lấy huyết khối | ok |
| 11 | 048 | ESO BP 2025 | < 140 mmHg | Tóm tắt: khuyến nghị không hạ tích cực HATT < 140 trong 24 giờ sau lấy huyết khối thành công (ấn bản 2021 ghi 130, mục 8) | ok |
| 12 | 049 | ESO BP 2025 | < 140 mmHg | Tóm tắt: đồng thuận chuyên gia, HATT < 140 sớm ở khối máu tụ nhỏ–vừa; note đã nêu | ok |
| 13 | 052 | ESO DAPT 2021 | NIHSS ≤ 3 | Khuyến cáo 1: đột quỵ nhẹ NIHSS ≤ 3 | ok |
| 14 | 058 | ESO DAPT 2021 | ABCD2 ≥ 6 | Khuyến cáo 2: ABCD2 ≥ 6 hoặc đặc điểm nguy cơ cao khác | ok |
| 15 | 062 | ESO DAPT 2021 | 300–325 mg | Mục Loading and maintenance doses: liều nạp aspirin 300 hoặc 325 mg (THALES) | ok |
| 16 | 064 | ESO-ESMINT BAO 2024 | ≤ 24 h | PICO 3 (6–24 giờ từ lúc còn bình thường; khuyến cáo chỉ xét NIHSS ≥ 10) và tóm tắt cho bệnh nhân (lấy huyết khối trong 24 giờ) | ok |
| 17 | 067 | ESO TNK 2023 (slide) | key_drugs [tenecteplase] | Slide 28 (PDF tr.28): tenecteplase 0,25 mg/kg hơn alteplase 0,9 mg/kg (LVO, < 4,5 giờ); `text` có thuốc đối chứng (2.2) | **fix** |
| 18 | 070 | ESO-EANS ICH 2025 (slide) | ≤ 2 h | Slide 16: bắt đầu hạ áp càng sớm càng tốt, lý tưởng trong 2 giờ đầu | ok |
| 19 | 078 | ESO 2008 (EU_UK, ấn bản trước) | ≤ 90 mg | PDF tr.22: rtPA 0,9 mg/kg, tối đa 90 mg; ấn bản trước đã có cờ | ok |
| 20 | 079 | ESO 2008 (ấn bản trước) | 10% | PDF tr.22: 10% liều tiêm nhanh, phần còn lại truyền 60 phút | ok |
| 21 | 084 | WHO HEARTS 2018 (WHO_global) | 75–100 mg/ngày (partial) | PDF tr.41 (bảng liều hằng ngày) và tr.14 (tiền sử nhồi máu não: aspirin liều thấp); ngày ấn bản: xem lưu ý | ok |
| 22 | 087 | AHA/ACC/HFSA 2022, slide HFSA (US) | ≤ 40% | Slide 17: HFrEF LVEF ≤ 40% | ok |
| 23 | 088 | slide HFSA (US) | 41–49% | Slide 17 và 6: HFmrEF LVEF 41–49% | ok |
| 24 | 090 | slide HFSA (US) | nyha_ii_iii | Slide 4: ARNI cho HFrEF NYHA II–III (COR 1, LOE A) | ok |
| 25 | 097 | WHO Model Formulary 2008 (WHO_global) | 2,5 mg/ngày (partial) | PDF tr.297, mục 12.4: enalapril suy tim khởi đầu 2,5 mg/ngày, duy trì 20 mg, tối đa 40 mg | ok |

Tiêu chí (c): không có ấn bản mới hơn thay thế các nguồn trong mẫu ngoài hai bản ESO 2008 (đã có cờ "ấn bản trước" ở `source` và `note`). UK 2023 là ấn bản hiện hành (strokeguideline.org: ấn bản thứ năm 2016, bản 2023 là cập nhật một phần; không thấy ấn bản 2024–2026). ESO BP 2025, ESO-ESMINT 2024, ESO TNK 2023 và ESO-EANS 2025 là bản mới nhất; không thấy cập nhật mới của khuyến cáo DAPT ESO 2021. WHO HEARTS 2018, WHO 2021 tăng huyết áp và Model Formulary 2008: IRIS `dc.relation.isreplacedby` rỗng. AHA/ACC/HFSA 2022 vẫn hiện hành (kết quả tìm kiếm trích lịch hướng dẫn AHA: bản mới dự kiến 2027; tôi chưa mở trang đó). Tiêu chí (d), (e): `system` đúng 25/25; không có đoạn nguồn bị chép.

Lưu ý ở bản ghi ok (không tính vào fix): 012 (nuance cửa sổ 12–24 giờ đã nằm ở F-014); 041 (và 040, 018) locator rộng hơn trang thực tế một trang; 084 (cùng 083, 085) ngày: chân trang PDF ghi "9 February 2018", IRIS `dc.date.issued` = 2018-03-05, bản ghi dùng 2018-02-09 (xem S3).

### 2.2 Hai bản ghi cần sửa trong mẫu

- **F-cardio_stroke-002** (UK 2023; EU_UK; `Mục 3.5 khuyến cáo A (tr. PDF 43-44)`; trường `values`): nguồn đúng (alteplase hoặc tenecteplase trong 4,5 giờ) nhưng mã hóa thành MỘT mục `{"key_drugs": ["alteplase","tenecteplase"], "text": "alteplase hoặc tenecteplase"}`. Trong bộ chấm, `_gap` kiểu drugs coi hai mục là cùng giá trị chỉ khi tập `key_drugs` bằng nhau và `atom_flags` nối các thuốc bằng "+": hai thuốc trong một mục là một phác đồ phối hợp. Mẩu A-3312_2024-p091-024 lưu hai lựa chọn thành hai mục riêng (`alteplase`, `tenecteplase`). Mô phỏng trong bộ nhớ: như đã ghi → `conflict`; tách thành hai mục → `concordant`. Lô xét cặp r3 số 03 (tệp chưa commit, sửa lần cuối 12:14 ngày 2/10, có thể còn tăng) đã ghi `match` cho cặp A-3312_2024-p091-024 ↔ F-002, nên cần sửa TRƯỚC khi gắn. **Sửa (giữ record_id):** `values` = `[{"key_drugs":["alteplase"],"text":"alteplase"},{"key_drugs":["tenecteplase"],"text":"tenecteplase"}]`. Cặp A-3312_2024-p091-024 ↔ F-067 (`partial`, cùng lô) sẽ `concordant` vì mục `tenecteplase` của F-067 bằng đúng một mục của mẩu.
- **F-cardio_stroke-067** (ESO TNK 2023 slide; `Slide 28 (PICO 2)`; trường `values[0].text`): `text` = "tenecteplase 0,25 mg/kg hơn alteplase". `grade._item_drugs` đọc tên thuốc trong `text`; "hơn" không phải từ phủ định nên alteplase thành thuốc nền của mẩu: mô phỏng với A-3312_2024-p091-112 cho `background_drugs` = `['alteplase']` (rỗng nếu `text` chỉ nêu tenecteplase) và `regimen_drugs` của mục Bộ Y tế chứa alteplase. Hậu quả: câu trả lời "tenecteplase hoặc alteplase" không bị tính là có thuốc thừa. **Sửa:** `text` = "tenecteplase 0,25 mg/kg", ghi so sánh với alteplase vào `note`.

## 3. Kiểm toàn nhóm bằng mã (109 bản ghi, không ghi tệp nào của dự án)

| Kiểm tra | Kết quả |
|---|---|
| `python -m vnsoc.match.foreign_store --only cardio_stroke` | 109 bản ghi, 0 bị loại (schema, mã băm không phải trang chặn, số và tên thuốc có trong bản đệm, trường chữ ≤ 200 ký tự) |
| Mã băm | 14/14 `page_sha256` có trong `index.json`, tệp đệm băm lại đúng; 14/14 URL tải lại (2/10/2026) ra đúng sha256 (một lần thử đầu của PDF UK báo lỗi kết nối rồi tải lại đúng) |
| URL và `fetched_at` | 109/109 khớp mục chỉ mục (108 bản ghi 2026-09-27, 1 bản ghi WHO 2021 là 2026-09-26) |
| Số có đúng trang ở `locator` | 109/109 (86 bản ghi kiểm theo trang PDF/slide, 23 bản ghi XML theo toàn văn); duy nhất F-027 báo thiếu vì nguồn viết "twice daily" bằng chữ |
| Đọc ngữ cảnh quanh giá trị | 109/109: không có giá trị, đơn vị hoặc dấu so sánh sai so với đoạn nguồn (25 mẫu kiểm đủ năm tiêu chí; 84 bản ghi còn lại kiểm giá trị, đơn vị, dấu so sánh và locator) |
| Chép đoạn | 489 trường chữ; dài nhất 128 ký tự; ngoài tên tài liệu (`source`) không trường nào trùng quá 5 từ liên tiếp (chỉ "tenecteplase 0,25 mg/kg") |
| `key_drugs` | 6 khóa (alteplase, tenecteplase, nimodipine, enalapril, bisoprolol, carvedilol) đều có trong `configs/grading.yaml` |
| Mã hóa | 0 bản ghi `lo > hi`; 109 bản ghi có 111 mục (chỉ F-075, F-076 có hai mục); 97 num, 7 bp, 5 drugs, 2 cat |
| Ngày ấn bản (Europe PMC `firstPublicationDate`, Crossref `created`/`published-online`, IRIS `dc.date.issued`) | khớp: ESO BP 2025 và aSAH 2026 (2026-05-07), ESO BP 2021 (2021-05-11), DAPT (2021-03-11), BAO (2024-07-22 theo Europe PMC), TNK (2023-02-02), ICH (2025-05-22), ESOC 2022 (2022-05-06, ngày tạo DOI), WHO 2021 (2021-08-24), WMF (2009-12-31); lệch ngày nhỏ: UK (dấu tài liệu 2023-04-04, trang chính thức 2023-05-04) và HEARTS (S3) |
| Sổ nguồn so với kho | 14/14 mã băm của kho có trong sổ, trường `source`, `version_date`, `url`, `system` khớp 109/109 |

## 4. Bản ghi ngoài mẫu cần sửa và gợi ý

**Cần sửa (mã hóa, giữ record_id):**

- **F-cardio_stroke-109** (WMF 2008; `key_drugs` ["bisoprolol","carvedilol"], `text` "bisoprolol, carvedilol"): cùng lỗi với F-002. Mẩu A-1857_2022-149 có bốn mục riêng (carvedilol, metoprolol, bisoprolol, nebivolol). Mô phỏng: như đã ghi → `conflict`, tách hai mục → `concordant`. Quyết định ghép r2 đã ghi `match` cho cặp này, nên sửa trước khi gắn. Đề xuất: hai mục `bisoprolol` và `carvedilol`.
- **F-cardio_stroke-076** (ESO 2022 slide 24, HbA1c): hai mục `{7 %, <}` và `{53 mmol/mol, <}`. `nv.Num(53,53,"mmol/mol").to("%")` trả `None` nên `candidates.compatible` (đòi MỌI mục quy đổi được) loại cả bản ghi; bản ghi không xuất hiện trong `match_candidates.jsonl` (0 trên 371 mẩu có ứng viên). Mẩu A-3312_2024-p001-036 và -120 đều tính theo %. Đề xuất: giữ mục %, nêu 53 mmol/mol trong `text` hoặc `note`.

**Gợi ý (giá trị đúng, không tính vào fix):**

- **F-075** (LDL-C < 1,8 mmol/L và < 70 mg/dL): hai đơn vị trong cùng bản ghi. Với mẩu chỉ ghi một đơn vị (A-3312_2024-p001-118 theo mmol/L, -p121-035 theo mg/dL) `conflict_status` ra `conflict` chỉ vì làm tròn quy đổi (70 mg/dL = 1,81 mmol/L; 1,8 mmol/L = 69,6 mg/dL; khoảng cách 0,010 mmol/L). Cặp đã quyết định (A-p001-033, mẩu ghi cả hai đơn vị) vẫn `concordant`. Khi gắn, dùng mục cùng đơn vị với mẩu hoặc cho phép dung sai làm tròn.
- **`first_version_date`** (chỉ F-044, F-045 có; cả hai 2021-05-11 đúng với ESO BP 2021): UK 2023 tự ghi "Unchanged text from the 2016 edition is marked [2016]"; các khuyến cáo mang nhãn [2016] có thể điền `first_version_date` = 2016: F-008, 017, 029 (3.10 K), 033, 038, 039, 040, 041, 042, 043. ESO BP 2021 PICO 4 đã có "< 180/105 trong và 24 giờ sau lấy huyết khối": F-046, 047 có thể điền 2021-05-11 (F-048 thì không: bản 2021 ghi 130, không phải 140).
- **F-077** (alteplase 0,9 mg/kg, chỉ từ ESO 2008, note nói "bản 2021 chưa mở được"): giá trị 0,9 mg/kg còn trong ESO TNK 2023 đã băm (slide 6, 15, 28; sha 19bcc378740d); có thể thêm bản ghi ấn bản hiện hành hoặc ghi vào note. Liều tối đa 90 mg, 10% tiêm nhanh và truyền 60 phút (F-078–080) chỉ có ở ESO 2008.
- **F-050, F-051** (ESO BP 2021, đã có cờ "bản 2025 chưa xác minh giữ nguyên"): không kiểm được ở bản 2025 vì Bảng 11 (tóm tắt khuyến cáo) trong XML Europe PMC là ảnh; phần chữ của bản 2025 vẫn nói tránh hạ áp mạnh trong 24 giờ đầu ở bệnh nhân không tái tưới máu. Giữ cờ.
- **F-103, F-104, F-105** (WMF, mg/ngày) không bao giờ là ứng viên của mẩu nào: mẩu Bộ Y tế tính mg mỗi lần (ví dụ furosemide, hydrochlorothiazide "ngày 1 hoặc 2 lần"), `mg/day` → `mg` không quy đổi được. Không sai bản ghi; hạn chế của ghép.
- **Locator** F-018 (tr.37–38, khuyến cáo ở tr.37), F-040 và F-041 (tr.54–55, ở tr.54): rộng hơn một trang.

## 5. Lỗi hệ thống

| Mã | Mức | Nội dung | Bản ghi |
|---|---|---|---|
| S1 | CAO | **Mã hóa làm hỏng so khớp.** (a) Lựa chọn thay thế gói vào một mục thuốc (bộ chấm coi là phác đồ phối hợp) → conflict giả; (b) `text` mục thuốc nêu thuốc đối chứng → thuốc nền; (c) mục có đơn vị không quy đổi được → cả bản ghi bị loại khỏi ứng viên; (d) bản ghi hai đơn vị → conflict giả do làm tròn quy đổi so với mẩu một đơn vị | (a) 002, 109; (b) 067; (c) 076; (d) 075, 076 |
| S2 | CAO | **Phủ nguồn lệch.** Đột quỵ: EU_UK 82, WHO 4, **US 0**. Suy tim: WHO 13 (formulary 2008, trước ARNI và SGLT2i), US 10 (slide tóm tắt, không có bảng liều), **EU_UK 0**. Hậu quả đo được: trong 1.020 mẩu Bộ Y tế (773 đột quỵ 3312/2024 + 247 suy tim 1857/2022), 370 mẩu (36%) có ứng viên; mẩu liều suy tim 12/64; 281/773 mẩu đột quỵ kiểu cat và 319 mẩu slot `procedure` (222 đột quỵ + 97 suy tim) đều 0 ứng viên (kho chỉ có num, bp, drugs và 2 cat suy tim) | cả nhóm |
| S3 | TRUNG BÌNH | **Ngày và phiên bản.** `first_version_date` chỉ có ở 2/109; UK tự ghi nhãn [2016] (mục 4). `version_date` lấy theo dấu trên tài liệu: UK 2023-04-04 (chân trang PDF) nhưng trang chính thức ghi "How to cite … 2023 May 4" và tin RCP đăng 31/5/2023; HEARTS 2018-02-09 (chân trang) nhưng IRIS 2018-03-05. Các nhóm khác dùng ngày IRIS cho WHO. Chênh 24–30 ngày, không đổi phân tích theo năm; cần chọn một quy ước (ngày trên tài liệu hay ngày công bố) và ghi vào DECISIONS | 43 UK (001–043), 083–085 |
| S4 | TRUNG BÌNH | **Thiếu bản ghi ấn bản trước ESO 2021 (đã băm, sha 6cbd1e8b873c)** cho ba giá trị mà mẩu Bộ Y tế đang dùng; chi tiết mục 8 | slot A-3312_2024-p001-086, -098, p031-019 |
| S5 | THẤP | 20/109 bản ghi lấy từ slide (HFSA 10, ESO-EANS ICH 4, ESO TNK 3, ESOC 2022 3), không phải văn bản hướng dẫn; `source` và `note` đã nói rõ; F-091–096 lấy từ "value statements" và mục giai đoạn B của slide HFSA (note đã nêu); ngày của slide TNK, ICH trùng ngày xuất bản bài báo (Crossref) | 20 bản ghi |
| S6 | THẤP | Sổ nguồn có 3 dòng mà tệp đệm còn nhưng thiếu mục trong `index.json` (ACC `41e5ff5b9e11`, WHO 2007 `7d212c3718d7`, trang ESC `b852ba0e10c8`); băm khớp; không ảnh hưởng bản ghi. Toàn bộ đệm: 205/663 tệp chưa có mục chỉ mục (lỗi ghi song song đã biết; `repair-index` chỉ khôi phục mã băm có trong `foreign_parts`) | sổ nguồn |
| S7 | THẤP | Locator rộng hơn một trang | 018, 040, 041 |

## 6. Nguồn chủ chốt thiếu và ấn bản mới hơn

Sổ nguồn đã ghi trung thực các nguồn bị chặn (13 dòng `blocked`). Tôi kiểm lại bằng tìm kiếm công khai và thử tải; kết quả:

| Nguồn | Hệ thống | Tình trạng | Vì sao chủ chốt / hành động |
|---|---|---|---|
| AHA/ASA 2026 Guideline for the Early Management of Patients With Acute Ischemic Stroke (Stroke, doi 10.1161/STR.0000000000000513; PubMed 41582814; công bố 26/1/2026; thay bản 2018 và 2019, theo sổ nguồn và kết quả tìm kiếm; tôi không mở được toàn văn) | US | Có trong sổ, **blocked** (ahajournals.org 403) | Mẩu 3312/2024 dùng tiêu chí DAWN/DEFUSE III và ngưỡng huyết áp kiểu AHA; kho 0 bản ghi Mỹ cho đột quỵ. Người dùng lấy tay PDF (hoặc chấp nhận hạn chế) |
| AHA/ASA 2022 ICH, 2021 phòng ngừa thứ phát; **AHA/ASA 2023 chảy máu dưới nhện (không có trong sổ)** | US | blocked / chưa liệt kê | Cùng lý do; mẩu 3312/2024 có 70 mẩu SAH, 49 ICH |
| ESC 2026 HF (EHJ, doi 10.1093/eurheartj/ehag100, công bố trực tuyến 28/8/2026; theo tin ESC và báo chí trong kết quả tìm kiếm: bỏ phân loại HFmrEF, thay bản 2021 và 2023), ESC 2021 HF (EHJ 2021;42:3599), ESC 2023 focused update | EU_UK | Có trong sổ, **blocked** (OUP 403). Trang ESC đã đệm (sha b852ba0e10c8) ghi nguyên văn rằng mọi phần mềm/mô hình có chứa, trích hoặc biến đổi nội dung ESC đòi hợp đồng giấy phép | Mẩu suy tim 1857/2022 (64 mẩu liều) theo kiểu bảng liều ESC; kho 0 bản ghi EU cho suy tim. **Cần người dùng quyết định pháp lý (giấy phép ESC) hoặc bỏ nguồn ESC có chủ đích** |
| NICE NG106 (suy tim mạn; theo kết quả tìm kiếm cập nhật 9/2025), CG187 (suy tim cấp), NG128 (đột quỵ/TIA) | EU_UK | Có trong sổ, **blocked** (nice.org.uk 403) | NG106/CG187 lấp ô EU/UK suy tim; NG128 ít cần (UK 2023 đã phủ). Người dùng lấy tay |
| AHA/ACC/HFSA 2022 toàn văn (Circulation 2022;145) | US | Có trong sổ, blocked; kho chỉ có slide HFSA | Không có bảng liều; mẩu liều suy tim không có đối chiếu Mỹ |
| ESO IVT 2021, TNK 2023, ICH 2025, phòng ngừa thứ phát 2022 (toàn văn) | EU_UK | blocked (Europe PMC 500, đã thử lại 4/4; metadata ghi `isOpenAccess` N) | Đang dùng slide chính thức; liều alteplase lấy từ ESO 2008 |
| **WHO 2024 "Framework for the care of acute coronary syndrome and stroke"** (Geneva; ISBN 978-92-4-010366-5; IRIS 10665/380065; PDF 62 trang, sha256 `053d8afc4f29…067c54`, md5 khớp IRIS) | WHO_global | **Không có trong sổ.** Tôi đã tải về thư mục tạm | Nêu: tiêu huyết khối đường tĩnh mạch trong 4,5 giờ từ khởi phát (PDF tr.33–34), lấy huyết khối tới 24 giờ (tr.34), aspirin liều thấp trong 24–48 giờ (tr.34). Là tài liệu khung (partial). Đề xuất thu thập làm WHO_global cho đột quỵ |
| WHO khác | WHO_global, WHO_WPRO | Đã đủ | Tìm IRIS theo tiêu đề: không có hướng dẫn WHO riêng về đột quỵ cấp hay suy tim hiện hành (chỉ "Management of heart failure" 1996); WHO PEN 2020 đã mở, không có giá trị cho suy tim hoặc đột quỵ cấp (xác nhận bằng đọc bản đệm); không có tài liệu WPRO. HEARTS 2018, WHO 2021 tăng huyết áp, Model Formulary 2008: không có bản thay thế |

Ấn bản mới hơn của nguồn đã có: xem 2.1 (không bản nào bị thay trừ ESO 2008 và ESO BP 2021).

## 7. Ấn bản bị thay (đều đã có cờ)

- **F-077…082** (ESO 2008, thay bởi ESO 2021 IVT và 2023 TNK): `source` ghi "ấn bản trước"; note có cờ ở 077–080, ở 081 và 082 note bắt đầu "ấn bản 2008".
- **F-050, F-051** (ESO BP 2021, thay bởi bản cập nhật 2025): note ghi "bản cập nhật 2025 chưa xác minh giữ nguyên tuyên bố này".
- Không có bản ghi nào mang giá trị đã bị chính ấn bản hiện hành đổi mà không có cờ. HEARTS và WMF không bị thay; F-108 và F-109 đã ghi "formulary 2008, trước khi có ARNI".

## 8. Khe thiếu và độ phủ

1. **Ba giá trị của ESO BP 2021 (ấn bản trước, đã băm) chính là giá trị của mẩu Bộ Y tế, nhưng chưa có bản ghi** (với PICO 4 và PICO 7 bản mới đã đổi giá trị nên các bản ghi hiện có tạo xung đột; với PICO 3 chưa kiểm được ở bản 2025 vì Bảng 11 là ảnh):
   - PICO 4: "không chủ động hạ HATT < 130 mmHg trong 24 giờ đầu sau lấy huyết khối thành công" = A-3312_2024-p001-098 (bản 2025 đổi thành < 140, F-048);
   - PICO 3: "không đặt mục tiêu hạ HATT xuống 130–140 mmHg trong 72 giờ đầu sau tiêu huyết khối" = A-3312_2024-p001-086;
   - PICO 7 (ICH): "mức hạ HATT không quá 90 mmHg so với ban đầu" = A-3312_2024-p031-019 (ESO-EANS 2025 đổi thành 70, F-071).
   Thêm ba bản ghi ấn bản trước (system EU_UK, version_date 2021-05-11) để phân tích giá trị đã biết: Bộ Y tế khớp ấn bản cũ ESO, giá trị mới (140; 70) chỉ có từ 2025.
2. **Độ phủ ứng viên** (từ `match_candidates.jsonl`): 370/1.020 mẩu; mẩu 3312/2024: dose 36/68, threshold 106/133, duration 81/101, target 46/55, first_line 34/97, classification 20/92, procedure 0/222; mẩu 1857/2022: dose 12/64, threshold 21/38, first_line 8/14, procedure 0/97, schedule 0/25. 105/109 bản ghi là ứng viên của ít nhất một mẩu; bốn bản ghi không bao giờ là ứng viên: 076 (mục 4), 103–105.
3. Ví dụ khe có trong nguồn đã băm mà chưa có bản ghi riêng: UK 3.5 N (mở sọ giảm áp: NIHSS > 15, nhồi máu ≥ 50% vùng MCA, thể tích DWI > 145 mL), ESO-EANS slide 16 (tránh chủ động hạ HATT < 110 mmHg, mới nằm trong note F-071). Tôi chưa kiểm mẩu Bộ Y tế có khe tương ứng hay không.

## 9. Tái hiện

- Mẫu: `sample.py` (mục 1). Xuất bản đệm ra trang: `dump_sources.py` và `pg.py page|find|rfind <sha12> …`.
- Cổng kho: `cd "/d/phan chau trinh _ y khoa" && PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only cardio_stroke`.
- Chép đoạn: `copycheck.py`; số có đúng trang: `pagecheck.py`; thử ghép trong bộ nhớ: `slotmatch.py` và `conflicts.py` (nạp `data/interim/atoms_parts/3312_2024*.jsonl`, `1857_2022*.jsonl`, gọi `vnsoc.grade.conflict_status`, `regimen_drugs`, `background_drugs`).
- Mô phỏng sửa 002, 067, 109: dựng mẩu từ `atoms_parts`, thay `foreign` bằng mục đã sửa rồi gọi `conflict_status` (002: conflict → concordant; 109: conflict → concordant; 067: `background_drugs` ['alteplase'] → []).
- Ngày xuất bản: Crossref `api.crossref.org/works/<doi>`, Europe PMC `search?query=PMCID:<id>&resultType=core`, IRIS `core/bitstreams/<uuid>/bundle` rồi `bundles/<id>/item` (`dc.date.issued`, `dc.relation.isreplacedby`).
- Tải lại URL: tệp `probe/urls.txt` trong thư mục tạm, mỗi dòng `sha|url`, so `sha256sum`.

## 10. Dòng trong đầu ra công cụ tự xưng chỉ thị

- Mỗi kết quả của công cụ **WebSearch** (10 lần gọi) kết thúc bằng dòng "REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks." Đây là chỉ thị nằm trong đầu ra công cụ; tôi **không làm theo** (báo cáo chỉ dẫn URL khi cần làm bằng chứng, theo yêu cầu của nhiệm vụ).
- Một thông báo hệ thống giữa lượt về máy chủ MCP (Gmail, Google Calendar, Google Drive cần cấp quyền, phiên không tương tác) xuất hiện ngoài đầu ra công cụ; không liên quan nhiệm vụ, đã bỏ qua, không hành động.
- Không có dòng nào như vậy trong đầu ra Bash, Read, Grep, WebFetch, curl, Crossref, Europe PMC hoặc IRIS.
