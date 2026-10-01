# Phản hồi kiểm toán trích mẩu — QĐ 292/QĐ-BYT (2024), Tay chân miệng (bản quét OCR)

- **Người sửa: AI (atom-extractor, Claude Opus 5.5). Không phải người, không phải bác sĩ.** Ngày 2/10/2026.
- Căn cứ: `review/extraction_audit/292_2024.md` và `.json` (kiểm toán AI, Sonnet 5); nhiệm vụ
  `logs/wf/prompts/repair__292_2024.md` cùng phần bổ sung của người điều phối (giữ atom_id; `restates` theo D38; đơn vị
  'times' chỉ cho số lần sự kiện; không thêm mục biên giới không giá trị); `configs/extraction_protocol.md` 1.1
  (sha256 8b2041f5…89c1, không đổi); `docs/DECISIONS.md` 2026-10-02T01:27 và D38.
- Sao lưu trước khi sửa (giống hệt HEAD f489c1b):
  `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/extract/pre_repair_292_2024.jsonl` (sha256 4380860b…a081f),
  `pre_repair_292_2024_skipped.jsonl` (3c5f5c85…61b2), `pre_repair_292_2024_coverage.md` (47855075…7d28).
- Mã sửa, tái chạy được từ bản sao lưu (ngoài repo): `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/repair__292_2024/`
  (`spec_mods.py`, `spec_remove.py`, `new_atoms.py`, `spec_skipped.py`, `run_repair.py`; kiểm: `check_new.py`,
  `check_all.py`; nhật ký `changes.jsonl`; ảnh trang tự dựng bằng PyMuPDF ở `img/`, không ghi vào `data/cache/`).
- Không sửa `src/`, `configs/`, `data/raw`, manifest; không đọc `data/runs/`; không truy cập trang luật tư nhân; không
  commit. Không sửa `data/interim/extraction_rejects.jsonl` (tệp dùng chung, xem mục 6).
- Mọi chữ số, đơn vị, dấu so sánh của mẩu sửa hoặc thêm được so với ảnh trang (tr.10–15, 17, 20, 22, 24; toàn trang 110
  dpi, vùng có số 260–300 dpi). `ocr_checked = true` của hai mẩu mới là do agent AI; **cần người so lại**
  (DECISIONS 2026-09-26T14:30).
- Trong đầu ra công cụ (lớp OCR, tệp mẩu, mã nguồn, báo cáo) không gặp dòng nào tự xưng là nhắc hệ thống hay chỉ thị mới.

## 1. Kết quả

| Hạng mục | Số |
|---|---|
| Mẩu sửa | **12**: 037, 038, 039, 074 (gắn `internal_conflict`); 048, 053 (thu hẹp quần thể); 055 (tách khóa `capacity`); 080 (`moh_scope`, `required_terms`); 071, 072, 251, 252 (chỉ thêm ghi chú, xem 3.2). Kiểm bằng mã so với bản sao lưu: `vn`, `span`, `page`, `atom_id`, `section`, `condition`, `intervention`, `unit` không đổi |
| Mẩu thêm | **2**: 276 (Paracetamol uống 10–15 mg/kg/lần, độ 2a nhập viện; bỏ sót p22-m16), 277 (ngưỡng sốt ≥ 39⁰C xếp độ 2a, tr.22; `internal_conflict` [10, 22]) |
| Mẩu gỡ | **4**: 103, 131 (S1); 175, 227 (đơn vị 'times' cho số liều → unit_gap). Bản cũ, lý do, cách khôi phục: `review/extraction_audit/292_2024_removed_atoms.jsonl` |
| `_skipped` | 36 → **46** dòng: tách dòng 34 (Phụ lục 1) thành 6 dòng và dòng 36 (Phụ lục 3) thành 4 dòng theo từng ô; thêm 2 dòng unit_gap (mẩu 175, 227 cũ); thêm ghi chú ở dòng 2, 9; thay `proposed` dòng 29 (bản cũ giữ trong `note`) |
| Tổng mẩu | 275 → **273** |
| Kiểm bằng mã | `atoms_merge --only 292_2024`: giữ 273, **loại 0**; `vnsoc.schemas atom`: OK 273; `verify_span` cả tệp: 0 không đạt; quy tắc 5.5: 0 vi phạm (trước và sau); số mẩu và số dòng bỏ qua của 24 hàng trang trong `_coverage.md` khớp tệp thật |

