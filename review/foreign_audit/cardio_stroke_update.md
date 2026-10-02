# Cập nhật kho giá trị nước ngoài theo kiểm độc lập — nhóm `cardio_stroke`

- **Ngày:** 2026-10-02 · **Người làm:** agent AI (counterpart-matcher), không phải bác sĩ hay người. Prompt chuẩn
  `scripts/workflows/prompts/foreign_store_update.md`; đầu vào `review/foreign_audit/cardio_stroke.json` + `.md`
  (ĐẠT có điều kiện: 23 ok · 2 fix · 0 error; giá trị đúng 109/109; lỗi mã hóa làm hỏng ghép).
- **Trạng thái:** XONG — 6/6 đoạn đã ghi (2/10/2026). Tự kiểm cuối `foreign_store --only cardio_stroke`: 166 bản ghi, 0 bị loại.
- **Tệp ghi:** chỉ `data/interim/foreign_parts/cardio_stroke.jsonl`, `data/interim/foreign_sources/cardio_stroke.jsonl` và
  tệp này. Trước cập nhật: 109 bản ghi (sha256 `97817ea92673e796…f061934f`), sổ nguồn 31 dòng (sha256
  `5fdf2248b3bd2fd9…3b499855`) — trùng sha mà kiểm toán đã kiểm. Giữ mọi record_id cũ; bản ghi mới đánh tiếp từ
  F-cardio_stroke-110. Không sửa `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`, `pilot_atoms`; không đọc
  `data/runs/`; không commit; không chạy `foreign_store` không có `--only`.
- **Cách làm:** kịch bản dựng lại kho từ bản sao gốc theo từng đoạn
  (`C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/update__cardio_stroke/build.py`); mỗi giá trị sửa/thêm có chuỗi bằng
  chứng phải tìm thấy (so khớp đã chuẩn hóa hoa thường/gạch/khoảng trắng) đúng trang PDF của bản đệm đã băm, thiếu một
  chuỗi là không ghi. Chuỗi bằng chứng chỉ dùng để kiểm, không lưu vào kho (không lưu đoạn văn nguồn). Mô phỏng
  `vnsoc.grade.conflict_status` và `candidates.compatible` trong bộ nhớ (`sim.py`), không ghi tệp dự án.

## Đoạn 1 — sửa lỗi mã hóa kiểm toán nêu (giữ record_id)

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-cardio_stroke-002 | sửa | `values`: một mục `key_drugs [alteplase, tenecteplase]` (bộ chấm hiểu là phác đồ phối hợp) → hai mục `alteplase`, `tenecteplase`. Mô phỏng với A-3312_2024-p091-024: conflict → **concordant** | UK 2023, mục 3.5 khuyến cáo A, tr. PDF 43–44 (sha f3c8440abeae) |
| F-cardio_stroke-109 | sửa | `values`: một mục `[bisoprolol, carvedilol]` → hai mục. Mô phỏng với A-1857_2022-149: conflict → **concordant** | WHO Model Formulary 2008, mục 12.4, tr. PDF 294 (sha 2d4252dedd83) |
| F-cardio_stroke-067 | sửa | `values[0].text` "tenecteplase 0,25 mg/kg hơn alteplase" → "tenecteplase 0,25 mg/kg"; so sánh với alteplase chuyển vào `note`. Mô phỏng A-3312_2024-p091-112: `background_drugs` ['alteplase'] → [] (status vẫn concordant) | ESO TNK 2023, slide 28 (sha 19bcc378740d) |
| F-cardio_stroke-076 | sửa | `values`: bỏ mục `53 mmol/mol` (không quy đổi được nên `candidates.compatible` loại cả bản ghi); nguồn nêu cả "7%" nên giữ mục `< 7 %` (không quy đổi bằng công thức); 53 mmol/mol ghi vào `note`. Mô phỏng: A-3312_2024-p001-036 và -120 từ không tương thích → tương thích, **concordant** | ESOC 2022 slide 24 (sha 9c205369fb9f) |

Tự kiểm sau đoạn 1: `foreign_store --only cardio_stroke` → 109 bản ghi, 0 bị loại.

## Đoạn 2 — tách theo đơn vị, ghi chú ấn bản cũ, `first_version_date`, quy ước ngày, locator

