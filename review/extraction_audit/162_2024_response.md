# Phản hồi kiểm toán và bước sửa — 162/2024 (Lao)

- Người sửa: atom-extractor (agent AI, Opus), 2/10/2026. Không phải người, không phải bác sĩ.
- Căn cứ: `review/extraction_audit/162_2024.md` và `.json` (Sonnet 5), giao thức `configs/extraction_protocol.md` 1.1
  (sha256 `8b2041f5…89c1`, khớp mọi mẩu), quyết định người điều phối DECISIONS 2026-10-02T01:27.
- Đầu vào trước khi sửa: 18 tệp phần có sha256 đúng như phụ lục kiểm toán. Bản sao lưu:
  `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/extract/pre_repair_162_2024__*`. Một lượt sửa trước (02:52–03:03) chỉ để lại
  bản sao lưu và mã quét, không sửa tệp nào; bản sao lưu đó trùng byte với trạng thái đã kiểm toán nên được dùng lại.
- Không sửa `src/`, `configs/`, `data/raw`, manifest; không đọc `data/runs/`; không truy cập trang luật tư nhân; không commit.

## 0. Kết quả

| | Trước | Sau |
|---|---|---|
| Mẩu (6 phần) | 1605 | **1577** (gỡ 37, thêm 9) |
| Dòng `_skipped` | 299 | **338** (+37 cho mẩu gỡ, +2 mục kiểm toán không tạo được mẩu) |
| `atoms_merge --only` từng phần | LOẠI 0 | **LOẠI 0** ở 6/6 phần; `vnsoc.schemas atom` OK 1577 |
| atom_id trùng | 0 | 0; atom_id cũ giữ nguyên, mẩu mới đánh tiếp số trong đúng tệp phần |

Mẩu có sửa ghi vết ở `extraction.repair` ({date, by, source, note}, như bước sửa 2388/2024): 225 mẩu. Mẩu gỡ được lưu
nguyên văn kèm atom_id, lý do và cách khôi phục ở `review/extraction_audit/162_2024_removed_atoms.jsonl`. Tệp phần
giữ đúng kiểu xuống dòng gốc (CRLF hoặc LF theo từng tệp), nên diff chỉ gồm dòng thật sự đổi.

## 1. Ba mẩu fix của mẫu 40

| Mẩu | Kiểm toán | Đã làm |
|---|---|---|
| A-162_2024-p037-021 | unit 'times' cho '2 mẫu' (S1) | Gỡ → `_skipped` unit_gap (đề xuất đơn vị 'sample'). Không thể thêm đơn vị vì bước này không được sửa `src/`. |
| A-162_2024-p073-102 | `required_terms.direction` chứa đáp án | direction chỉ còn 'lớn hơn', 'trên' / 'more than', 'above'. |
| A-162_2024-p037-081, -097 | key_drugs bị cắt theo bộ đọc | Gỡ → `_skipped` drug_table_gap. Đã thử trước: với key_drugs đủ ([isoniazid, rifampicin, pyrazinamide, ethionamide]; [bedaquiline, levofloxacin, linezolid, clofazimine]) `verify_atom` báo không đọc lại được giá trị; tr.47 và tr.49 không có câu nào ghi tên đầy đủ để làm span khác. |

## 2. Lỗi hệ thống

**S1 (unit 'times' thay đơn vị đếm).** Rà lại cả 6 phần bằng `parse_nums` trên chữ của từng giá trị: đúng 35 mẩu / 36
giá trị như kiểm toán (mẫu 9, thuốc/loại 17, liều 9). Gỡ cả 35; mỗi mẩu có một dòng `_skipped` unit_gap ghi atom_id cũ,
giá trị, quần thể, đơn vị đề xuất ('sample', 'drug', 'dose') và slot đúng cho 6 mẩu dùng 'schedule' cho tổng số
(p109-284, -470, -471 → procedure; p109-062, -114 → duration; p109-098 → threshold). Sau khi gỡ, chỉ còn 3 mẩu 'times'
mà bộ đọc đọc đúng nghĩa (p037-302, -304 'lần mỗi tuần'; p109-200 bội số mức bình thường). Đã ghi hai dòng vào
`review/extraction_calibration/reader_issues_main.md` (đơn vị đếm; mã thuốc H/R/Z, HPMZ, gộp C3–BPaL) để người điều phối
thêm vào bộ đọc rồi khôi phục các mẩu với atom_id cũ.