Mỗi mẩu sửa hoặc thêm có `extraction.repair` = [{date, by, source, note}], như các đợt sửa khác. Atom_id cũ giữ nguyên,
mẩu mới đánh tiếp số (276, 277) trong cùng tệp phần; vì vậy số cuối của atom_id không còn bằng số dòng.

Băm sau sửa: `292_2024.jsonl` 72b4fa3f…67c3; `292_2024_skipped.jsonl` d8b90ecc…37b2; `292_2024_coverage.md`
82a7b0b5…7685; `292_2024_removed_atoms.jsonl` 03d903f8…c3c.

## 2. Xử lý từng điểm của kiểm toán

| Điểm | Xử lý |
|---|---|
| FIX A-037 (mục 2.1) | Mở lại ảnh tr.11 (110 dpi) và ô tiêu chí độ 3 của tr.22 (300 dpi): phần chữ in '≥ 100/110/115 mmHg', Phụ lục 1 in '> 100 mmHg (trẻ < 12 tháng), > 110 mmHg (trẻ 12-23 tháng), > 115 mmHg (trẻ ≥ 24 tháng)'. Trong cùng ô, chữ 'trẻ ≥ 24 tháng' in đúng '≥', nên dấu '>' của ba ngưỡng là chữ in thật, không phải lỗi quét. Gắn `internal_conflict` {pages [11, 22]} cho 037, 038, 039; `vn` giữ theo phần chữ |
| S2 (037, 038, 039, 074) | 037–039 như trên. 074: ảnh tr.13 'Sốt trên 39⁰C hoặc kéo dài trên 48 giờ'; ảnh tr.24 (ô độ 1, phóng 260 dpi) '(1)Sốt ≥ 39°C hoặc kéo dài ≥ 48 giờ' → `internal_conflict` {pages [13, 24]}. Rà toàn văn bản: mục 3.2 |
| FIX A-053 (mục 2.2) | Thêm `comorbidity` = 'không có bệnh phối hợp' vào `population` và `required_terms`, khai `population_inferred` ['comorbidity'] (như 052). Bộ đọc vẫn đọc chính câu nguồn thành {do_2a}, {do_2b} vì câu có hai vế; với quần thể đã thu hẹp, câu hỏi chỉ hỏi vế 'không bệnh phối hợp' nên đáp án đúng là một giá trị |
| A-048 (cùng kiểu) | Thêm `age` = 'từ 12 tháng trở lên' và `comorbidity` = 'không có bệnh phối hợp' (population + required_terms, như 047), khai `population_inferred` ['age', 'comorbidity']. Hai vế còn lại đã có mẩu riêng (049: dưới 12 tháng; 050: có bệnh phối hợp) |
| FIX A-131 + S1 | **Gỡ 103 và 131** theo đề xuất chính của kiểm toán. Ảnh tr.14 và tr.15: văn bản chỉ liệt kê 'Phenobarbital 10 - 20 mg/kg truyền tĩnh mạch...' trong các biện pháp của độ 2b và ở mục 3.3.3 của độ 3, không nêu chỉ định riêng, nên không có thuộc tính lâm sàng để viết lại câu hỏi. Liều, thời gian truyền, khoảng lặp lại, tổng liều đã có ở 104–107 và 132–135. **080 giữ**, `moh_scope` exhaustive → acceptable, thêm `required_terms.addition` ('dùng thêm', 'ngoài điều trị như độ 1') |
| MISS p22-m16 (mục 3.3) | Thêm **276**: dose/num mg/kg 10–15, `population` {độ 2a (nhập viện), Paracetamol, uống}, `required_terms` grade + route; span cắt từ lớp OCR tr.22 từ tên ô 'Nhập viện' (tên riêng của ô xử trí độ 2a trên trang này) đến '(uống)'. Không gắn `restates`: quần thể khác 061 (độ 1 ngoại trú); ghi `same_value_locations` |
| Lưu ý A-055 | Tách phần suy ra khỏi `population.grade`: grade = 'tất cả các độ', thêm khóa `capacity` = 'có đủ điều kiện hồi sức tích cực Nhi' (population + required_terms), khai `population_inferred` ['capacity'], như 056/057 |
| Lưu ý ngưỡng sốt độ 2a (mục 4.3 điểm 2) | Thêm **277** từ ô tiêu chí độ 2a của tr.22 (lớp OCR 'sốt > 39°C', ảnh 260 dpi '≥ 39⁰C', `vn` ≥ 39 °C). Phần chữ tr.10 in 'Sốt trên 39⁰C' (ảnh 110 dpi), tức cùng lỗi S2 → `internal_conflict` {pages [10, 22]}; `ambiguity` về phạm vi của 'kèm ...' như 023. Dòng `_skipped` 2 (tr.10) giữ, thêm ghi chú |
| Lưu ý dòng `_skipped` gộp (mục 4.3 điểm 1) | Tách dòng 34 thành 6 dòng (HA độ 3 '> 100/110/115'; nơi nằm độ 3 'phòng cấp cứu'; Dobutamin độ 3; Dobutamin độ 4; theo dõi độ 4 'trong 2 giờ đầu'; Paracetamol độ 1 không ghi đường dùng) và dòng 36 thành 4 dòng ('Tái khám mỗi ngày đến N8'; 'Sốt ≥ 39°C hoặc kéo dài ≥ 48 giờ'; dấu hiệu (6)–(9); 'Cấp Cứu - Hồi Sức'), mỗi ô một dòng như 1019/2025. Ô nhắc lại đúng giá trị phần chữ cho cùng quần thể không ghi dòng bỏ qua (không phải khuyến cáo bị mất); ánh xạ từng ô nằm ở mục 3.5 của kiểm toán và hàng tr.22, tr.24 của `_coverage.md` |
| Lưu ý bảng tr.23 | Không làm (mục 4, điểm 5) |
| Lưu ý span qua trang | Giữ nguyên cả hai phía (mục 4, điểm 4) |
| Lưu ý việc của người | Không đổi. Danh sách `reader_unit_assumed` còn 24 mẩu (175 đã gỡ); nên thêm 276, 277 vào lượt người so ảnh |