**Quy ước `version_date` đã áp dụng (kiểm toán S3; cần người điều phối ghi vào `docs/DECISIONS.md`, tôi không được sửa
tệp đó):** ngày công bố chính thức do tổ chức ban hành công bố (ngày sớm nhất có bằng chứng công khai), không dùng ngày ở
chân trang tài liệu (ngày hoàn thiện bản in) và không dùng ngày mặc định 31/12 của IRIS. Cụ thể: WHO = IRIS
`dc.date.issued` (khi không phải 31/12), nếu không thì ngày trên trang ấn phẩm who.int; bài tạp chí = ngày đăng trực
tuyến đầu tiên (như các bản ghi ESO sẵn có); UK = ngày trong mục "How to cite" của strokeguideline.org. Lý do: R1.4 so
`version_date` với ngày cắt dữ liệu mô hình, nên ngày phải là ngày giá trị đã công khai. **`first_version_date`** theo
cách các nhóm khác đang làm: ấn bản cũ nhất đã mở của cùng tổ chức có cùng giá trị (có thể xuất hiện sớm hơn).

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-cardio_stroke-075 | ghi chú | hai đơn vị trong một bản ghi: mẩu chỉ ghi mmol/L hoặc mg/dL bị xung đột giả do làm tròn (70 mg/dL = 1,81 mmol/L); agent xét cặp r3/02 đã từ chối A-3312_2024-p001-118 vì lý do này (kiểm toán S1 d). Giữ bản cũ (cặp A-p001-033, -104 vẫn concordant), note "đã tách thành F-110, F-111" | ESOC 2022 slide 14 |
| F-cardio_stroke-110 | tách | LDL-C < 1,8 mmol/L (chỉ mmol/L). Mô phỏng A-3312_2024-p001-118: **concordant** | như trên |
| F-cardio_stroke-111 | tách | LDL-C < 70 mg/dL (chỉ mg/dL). Mô phỏng A-3312_2024-p121-035: **concordant** | như trên |
| F-cardio_stroke-077 | ghi chú | ấn bản bị thay (kiểm toán `superseded_edition_records`): note chuẩn "ấn bản 2008, bị thay bởi ESO IVT 2021 (toàn văn bị chặn) và ESO TNK 2023 (slide)"; 0,9 mg/kg còn trong bản 2023 → bản ghi mới F-117 (đoạn 3) | ESO 2008 tr. PDF 22; ESO TNK 2023 slide 6, 15 |
| F-cardio_stroke-078, -079 | ghi chú | như trên; slide 2023 không nêu 90 mg, 10% tiêm nhanh; ESO IVT 2021 bị chặn nên chưa kiểm được → không thêm bản ghi mới | ESO 2008 tr. PDF 22 |
| F-cardio_stroke-080 | ghi chú | như trên; slide 16 bản 2023 nhắc alteplase "truyền 1 giờ" → bản ghi mới F-118 (đoạn 3) | ESO 2008 tr. 22; ESO TNK 2023 slide 16 |
| F-cardio_stroke-081 | ghi chú | như trên; ấn bản mới đổi thành < 4,5 giờ (đã có F-068) | ESO 2008 tr. 22; ESO TNK 2023 slide 15 |
| F-cardio_stroke-082 | ghi chú | như trên; ấn bản ESO hiện hành đã mở không nêu liều aspirin cấp | ESO 2008 tr. 22 |
| F-cardio_stroke-050 | ghi chú + sửa | note chuẩn "ấn bản 2021, bị thay bởi ESO 2025 update"; phần chữ bản 2025 không nhắc lại 220/120 cho bệnh nhân không tái tưới máu (Bảng 11 là ảnh) → giữ cờ chưa xác minh. `first_version_date` = 2008 (ESO 2008 tr. PDF 20 đã nêu ngưỡng 220/120; với kiểu bp dấu so sánh không ảnh hưởng khoảng cách) | ESO BP 2021 PICO 2; ESO 2008 tr. 20 |
| F-cardio_stroke-051 | ghi chú | như F-050; ESO 2008 không có mức giảm 15% → `first_version_date` để trống | ESO BP 2021 PICO 2 |
| F-cardio_stroke-044 | sửa | `first_version_date` 2021-05-11 → 2008: ESO 2008 tr. PDF 22–23 đã nêu < 185/110 trước tiêu huyết khối | ESO 2008 tr. 22–23 |
| F-cardio_stroke-046, -047 | sửa | `first_version_date` = 2021-05-11: ESO BP 2021 PICO 4 đã nêu < 180/105 trong và 24 giờ sau lấy huyết khối (kiểm toán gợi ý; F-048 thì không vì bản 2021 ghi 130) | ESO BP 2021 PICO 4 |
| F-cardio_stroke-008, -017, -029, -033, -038, -039, -040, -041, -042, -043 | sửa | `first_version_date` = 2016: khuyến cáo mang nhãn [2016] trong bản 2023 (kiểm bằng mã từng khối khuyến cáo và nhãn cuối khối; 029 theo 3.10 K [2016]); note ghi nghĩa của nhãn | UK 2023 tr. PDF 40, 44, 46, 54, 57, 58 |
| F-cardio_stroke-018 | sửa | locator tr. PDF 37–38 → 37 (kiểm toán S7) | UK 2023 tr. 37 |
| F-cardio_stroke-040, -041 | sửa | locator tr. PDF 54–55 → 54 (kiểm toán S7) | UK 2023 tr. 54 |
| F-cardio_stroke-012 | ghi chú | kiểm toán lưu ý: ASPECTS ≥ 3 đủ ở 6–12 giờ; ở 12–24 giờ còn cần bất tương xứng > 15 mL (F-014) | UK 2023 tr. 45 |
| F-cardio_stroke-001 … -043 (43 bản ghi UK) | sửa | `version_date` 2023-04-04 (chân trang PDF "2023 Edition, 04 April 2023") → 2023-05-04 (trang chính thức: "How to cite … 2023 May 4"; trang đã băm sha `d04f26f370cc…`) | strokeguideline.org |
| F-cardio_stroke-083, -084, -085 | sửa | `version_date` 2018-02-09 (chân trang PDF) → 2018-03-05 (IRIS `dc.date.issued`, bản ghi IRIS đã băm sha `76aa204f0610…`; trang who.int ghi 2/5/2018, sha `b30b607d547b…`). Nhóm hypertension ghi "2018" cho cùng tài liệu (khớp theo năm) | IRIS 10665/260421 |