**S2 (required_terms lộ đáp án).** Sửa 8 mẩu kiểm toán nêu: p073-095, -096, -099, -102, -103, -105 (chỉ giữ từ chỉ
chiều), p037-080 (bỏ '6 tháng', '6-month' và cả mã '6HRZEto'; condition bỏ 'phác đồ 6 tháng'), p037-176 (bỏ
'18-month'). Rà toàn văn bản theo cùng quy tắc (số trong required_terms trùng giá trị và cùng đơn vị, hoặc mã phác đồ
mà số đầu là chính đáp án thời gian) và sửa thêm 9 mẩu: p037-052, -053 ('2HPMZ/2HPM' → 'A1a'), p073-162 ('sau 06 tháng
đầu' → 'từ tháng thứ 7 trở đi'; câu cũ còn bị QC lộ giá trị loại), p109-044 (6H), -061 (3HP, 3 tháng ≈ 12 tuần), -113
(1HP), -120 (3HR), -149 (4R), -171 (6L): phác đồ gọi bằng thành phần và nhịp dùng thuốc, thêm khóa `ltbi`; notes dặn
câu hỏi không dùng mã. Các trùng số khác là trùng ngẫu nhiên, giữ nguyên: nhãn C1b/C2a/C2b; 'dưới 10 tuổi' ở mẩu
điểm > 10 (p001-101); '02 tháng đầu' với đáp án 02 tuần (p073-058); 'sau tháng thứ hai' với 2 tuần (p037-263); 'nhỏ
hơn 5 lần' với 3–5 ngày (p073-101); mã 3HP/3HR/4R ở mẩu liều hoặc mẩu ngưỡng tuần; hàm lượng dạng thuốc; mục bảng điểm
Marais.

Ghi nhận thêm, không sửa vì không phải lộ số: p073-078 có required_terms 'nhạy cảm với Capreomycin' trong khi đáp án là
capreomycin. Tương tự, p109-332, -386, -387, -389 có required_terms 'nhạy rifampicin' hoặc 'nhạy clarithromycin', và p037-174
có 'bedaquiline can be used'. Quần thể ở đây chính là điều kiện nhạy thuốc của văn bản, nên câu hỏi sẽ gợi ý đáp án. Bước
câu hỏi cần xét các mẩu này.

**S3 (bản lặp trong văn bản).** Ghi `extraction.same_doc_locations` = [{page, section, text}] (định dạng của 2131/2026)
trên 54 mẩu giữ lại. Mỗi `text` là đoạn trích đã kiểm có nguyên văn trên trang đó. Danh sách gồm 5 mục kiểm toán nêu: p001-062
(tr.29) và p037-002, -003, -004, -005 (tr.40). Phần rà toàn văn bản từ ghi chú `_coverage.md` và `extraction.notes`
thêm: p001-007, -008 (tr.22), -046…-048 (tr.24), -068 (tr.25), -071, -076, -123 (tr.23), -074, -101 (tr.32), -124…-134
(lưu đồ LF-LAM tr.152–154), p037-027, -028 (tr.42), -087, -088 (tr.50), -176 (tr.58), -182 (tr.62, 64), -221 (tr.64,
72), -222 (tr.64), p073-116 (tr.93), -165 (tr.94), -169 (tr.80, 81), p109-020, -021 (tr.113), -023, -024 (tr.114),
-192…-196, -219, -221…-224 (Bảng 12 tr.124), -290 (tr.144), p181-281 (tr.205). Chú thích **** tr.144 lặp tiêu chuẩn của
p109-288, mẩu đã gỡ ở S1. Không ghi chỗ trùng giữa các phần mà người trích đánh dấu 'có thể trùng mẩu': p181-010, -017
so với Bảng 1 tr.180; p181-245…-255 so với tr.69 (bối cảnh khác); p181-297…-302 so với tr.100–101. Đây là các mẩu riêng
đã có, nên giữ hay gộp là chính sách DR8/bản lặp mà người điều phối cần quyết định.

**S4 (bảng liều Phụ lục 6 phần lớn ở `_skipped`).** Không đổi. Muốn trích được các dòng này cần ngoại lệ giao thức: cho
phép tiêu đề cột nằm ở trang trước và thêm lý do 'span_limit'. Đó là quyết định của người điều phối.

**S5 (Bảng số 10 'Theo TCYTTG – năm 2022', 145 mẩu tr.185–191).** Ghi `extraction.attributed_to` (cùng khóa như Phụ lục 6
của 1154/2024) trên đúng 145 mẩu. Đây chỉ là dấu nguồn; giữ hay loại khỏi tập chính vẫn chờ quyết định.

## 3. Mục bỏ sót (9) và mẩu thêm

| Mục kiểm toán | Đã làm |
|---|---|
| p40-A2 KSĐ kiểu hình cho bệnh phẩm ngoài phổi chưa có chỉ định SHPT | Thêm A-162_2024-p037-340 (procedure/cat, indicated; same_doc tr.37). |
| p40-A6 KSĐ kiểu hình trên chủng cấy để phát hiện kháng E, Z | Thêm p037-341 (procedure/cat, indicated; same_doc tr.38). Câu 'cần hội chẩn…' là thủ tục, không tạo mẩu. |
| p71-A1b phác đồ chuẩn 06 tháng cho người nhiễm HIV mắc lao nhạy cảm | Thêm p037-342 (duration 6 tháng). |
| p71-A2a đáp án là phác đồ 2HPMZ/2HPM (HIV ≥ 12 tuổi) | Không tạo được: parse_drugs('2HPMZ/2HPM') rỗng → `_skipped` drug_table_gap (đề xuất key_drugs và mã P, M). |
| p71-A2b 04 tháng 2HPMZ/2HPM ở người nhiễm HIV | Thêm p037-343 (duration 4 tháng; CD4 > 100, tuổi, cân nặng ở population). |
| p71-A3b 04 tháng 2HRZ(E)/2HR, trẻ 03 tháng–16 tuổi lao thể nhẹ | Thêm p037-344 (duration 4 tháng). |
| p113-A1, A2 Sơ đồ 7 | Thêm p109-478 (trẻ tiếp xúc < 5 tuổi), p109-479 (người nhiễm HIV): không triệu chứng → điều trị lao tiềm ẩn (đã mở ảnh trang; image_checked). |
| (mục dưới ngưỡng) thân Sơ đồ 8 tr.114 không có mẩu | Thêm đối xứng p109-480 (tiếp xúc ≥ 5 tuổi), p109-481 (nhóm nguy cơ cao khác): TST/TBST/IGRA dương, X-quang bình thường → điều trị lao tiềm ẩn. Nhánh 'Âm → Tái khám định kỳ' là thủ tục, không tạo mẩu (DECISIONS 01:27). |
| p29-A2 trẻ em: mọi thể lao ngoài phổi là nặng trừ hạch ngoại biên đơn độc, màng phổi không phức tạp | Không tạo mẩu, ghi `_skipped` other: xem mục 4. |

Mọi mẩu mới có span cắt từ chữ trang đã chuẩn hóa (không gõ tay), đã qua `Atom.model_validate` và `verify_atom` trước khi
ghi. Các mã phác đồ chứa đáp án không đưa vào required_terms.

Thêm p037-241: ghi `extraction.ambiguity` cho phạm vi 'tiền sử' (ghi chú ở mẫu ok của kiểm toán).

## 4. Điểm không làm theo kiểm toán (giữ nguyên, có lý do)

1. **p29-A2 (phân loại mức nặng lao ngoài phổi ở trẻ em) không thành mẩu.** Giao thức 1.1 §1 chỉ lấy classification có
   giá trị số, và §5.2 không liệt kê phân loại mức nặng. Quy ước của phần p001-036 cũng loại có chủ ý mọi phân loại không
   số. DECISIONS 01:27 dặn không thêm hàng loạt mục biên. Kiểm toán cũng xếp mục này là biên và đề nghị chọn một trong hai:
   thêm cả hai mẩu hoặc ghi cả hai vào `_skipped`. Tôi chọn ghi `_skipped`: dòng trẻ em mới là 'other', dòng người lớn đã có
   ở `p001-036_skipped` dòng 9 là unit_gap. Nếu người điều phối mở rộng §5.2 thì tạo cả hai; cách tạo đã ghi trong
   `proposed`.
2. **S1, phương án 'thêm đơn vị đếm vào bộ đọc' không làm ở bước này** vì đề bài cấm sửa `src/`/`configs/`. Tôi chọn
   phương án còn lại (gỡ về `_skipped`). Các mẩu đó khôi phục được nguyên trạng với atom_id cũ.

Không có điểm nào tôi cho là kiểm toán sai về giá trị hay trang.

## 5. Ảnh hưởng tới các bước sau (cho người điều phối)

- Quyết định ghép đã có của mẩu bị gỡ nay không còn mẩu đi kèm. Bước gắn (attach) sẽ bỏ qua chúng:
  - foreign r2 tb 02: p037-021, -023, mọi quyết định đều 'no';
  - foreign r2 tb 03: p037-081, có 'match' với F-tb-013;
  - foreign r2 tb 04: p037-097, mọi quyết định đều 'no';
  - superseded r2 162_2024 002: p109-062 'same', p109-241 'absent';
  - superseded r2 162_2024 003: p109-470 'absent';
  - superseded r2 1019_2025 001: p037-023 'same'.
  Khi khôi phục với atom_id cũ, các quyết định này dùng lại được.
- Cần chạy lại phần dùng chung: `atoms_merge` toàn bộ (`atoms_raw.jsonl`), gộp `extraction_rejects.jsonl`, ứng viên
  nước ngoài và bản cũ cho 9 mẩu mới cùng 17 mẩu đổi required_terms/condition. Tôi không chạy vì đây là tệp dùng chung
  và các lô sửa khác đang chạy song song.
- Đầu ra công cụ trong phiên không có dòng nào tự xưng là nhắc hệ thống hay chỉ thị mới.

## 6. Tái hiện

Mã của bước sửa (ngoài repo): `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/repair__162_2024/` (`stepA_remove.py` …
`stepH_coverage.py`, nhật ký `actions.jsonl`). Tự kiểm:
`PYTHONUTF8=1 .venv/bin/python -m vnsoc.extract.atoms_merge --only 162_2024__<phần> --out <tmp>` → LOẠI 0 ở cả 6 phần.