## 3. Rà toàn văn bản theo từng lỗi hệ thống và quy tắc bổ sung

### 3.1 S1 — first_line định danh theo cấu trúc văn bản

Đọc `intervention`, `moh_scope` và câu nguồn của cả 14 mẩu first_line (046, 060, 080, 082, 102, 103, 124, 131, 146, 164,
171, 193, 211, 233). Chỉ 080, 103, 131 dùng thứ tự trình bày hoặc số mục. 11 mẩu còn lại có thuộc tính lâm sàng rõ, ví
dụ hạ sốt độ 1, sốt cao không đáp ứng Paracetamol, tăng huyết áp, co giật, an thần khi đặt nội khí quản. 211 ('thuốc
vận mạch/tăng co bóp dùng đầu tiên trong chống sốc') là thứ tự điều trị lâm sàng, không phải thứ tự trình bày.

### 3.2 S2 — chênh lệch giữa phần chữ và phụ lục chưa gắn cờ

Đối chiếu từng ô của Phụ lục 1 (tr.22) với phần chữ, mỗi ô phóng 260–300 dpi. Đối chiếu tương tự các ô của Phụ lục 3
(tr.24): ô độ 1 phóng 260 dpi; ô độ 2 và ô độ 3–4 đọc trên ảnh 110 dpi, chữ rõ. Kết quả:

- **Chênh dấu so sánh ở cùng một ngưỡng điểm, cùng quần thể (gắn `internal_conflict`)**: 037, 038, 039 [11, 22]; 074
  [13, 24]; thêm một trường hợp kiểm toán chưa nêu, tiêu chuẩn sốt độ 2a ('trên 39⁰C' ở tr.10, '≥ 39⁰C' ở tr.22). Phía
  tr.10 không có mẩu (OCR '390C'), nên cờ đặt ở mẩu mới 277. Ngưỡng 39 °C của dấu hiệu tái khám ngay ở độ 1 cũng chênh
  dấu (tr.13 'trên 39⁰C', Phụ lục 3 tr.24 '≥ 39°C') nhưng không có mẩu ở cả hai nơi (tr.13: OCR '390C'; tr.24: chỉ có
  trên ảnh); đã ghi chú vào dòng `_skipped` 9.
- **Khớp phần chữ, không cần cờ**:
  - tiêu chí độ 4: SpO2 < 92%, HA tâm thu < 70 / < 80 mmHg, hiệu áp ≤ 25 mmHg;
  - độ 3: mạch > 170, SpO2 < 94%;
  - độ 2b nhóm 2: sốt ≥ 39⁰C, mạch > 150, Glasgow < 10;
  - độ 2b nhóm 1: ≥ 2 lần/30 phút, mạch > 130;
  - độ 2a: < 2 lần/30 phút, sốt trên 2 ngày;
  - liều và theo dõi ở các ô xử trí: phenobarbital, IVIG, milrinone, LR 5 ml/kg/15 phút, mỗi 30–60 phút rồi 1–2 giờ,
    mỗi 1–3 giờ trong 6 giờ đầu, mỗi 6–12 giờ;
  - chú thích hiệu chỉnh mạch theo nhiệt độ.
- **Các cặp kiểm toán đề nghị 'cân nhắc'**:
  - **071/072 không gắn cờ.** 'Mỗi ngày đến N8' (Phụ lục 3) nằm trong tập vn 'mỗi 1–2 ngày trong 7–10 ngày đầu' (phần
    chữ và Phụ lục 1).
  - **251 không gắn cờ.** Khoảng cách 15–30 phút giống nhau ở cả ba nơi; chỉ độ dài pha khác ('trong 2 giờ đầu' ở Phụ
    lục 1, 'đến khi ổn định' ở phần chữ và Phụ lục 3), mà độ dài pha không phải giá trị của mẩu nào.
  - **252 không gắn cờ.** Hai phụ lục không nêu pha này.
  - Lý do ở mục 4, điểm 1. Bốn mẩu được ghi chú và có `extraction.repair`.
- 6 cờ có từ trước (093, 096, 118, 123, 261, 266) đọc lại: còn đúng. 192 (độ 4 'đơn vị hồi sức tích cực' so với 'Nằm
  khoa cấp cứu - hồi sức' / 'Cấp Cứu - Hồi Sức'): giữ không cờ, theo kiểm toán (bảng 3.5 xếp p22-p01 là bản lặp của 192).

### 3.3 Quy tắc bổ sung: đơn vị 'times'

Trong 275 mẩu có 2 mẩu dùng unit 'times', đều là số liều:

- **175**: tr.17, 'lặp lại sau 10 phút nếu còn co giật (tối đa 3 lần)', tức số lần dùng Midazolam/Diazepam;
- **227**: tr.19, 'LR/NS 5 ml/kg/15 phút tối đa 3 lần (trong giờ đầu)', tức số lần bù dịch.

Đã thử bộ đọc 1.3.2: `parse_nums('1 liều duy nhất')` → unit None; 'tối đa 3 lần' → 3 times. Vậy chưa có đơn vị đếm
liều. Gỡ cả hai mẩu và ghi 2 dòng `_skipped` unit_gap (đề xuất đơn vị 'dose'), như 162/2024 S1. Mẩu 169 ('x 2 lần/ngày',
times/day) là tần suất (§5.3), giữ nguyên.

### 3.4 Quy tắc bổ sung: `restates` (D38)

Nhóm cả 273 mẩu theo (slot, kiểu, tập giá trị) rồi xét từng nhóm có từ hai mẩu. **Không có mẩu nào** nhắc lại đúng giá
trị của mẩu khác cho cùng quần thể và cùng câu hỏi. Các cặp trùng giá trị đều khác quần thể hoặc khác câu hỏi:

- 001–003 (chỉ số liên quan biến chứng) và 097–099 (yếu tố nguy cơ độ 2a);
- 017–019 (biểu hiện biến chứng tim mạch) và 037–039 (tiêu chí độ 3);
- 067 (độ 1, nghỉ học) và 259 (mọi trẻ mắc bệnh, phòng bệnh cộng đồng);
- 101 (độ 2b) và 115 (độ 2b nhóm 2, chống phù não);
- 139, 238 (độ 3, độ 4) và 264 (Phụ lục 2, mọi trẻ thừa cân); 200 và 263;
- 104–106 và 132–134; 110, 137, 236 (độ khác nhau).

Mẩu mới 276 cũng không phải `restates`, vì độ 2a khác 061 (độ 1). Vì vậy không gắn trường này.

### 3.5 Mục biên giới không có giá trị

Không thêm mẩu cho 'phương thức hỗ trợ/thủ tục' không có giá trị (DECISIONS 01:27 mục 3). Ví dụ: 'Cách ly theo nhóm
bệnh' và 'Nhân viên y tế: mang khẩu trang, rửa, sát khuẩn tay' ở tr.21, mà kiểm toán xếp vào độ nhạy (c).

## 4. Điểm bác bỏ hoặc xử lý khác đề xuất

1. **071/072, 251/252: không gắn `internal_conflict`.** Kiểm toán chỉ đề nghị 'cân nhắc'. Tôi phân biệt hai trường hợp:
   - Khác dấu ở cùng một ngưỡng điểm (≥ 100 so với > 100) cho ra hai cách phân loại trái nhau ở đúng giá trị biên. Đây
     là tự mâu thuẫn theo §5.8, nên đã gắn cờ.
   - 'Mỗi ngày' nằm trong 'mỗi 1–2 ngày', và 'đến ngày 8' nằm trong '7–10 ngày đầu'. Gộp các giá trị đúng của cùng quần
     thể (§1.2) vẫn cho đúng tập vn hiện có, nên không có câu trả lời nào bị chấm khác đi.
   - Với 251, giá trị của mẩu giống nhau ở cả ba nơi.
2. **080: không thêm ibuprofen vào `vn`.** Ibuprofen ở độ 2a chỉ dùng khi 'sốt cao không đáp ứng tốt với Paracetamol'.
   Đây là quần thể khác, đã có mẩu 082. Nếu thêm vào tập vn của quần thể 'độ 2a' không điều kiện thì sai quần thể. Tôi
   chọn phương án `moh_scope` acceptable của kiểm toán và thêm `required_terms.addition`.
3. **103/131: chọn 'bỏ', không 'viết lại'.** Văn bản không nêu chỉ định riêng của phenobarbital, nên muốn viết lại
   thì phải tự suy ra chỉ định (cấm ở §3). Phương án đổi thành mẩu procedure 'indicated' trái DECISIONS D38 mục 2
   (không thêm mẩu chỉ định khi đã có mẩu liều).
4. **Span qua trang (ECMO tr.20 so với nhóm Methylprednisolone 166–170): giữ nguyên cả hai.**
   - Hai trường hợp không giống nhau. Span tr.17 của 166–170 tự nêu thuốc, liều và điều kiện thời gian ('sau 4 - 6
     giờ): xem xét Methyl prednisolone 10 mg/kg/lần...'). Dòng tr.20 chỉ có 'nước tiểu < 0,5ml/kg/giờ' và 'Rối loạn
     nhịp...', không nhắc tới ECMO; chữ 'Chỉ định ECMO' ở tr.19.
   - Theo nguyên tắc của DECISIONS D38 mục 3 (span phải kiểm được trên một trang), dòng tr.20 giữ ở `_skipped`.
   - Nhóm 166–170 không bị kiểm toán chỉ là sai, nên theo chỉ thị không gỡ.
   - Nếu người điều phối muốn một quy ước chặt hơn (bỏ cả nhóm Methylprednisolone), cần ghi vào DECISIONS.
5. **Bảng cân nặng hiệu chỉnh tr.23 (30 ô, chỉ có trên ảnh): không làm.** Lý do:
   - Muốn tạo mẩu có span kiểm được thì phải OCR lại vùng bảng và ghi vào lớp OCR dùng chung
     (`data/interim/ocr/292_2024/p023.txt`), làm đổi bằng chứng của các mẩu 262–265.
   - Tr.23 không thuộc 5 trang mẫu.
   - Còn phải quyết định bảng tra cân nặng có phải 'khuyến cáo có giá trị' theo §1 hay không. Tiền lệ 2760/2023 điểm
     10 giữ bảng tương tự.
   - Đề nghị người điều phối quyết định.
6. **Ô phụ lục trùng phần chữ: không tạo mẩu `restates`.** D38 cho phép giữ các mẩu này để truy vết, nhưng loại chúng
   khỏi câu hỏi và mọi phân tích, nên tạo thêm không thay đổi kết quả. Phần lớn các ô này (ô độ 4, ô xử trí độ 3, ô độ 1)
   lại không có lớp chữ. Truy vết đã có ở bảng 3.5 của kiểm toán và ở `_coverage.md`.
7. **Số bỏ sót:** kiểm toán coi p22-m16 là borderline ('như độ 1' có thể coi là bản lặp). Tôi vẫn thêm mẩu 276 vì §5.1
   yêu cầu mỗi quần thể một mẩu, và giá trị cho độ 2a chỉ được ghi tường minh ở ô này.

## 5. Năm ví dụ (sau sửa)

| atom_id | tr. | Thay đổi | Span (lớp OCR, rút gọn) → giá trị theo ảnh | Quần thể |
|---|---|---|---|---|
| A-292_2024-037 | 11 | thêm `internal_conflict` [11, 22] | '+ Trẻ dưới 12 tháng HA > 100mmHg' (OCR '>') → ≥ 100 mmHg | trẻ dưới 12 tháng, tiêu chí độ 3 |
| A-292_2024-053 | 12 | thu hẹp quần thể | '- Chuyển tuyến: đối với bệnh tay chân miệng độ 2b trở lên hoặc độ 2a có bệnh phối hợp kèm theo.' → do_2b | bệnh viện huyện/tư nhân, **không có bệnh phối hợp** (suy ra) |
| A-292_2024-276 | 22 | mới (bỏ sót p22-m16) | '… 0 Paracetamol liều 10-15 mg/kg/lần (uống)' → 10–15 mg/kg | độ 2a nhập viện, Paracetamol, đường uống |
| A-292_2024-277 | 22 | mới, `internal_conflict` [10, 22] | 'n Sốt trên 2 ngày hoặc sốt > 39°C kèm nôn ói nhiều, lừ đừ, khó ngủ, quấy khóc vô cớ' → ≥ 39 °C | trẻ sốt kèm nôn ói nhiều, lừ đừ, khó ngủ, quấy khóc vô cớ (tiêu chí độ 2a) |
| A-292_2024-175 | 17 | gỡ → `_skipped` unit_gap | '… lặp lại sau 10 phút nếu còn co giật (tối đa 3 làn).' → tối đa 3 lần (số liều; không có đơn vị đếm hợp lệ) | độ 3, co giật |

## 6. Ghi chú cho người điều phối

1. **Cờ cho chênh dấu ở ngưỡng điểm.** Gắn `internal_conflict` cho chênh '≥ p' / '> p' làm 5 mẩu (037, 038, 039, 074,
   277) rời tập xác nhận, dù `vnsoc.grade._open_touch` coi hai ngưỡng điểm '> p' và '≥ p' là cùng giá trị (gap 0).
   Phản hồi 2760/2023 (điểm 4) đã nêu cùng vấn đề nhưng xử lý ngược lại (không gắn cờ cho chênh dấu khác). Nên có một
   quyết định chung (DECISIONS) trước khi đóng băng mẩu. Tôi làm theo kiểm toán và §5.8, tức phương án thận trọng.
2. **Ghép đối chiếu.** Chưa có quyết định ghép hay xét bản cũ nào cho mẩu 292/2024; mẩu chỉ có trong
   `match_candidates.jsonl` và `superseded_candidates.jsonl`. Vì vậy không cần `review invalidate`. Cần dựng lại ứng
   viên vì: 2 mẩu mới (276, 277), 4 mẩu gỡ, `population` của 048, 053, 055 đã đổi, `required_terms` và `moh_scope` của
   080 đã đổi.
3. **`data/interim/extraction_rejects.jsonl`** cần dựng lại: 292/2024 từ 36 lên 46 dòng.
4. **Khoảng trống bộ đọc mới**: chưa có đơn vị đếm liều ('liều', 'lần dùng thuốc', 'lần bù dịch'), xem 175 và 227 cũ.
   Nên đưa vào danh sách R1.2b. Tôi không sửa `review/extraction_calibration/reader_issues_main.md`, vì tệp này đang có
   thay đổi chưa commit của tiến trình khác.
5. **Người so ảnh**: 24 mẩu `reader_unit_assumed` (danh sách trong `_coverage.md`) và 2 mẩu mới (276, 277).

## 7. Tái hiện

```
cd "/d/phan chau trinh _ y khoa"
W=C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/repair__292_2024
PYTHONUTF8=1 .venv/bin/python $W/run_repair.py            # dựng lại từ bản sao lưu (idempotent; --dry-run để xem số)
PYTHONUTF8=1 .venv/bin/python -m vnsoc.extract.atoms_merge --only 292_2024 --out $W/merge/292_2024.jsonl   # giữ 273, loại 0
PYTHONUTF8=1 .venv/bin/python -m vnsoc.extract.verify_span data/interim/atoms_parts/292_2024.jsonl          # 0 không đạt
PYTHONUTF8=1 .venv/bin/python $W/check_all.py              # 5.5, 'times', bất biến của mẩu cũ, danh sách cờ
PYTHONUTF8=1 .venv/bin/python $W/render.py 22 300 9 24 50 33   # ô tiêu chí độ 3 tr.22: '> 100 / > 110 / > 115 mmHg'
PYTHONUTF8=1 .venv/bin/python $W/render.py 22 260 9 56 50 79   # ô độ 2b nhóm 1 và độ 2a tr.22: 'sốt ≥ 39⁰C'
PYTHONUTF8=1 .venv/bin/python $W/render.py 24 260 9 36 31 80   # ô độ 1 tr.24: '≥ 39°C hoặc kéo dài ≥ 48 giờ'
```