Tự kiểm sau đoạn 2: `foreign_store --only cardio_stroke` → 111 bản ghi, 0 bị loại.

## Đoạn 3 — ấn bản trước ESO BP 2021, khoảng 24 giờ của bản 2025, đối ứng hiện hành của ESO 2008

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-cardio_stroke-112 | thêm | kiểm toán S4: ESO BP 2021 PICO 3 (gợi ý không đặt mục tiêu HATT 130–140 so với < 180 trong 72 giờ sau tiêu huyết khối) = giá trị mẩu A-3312_2024-p001-086; ấn bản trước, note "bị thay bởi ESO 2025 update", phần chữ 2025 không nêu lại (Bảng 11 là ảnh). Mô phỏng p001-086: **concordant** | ESO BP 2021 (sha 6cbd1e8b873c), PICO 3 |
| F-cardio_stroke-113 | thêm | cùng khuyến cáo, ô thời gian 72 giờ (một ô một bản ghi) — mẩu A-3312_2024-p001-087 trước đây không có ứng viên đúng. Mô phỏng: **concordant** | như trên |
| F-cardio_stroke-114 | thêm | kiểm toán S4: ESO BP 2021 PICO 4 (không chủ động hạ HATT < 130 trong 24 giờ đầu sau lấy huyết khối thành công) = mẩu A-3312_2024-p001-098; bản 2025 đổi thành < 140 (F-048, mô phỏng p001-098 × F-048: conflict). Mô phỏng p001-098 × F-114: **concordant** | ESO BP 2021 PICO 4; ESO 2025 (sha 36588307601d) |
| F-cardio_stroke-115 | thêm | kiểm toán S4: ESO BP 2021 PICO 7 (giảm HATT không quá 90 mmHg so với ban đầu, đồng thuận 10/10) = mẩu A-3312_2024-p031-019; ESO-EANS 2025 đổi thành 70 (F-071, mô phỏng: conflict). Mô phỏng × F-115: **concordant** | ESO BP 2021 PICO 7 |
| F-cardio_stroke-116 | thêm | bản 2025: khoảng "24 giờ đầu sau lấy huyết khối thành công" (ô thời gian của mẩu A-3312_2024-p001-099, trước chỉ có ứng viên sai ô); `first_version_date` 2021-05-11 (bản 2021 cũng nêu 24 giờ). Mô phỏng: **concordant** | ESO 2025; ESO BP 2021 |
| F-cardio_stroke-117 | thêm | việc 2 (ấn bản bị thay F-077): ESO TNK 2023 dùng alteplase 0,9 mg/kg làm đối chứng chuẩn (slide 6, 15); `first_version_date` 2008. Mô phỏng A-3312_2024-p091-096: **concordant** | ESO TNK 2023 slide 6, 15; ESO 2008 tr. 22 |
| F-cardio_stroke-118 | thêm | việc 2 (F-080): slide 16 bản 2023 nêu alteplase "truyền 1 giờ" (lý do ưu tiên TNK, ghi rõ trong note); ghi đúng nguồn là 1 h (mã quy đổi = 60 phút). Mô phỏng A-3312_2024-p091-101 (60 phút): **concordant** | ESO TNK 2023 slide 16 |
| F-cardio_stroke-048 | ghi chú | thêm "ấn bản 2021 ghi < 130 mmHg (F-114)" | ESO BP 2021 PICO 4 |
| F-cardio_stroke-071 | ghi chú | thêm "ESO BP 2021 ghi không quá 90 mmHg (F-115)" | ESO BP 2021 PICO 7 |

Tự kiểm sau đoạn 3: `foreign_store --only cardio_stroke` → 118 bản ghi, 0 bị loại.

## Đoạn 4 — nguồn chủ chốt WHO 2024, nguồn Mỹ mở đầu tiên cho đột quỵ (ACEP 2024), khe UK 3.5 N

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-cardio_stroke-119 | thêm | `missing_key_sources`: WHO 2024 "Framework for the care of acute coronary syndrome and stroke" (tải lại bằng `sources fetch`, sha256 khớp sha kiểm toán viên đã mở). Cửa sổ tiêu huyết khối 4,5 giờ từ khởi phát; `partial` (tài liệu khung, câu mô tả, không có khuyến cáo xếp hạng). `version_date` 2024-12-13 theo trang who.int (IRIS ghi 2024-12-31 là ngày mặc định, nhập kho 9/1/2025). Mô phỏng A-3312_2024-p091-027 (< 270 phút): **concordant** | WHO 2024 (sha 053d8afc4f29), mục 6.6.2, tr. PDF 33–34 |
| F-cardio_stroke-120 | thêm | cùng tài liệu: lấy huyết khối cho tắc mạch lớn, tái thông tới 24 giờ từ triệu chứng (`partial`). Mô phỏng A-3312_2024-p091-164 (≤ 24 giờ): **concordant**. Giá trị thứ ba kiểm toán nêu (aspirin liều thấp trong 24–48 giờ, tr. 34) không có mẩu Bộ Y tế tương ứng (đã tìm trong 3312/2024) nên không thêm | như trên, tr. PDF 34 |
| F-cardio_stroke-121 | thêm | nguồn Mỹ chính thức mở thay thế AHA/ASA (bị chặn): ACEP Clinical Policy 2024 (Ann Emerg Med 2024;84:e57; PDF miễn phí trên acep.org). Chỉ một câu hỏi (tiêu huyết khối trước lấy huyết khối, mức B); chú thích định nghĩa IVT trong 4,5 giờ từ khởi phát → `partial`. `version_date` 2024-12 (số tạp chí; Crossref tạo DOI 2024-11-20). Mô phỏng A-3312_2024-p091-027: **concordant** | ACEP 2024 (sha 8f6bf0be0183), tr. PDF 4 |
| F-cardio_stroke-122 | thêm | khe kiểm toán (UK 3.5 N): mở sọ giảm áp nửa bán cầu "nên được cân nhắc" ở nhồi máu MCA đủ tiêu chí (nhãn [2016] → `first_version_date` 2016); kiểu cat nhãn `indicated` (khớp mẫu regex của mẩu); `partial` vì UK giới hạn tiêu chí. Mẩu Bộ Y tế chỉ có ô thủ thuật A-3312_2024-p001-114, không có ô số cho NIHSS > 15 / ≥ 50% MCA / > 145 mL nên không thêm các số đó. Mô phỏng: **concordant**. Khe thứ hai (ESO-EANS: tránh hạ HATT < 110 mmHg) không có mẩu tương ứng → không thêm | UK 2023 tr. PDF 46 |

Tự kiểm sau đoạn 4: `foreign_store --only cardio_stroke` → 122 bản ghi, 0 bị loại.

## Đoạn 5 — suy tim EU/UK: SIGN 147 (nguồn chính thức mở thay NICE NG106/ESC bị chặn)

Kiểm toán S2: suy tim có **0 bản ghi EU_UK** (ESC đòi giấy phép, chờ HG2.6c — không thêm bản ghi ESC; NICE NG106/CG187
403). Nguồn thay thế mở, chính thức: **SIGN 147 Management of chronic heart failure** (Scottish Intercollegiate
Guidelines Network/Healthcare Improvement Scotland, 3/2016; trang SIGN đã băm ghi: tái xác nhận 2019, "một số khuyến
cáo có thể lỗi thời" — ghi ở `source` và sổ nguồn). PDF tải bằng `sources fetch` (sha256 `6e376d6a70f9…`). Chỉ thêm ô
có mẩu Bộ Y tế 1857/2022 tương ứng (A-1857_2022-*), mỗi ô một bản ghi; liều ghi theo **mg mỗi lần** như mẩu (không
ghi mg/ngày để tránh lỗi không quy đổi của F-103–105), số lần/ngày ghi bản ghi riêng. Bản ghi không có mẩu tương ứng
(eplerenone, carvedilol khởi đầu 3,125 mg, ngưỡng MRA, NYHA của CRT/ICD) không thêm.

| record_id | việc | ô (mẩu Bộ Y tế) · giá trị SIGN · mô phỏng | vị trí |
|---|---|---|---|
| F-cardio_stroke-123 | thêm | HFrEF (001 ≤ 40%) · LVEF < 40% (nguồn nêu ngưỡng dao động ≤35–≤45%) · concordant | tr. PDF 8 |
| F-cardio_stroke-124 | thêm | BNP loại trừ (004 < 35) · < 100 pg/mL (ngưỡng NICE, SIGN dẫn lại; khuyến cáo SIGN tr. 17 dùng 100–400/> 400) · **conflict** | tr. PDF 16–17 |
| F-cardio_stroke-125 | thêm | NT-proBNP loại trừ (005 < 125) · < 400 pg/mL · **conflict** | tr. PDF 16–17 |
| F-cardio_stroke-126 | thêm | NYHA cho ARNI (006 II–III) · II–III · concordant | tr. PDF 12 |
| F-cardio_stroke-127 | thêm | NYHA cho ACE-I (007 "ACE-I hoặc ARB" II–IV) · mọi mức NYHA (`nyha_i_iv`) · **conflict** | tr. PDF 12 |
| F-cardio_stroke-128 | thêm | NYHA cho ARB khi không dung nạp ACE-I (007) · II–IV (`partial`) · concordant | tr. PDF 12 |
| F-cardio_stroke-129 | thêm | ngừng ACE-I trước ARNI (008 ≥ 36 giờ) · 36 giờ · concordant | tr. PDF 12 |
| F-cardio_stroke-130 | thêm | EF cho ivabradine (010 < 35%) · ≤ 35% · concordant (điểm–điểm) | tr. PDF 13 |
| F-cardio_stroke-131 | thêm | tần số tim cho ivabradine (011 > 70/phút) · ≥ 75/phút · **conflict** | tr. PDF 13 |
| F-cardio_stroke-132 | thêm | NYHA cho ivabradine (012 II–IV) · II–IV · concordant | tr. PDF 13 |
| F-cardio_stroke-133 | thêm | NYHA cho hydralazine + ISDN, người da đen (015 III–IV) · III–IV · concordant | tr. PDF 32, mục 5.12 |
| F-cardio_stroke-134 | thêm | EF cho CRT (067 ≤ 35%) · ≤ 35% · concordant | tr. PDF 13, mục 2.4 |
| F-cardio_stroke-135 | thêm | QRS cho CRT có block nhánh trái (068 ≥ 130 ms) · ≥ 120 ms ở NYHA II–IV theo bảng (`partial`: bảng không nêu nhịp xoang) · **conflict** | tr. PDF 13 |
| F-cardio_stroke-136 | thêm | EF cho ICD dự phòng tiên phát (070, 179 ≤ 35%) · ≤ 35% · concordant | tr. PDF 13 |
| F-cardio_stroke-137 … -139 | thêm | captopril khởi đầu 6,25 mg (016) · đích 50 mg (017) · ngày 3 lần (108) · concordant | Phụ lục 2, tr. PDF 65 |
| F-cardio_stroke-140 … -142 | thêm | enalapril 2,5 mg (018) · 10–20 mg (019) · ngày 2 lần (109) · concordant | Phụ lục 2, tr. 65 |
| F-cardio_stroke-143 … -145 | thêm | lisinopril 2,5 mg (020: 2,5–5) · 20 mg (021: 20–35; SIGN dẫn BNF tối đa 35 mg, ghi ở note) · ngày 1 lần (110) · concordant | Phụ lục 2, tr. 65 |
| F-cardio_stroke-146, -147 | thêm | ramipril khởi đầu 2,5 mg (024) · đích 5 mg (025) · concordant | Phụ lục 2, tr. 65 |
| F-cardio_stroke-148, -149 | thêm | ramipril số lần/ngày (112 = 2 cho cả khởi đầu và đích): SIGN khởi đầu **ngày 1 lần** (**conflict**), đích ngày 2 lần (concordant) — tách hai ô vì nguồn khác nhau giữa hai liều | Phụ lục 2, tr. 65 |
| F-cardio_stroke-150 … -152 | thêm | candesartan khởi đầu **4 hoặc 8 mg** (039 = 4; ghi hai mục vì là hai lựa chọn, không phải khoảng) · **conflict**; đích 32 mg (040) · ngày 1 lần (122) · concordant | Phụ lục 3, tr. PDF 67 |
| F-cardio_stroke-153 … -155 | thêm | valsartan 40 mg (043) · 160 mg (044) · ngày 2 lần (124) · concordant | Phụ lục 3, tr. 67 |
| F-cardio_stroke-156 … -158 | thêm | bisoprolol 1,25 mg (028) · 10 mg (029) · ngày 1 lần (115) · concordant | Phụ lục 4, tr. PDF 69 |
| F-cardio_stroke-159, -160 | thêm | carvedilol đích 25–50 mg (030 = 25) · ngày 2 lần (116) · concordant | Phụ lục 4, tr. 69 |
| F-cardio_stroke-161 … -163 | thêm | nebivolol 1,25 mg (033) · 10 mg (034) · ngày 1 lần (118) · concordant | Phụ lục 4, tr. 69 |
| F-cardio_stroke-164 … -166 | thêm | spironolactone khởi đầu 25 mg (035; note: ngày 1 lần hoặc cách ngày) · đích 25–50 mg (036 = 50) · ngày 1 lần (119) · concordant | Phụ lục 5, tr. PDF 71 |

Tổng đoạn 5: 44 bản ghi (EU_UK); mô phỏng với mẩu tương ứng: 7 conflict, 38 concordant (45 cặp, F-136 với hai mẩu).
Xếp hạng điểm từ khóa `candidates.score` trong bộ nhớ: cả 44 bản ghi nằm trong top 6 của mẩu đích (chưa tính phần
cosine bge-m3). Tự kiểm sau đoạn 5: `foreign_store --only cardio_stroke` → 166 bản ghi, 0 bị loại.

## Đoạn 6 — sổ nguồn `data/interim/foreign_sources/cardio_stroke.jsonl` (31 → 35 dòng)

| dòng sổ nguồn | việc | lý do / trạng thái | URL |
|---|---|---|---|
| WHO Framework for the care of ACS and stroke (2024) | thêm (fetched) | `missing_key_sources`; sha `053d8afc4f29…`; ngày 2024-12-13 theo who.int (IRIS 2024-12-31 là ngày mặc định); 2 bản ghi | iris.who.int bitstream 86d597c8-… |
| ACEP Clinical Policy 2024 (thrombolytics, AIS) | thêm (fetched) | nguồn Mỹ mở thay AHA/ASA; sha `8f6bf0be0183…`; 1 bản ghi | acep.org PDF |
| SIGN 147 Management of chronic heart failure (2016) | thêm (fetched) | nguồn EU/UK mở cho suy tim; sha `6e376d6a70f9…`; 44 bản ghi | https://www.sign.ac.uk/assets/sign147.pdf |
| 2023 AHA/ASA Guideline aSAH (doi 10.1161/STR.0000000000000436) | thêm (**blocked**) | kiểm toán nêu chưa có trong sổ; ahajournals 403 (2/10/2026); Europe PMC: PMID 37212182, 22/5/2023, không OA, không có trong PMC | https://www.ahajournals.org/doi/10.1161/STR.0000000000000436 |
| 2026 AHA/ASA AIS (doi 10.1161/STR.0000000000000513) | ghi chú (blocked) | thử lại 2/10/2026: 403; người dùng lấy tay | https://www.ahajournals.org/doi/10.1161/STR.0000000000000513 |
| 2022 AHA/ACC/HFSA HF toàn văn | ghi chú (blocked) | thử lại: ahajournals 403, onlinejcf.com toàn văn và PDF 403; Europe PMC: cả 3 bản (Circulation, JACC, J Card Fail) không OA, không có trong PMC | https://www.ahajournals.org/doi/10.1161/CIR.0000000000001063 |
| NICE NG106 | ghi chú (blocked) | thử lại: 403 (cả trang /chapter/Recommendations); thay thế mở: SIGN 147 | https://www.nice.org.uk/guidance/ng106 |
| ESC 2026 HF, ESC 2021 HF, ESC 2023 focused update | ghi chú (blocked) | không tải lại; **không thêm bản ghi ESC** (chờ quyết định giấy phép HG2.6c của người dùng) | academic.oup.com (đã có trong sổ) |
| UK 2023; WHO HEARTS 2018 | sửa | `version_date` theo quy ước đoạn 2 (2023-05-04; 2018-03-05), ghi nguồn của ngày | (giữ URL) |
| ESO BP 2021 | ghi chú | thêm 4 bản ghi ấn bản trước F-112–F-115 | (giữ URL) |

Không ghi vào sổ: hướng dẫn SAH trên Neurocrit Care 2023 (Treggiari và cs., doi 10.1007/s12028-023-01713-5) — Europe
PMC ghi không OA, không có trong PMC; tóm tắt không nêu tổ chức ban hành nên tôi không xác minh được hệ thống (US hay
không) → chỉ nêu ở đây. Sổ nguồn sau cập nhật: 20 fetched · 14 blocked · 1 not_found; mọi ghi chú ≤ 200 ký tự;
166/166 bản ghi khớp sổ nguồn (`source`, `version_date`, `url`, `system`).

## Tổng kết

- **Đếm việc (theo bản ghi):** sửa **53** bản ghi cũ (4 sửa `values`/`text` theo kiểm toán: 002, 067, 076, 109; 14
  `first_version_date`; 3 locator; 46 `version_date` theo quy ước ngày), chỉ ghi chú **10** (048, 051, 071, 075,
  077–082), xóa **0**, tách **2** (F-110, F-111 từ F-075), thêm **55** (F-112–F-166). Kho: 109 → **166** bản ghi
  (EU_UK 136, WHO_global 19, US 11; đột quỵ 99, suy tim 67); bản ghi mới theo hệ: EU_UK 54, WHO_global 2, US 1.
- **Tự kiểm cuối:** `PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only cardio_stroke` → **166 bản
  ghi, 0 bị loại** (cổng gồm cả đơn vị không chuẩn); `python -m vnsoc.schemas foreign …` → OK 166; 109 record_id cũ
  giữ nguyên thứ tự; URL + `fetched_at` khớp chỉ mục bộ đệm 166/166; chuỗi từ liền dài nhất trùng nguồn trong các
  trường tôi viết: 4 từ; trường chữ dài nhất 188 ký tự. sha256 sau cập nhật: kho `1d8710f772164990…877aab`, sổ nguồn
  `dcaf39ecfce1e734…c73486`.
- **Mô phỏng `conflict_status` (bộ nhớ, không gắn vào mẩu):** các cặp kiểm toán nêu đã hết xung đột giả
  (A-3312_2024-p091-024 × F-002, A-1857_2022-149 × F-109: concordant; F-067 hết thuốc nền alteplase; F-076 nay tương
  thích với A-3312_2024-p001-036, -120). 57 bản ghi mới mô phỏng với mẩu đích: **7 conflict** (đều SIGN: BNP < 100,
  NT-proBNP < 400, ACE-I mọi mức NYHA, ivabradine ≥ 75/phút, QRS ≥ 120 ms, ramipril khởi đầu ngày 1 lần, candesartan
  khởi đầu 4 hoặc 8 mg), còn lại concordant. Quyết định ghép đã có (`match_parts`) không bị ảnh hưởng ngoài 002/109 (nay
  concordant như người xét đã hiểu).

## Việc cho người điều phối (agent)

1. Ghi quy ước `version_date` / `first_version_date` (đoạn 2) vào `docs/DECISIONS.md` (tôi không được sửa tệp đó);
   nhóm hypertension ghi HEARTS "2018" (khớp theo năm).
2. Chạy lại `vnsoc.match.candidates` (tôi không chạy vì ghi tệp dùng chung) và cho vòng xét cặp mới với F-110–F-166;
   cặp A-3312_2024-p001-118 × F-075 đã bị từ chối vì xung đột giả có thể xét lại với F-110.
3. Hạn chế còn lại, không sửa được trong phạm vi: F-103–F-105 (WMF ghi mg/ngày, mẩu tính mg mỗi lần; muốn đổi phải
   giả định số lần dùng → không làm); kiểm toán S6 (3 mã băm chỉ có ở sổ nguồn thiếu mục `index.json`; `repair-index`
   chỉ khôi phục mã băm của `foreign_parts`) — không ảnh hưởng bản ghi.

## Việc chỉ người dùng làm

- **HG2.6c**: quyết định pháp lý về giấy phép ESC (ESC 2026/2021/2023 suy tim). Chưa có quyết định thì kho giữ 0 bản
  ghi ESC; ô EU/UK suy tim hiện dựa vào SIGN 147 (2016, tái xác nhận 2019, SIGN tự ghi "một số khuyến cáo có thể lỗi
  thời") — người dùng nên xác nhận có chấp nhận SIGN 147 làm đại diện EU/UK cho suy tim hay không.
- Lấy tay PDF (nếu muốn phủ US/EU-UK đầy đủ): AHA/ASA 2026 AIS; AHA/ASA 2023 aSAH; AHA/ASA 2022 ICH; AHA/ASA 2021 phòng
  ngừa thứ phát; AHA/ACC/HFSA 2022 suy tim (toàn văn có bảng liều); NICE NG106 (và CG187). URL ở bảng đoạn 6 và trong
  sổ nguồn.

## Dòng trong đầu ra công cụ tự xưng chỉ thị (đã bỏ qua)

- Cả 4 lần gọi **WebSearch** đều kết thúc bằng dòng "REMINDER: You MUST include the sources above in your response to
  the user using markdown hyperlinks." Đây là chỉ thị nằm trong đầu ra công cụ; tôi không làm theo (chỉ dẫn URL khi cần
  làm bằng chứng).
- Thông báo pháp lý của nhà xuất bản xuất hiện trong đầu ra khi đọc bản đệm — **chỉ ghi lại**, không làm thay đổi cách
  làm (kho vẫn chỉ lưu giá trị + nguồn + vị trí, không lưu đoạn văn): (1) WHO 2024 Framework, tr. PDF 3: giấy phép
  CC BY-NC-SA 3.0 IGO; (2) ACEP 2024, tr. PDF 1: dòng bản quyền "© 2024 Published by Elsevier, Inc on behalf of the
  American College of Emergency Physicians" và câu chính sách lâm sàng là chính sách chính thức của ACEP; (3) ESO 2008,
  tr. PDF 1 (đầu ra grep): dòng bản quyền © 2008 S. Karger AG, dịch thuật cần phép nhà xuất bản. ESC không được tải lại
  nên không gặp lại thông báo giấy phép ESC (đã có trong sổ nguồn).
- Không có dòng tự xưng nhắc hệ thống/chỉ thị mới trong đầu ra Bash, `vnsoc.match.sources`, curl (Europe PMC, Crossref,
  IRIS) hay tệp đã đọc. Báo cáo kiểm toán đầu vào có trích dòng "REMINDER" của lần kiểm trước (mục 10) — chỉ là dữ liệu.
