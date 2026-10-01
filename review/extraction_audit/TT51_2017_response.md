# Phản hồi kiểm toán trích mẩu — Thông tư 51/2017/TT-BYT (phòng, chẩn đoán và xử trí phản vệ)

- **Người sửa: AI (atom-extractor, Claude Opus 5.5). Không phải người, không phải bác sĩ.** Ngày 2/10/2026.
- Căn cứ: `review/extraction_audit/TT51_2017.md` và `.json` (kiểm toán AI, Sonnet 5), nhiệm vụ
  `logs/wf/prompts/repair__TT51_2017.md` (kể cả QUYẾT ĐỊNH CỦA NGƯỜI ĐIỀU PHỐI), `configs/extraction_protocol.md` 1.1
  (sha256 8b2041f5…89c1, không đổi; khớp `protocol_sha256` của cả 158 mẩu), `docs/DECISIONS.md` 2026-10-02T01:27 và D38.
- Văn bản là bản quét: mọi chữ, số của span mới và của các giá trị sơ đồ nêu trong `internal_conflict` đã so với ảnh
  trang (render 200 dpi từ `data/raw/TT51_2017.pdf`: tr.8, 9, 16, 17, 19, 20). Đây là so sánh của AI; bước "Cần NGƯỜI so
  lại" (DECISIONS 2026-09-26T14:30) vẫn mở.
- Sao lưu trước khi sửa (giống hệt tệp lúc kiểm toán, sha256 `4c57181d…0dba6`):
  `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/extract/pre_repair_TT51_2017.jsonl`, `…_coverage.md`, `…_skipped.jsonl`.
- Mã sửa, tái chạy được từ bản sao lưu (ngoài repo): `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/repair__TT51_2017/`
  (`common.py`, `spec.py`, `new_atoms.py`, `run_repair.py`; nhật ký `changes.jsonl`). Chạy lại cho đúng tệp hiện có
  (sha256 `f122ce52…70df02`).
- Không sửa `src/`, `configs/`, `data/raw`, manifest; không đọc `data/runs/`; không truy cập web hay trang luật tư nhân;
  không commit.
- Trong đầu ra công cụ (lớp OCR, tệp dự án, kết quả lệnh) không gặp dòng nào tự xưng là nhắc hệ thống hay chỉ thị mới.
  Các thông báo "tệp đã đổi trên đĩa" của môi trường là do chính script của tôi ghi tệp.

## Kết quả

| Hạng mục | Số |
|---|---|
| Mẩu cũ được sửa | **39**. `span`, `page`, `section`, `population`, `intervention`, `cat_options`, `atom_id` và thứ tự dòng không đổi (kiểm bằng mã so với bản sao lưu). `vn` chỉ đổi ở 7 mẩu S3 (bỏ mục sơ đồ cùng văn bản, bản cũ giữ ở `extraction.repair[].removed`) |
| Mẩu thêm | **4**: A-TT51_2017-155, -156, -157, -158 |
| Mẩu xóa | **0** |
| `_skipped` | không đổi (34 dòng) |
| `_coverage.md` | cập nhật: số mẩu, quy tắc sơ đồ cùng văn bản, danh sách mục biên giới, các trang 8, 9, 16, 19, 20 |
| Kiểm bằng mã | `atoms_merge --only TT51_2017`: giữ **158**, **loại 0**; `vnsoc.schemas atom` OK 158; `verify_span` OK 158 |

Mỗi mẩu được sửa hoặc thêm có `extraction.repair` dạng {date, by, source, note}. Mẩu thêm có `added_in`.

## Xử lý từng điểm của kiểm toán

| Điểm | Xử lý |
|---|---|
| FIX -104 (S1) | Thêm `required_terms.phase` "bolus". Cả cụm lỗi S1 ở dưới |
| FIX -130 (S2) | Thêm `extraction.ambiguity` cho -129 và -130 ("và nếu": mẩu theo cách hiểu hai chỉ định song song; nếu HG3.5 chọn cách hiểu hội thì loại cả hai). Không thêm mẩu quần thể hội để tránh trùng |
| BỎ SÓT tr.9 (mạnh) | Thêm **-157** (khoản 4b: chỉ định truyền TM liên tục adrenalin khi đã có đường truyền, kém đáp ứng tiêm bắp, đã truyền đủ dịch) và **-156** (khoản 4a, người lớn: "Chuyển ngay sang truyền tĩnh mạch liên tục khi đã thiết lập được đường truyền"). Kiểm toán gợi ý một mẩu; tôi tách hai vì khác bối cảnh (§5.1): -156 là người lớn đang tiêm TM chậm khi chưa có đường truyền, -157 không phân tuổi và có điều kiện "đã truyền đủ dịch". Cả hai procedure/cat `indicated`, đối xứng -038/-043 |
| BỎ SÓT tr.11, tr.17 (biên giới) | Không thêm mẩu (quyết định 01:27). Ghi vào `_coverage.md` (mục biên giới) |
| S3 (DR8 cùng văn bản) | Theo quyết định 01:27, xem mục "S3" bên dưới |
| S5a | Thêm `population_inferred` cho 16 mẩu và một ghi chú chung trong `_coverage.md` |
| S5b | Không thêm mẩu cho PL V mục II (quyết định 01:27: không thêm hàng loạt mục biên giới). Ghi vào `_coverage.md` |
| S5c | Thêm `required_terms.kit` cho -121…-124 |
| S5d | Không cần sửa (kiểm toán đã đối chiếu ảnh -121…-125) |
| S5e | Giữ nguyên `vn[].text` có "(cấm)" ở -002, -132 và chú thích nguồn ở -031…-037, -089. Đây chỉ là chữ hiển thị; bộ dựng đáp án num đọc số |
| S5f | -111: thêm `extraction.ambiguity` và `extraction.vn_incomplete` {missing_text "> 2lần/2 tháng", reason unit_gap, skipped_line 23}. Bước câu hỏi cần loại khỏi tập xác nhận, hoặc bổ sung bộ đọc rồi thêm giá trị |
| S6 | Không làm được ở bước này: 3 liều (salbutamol 5 mg, glucagon 1–5 mg, diphenhydramin độ I 1 mg/kg) cần NGƯỜI sửa lớp OCR rồi mới trích. Các dòng thiếu đơn vị đếm/tiêu đề cột/histamine chờ bổ sung bộ đọc |
| Trang bổ sung tr.16 | Thêm **-158**: "Gọi 115 hoặc đến cơ sở khám, chữa bệnh gần nhất" (thẻ dị ứng, khi có dấu hiệu phản vệ). Đây là nơi điều trị rõ (§5.2, quyết định 01:27); vn gồm hai nhãn `call_emergency` và `nearest_facility` vì văn bản ghi "hoặc". Lý do loại cũ ("số điện thoại") không đứng. -127 ghi trỏ tới mẩu mới |
| Trang bổ sung tr.10 | V.1.b AMBU, "bơm tiêm điện": mục biên giới, chỉ ghi vào `_coverage.md` |

### S3 — giá trị sơ đồ PL X trong cùng văn bản (DECISIONS 2026-10-02T01:27)

Áp quy tắc cho cả 7 mẩu có `dr8_sources` cùng văn bản: -031, -032, -033, -034, -035, -037, -089. Ở mỗi mẩu:
- bỏ mục sơ đồ khỏi `vn` và bỏ `dr8_sources`;
- bỏ mục `same_value_locations` tr.19 khi đó là cùng ô sơ đồ nhưng khác giá trị (giữ mục tr.9 của -089 vì cùng giá trị 3–5 phút);
- thêm hoặc cập nhật `internal_conflict`: -031…-035 và -037 ghi `pages [9, 19, 20]`, -089 ghi `[9, 11, 19]`;
- ghi dấu vết ở `notes`; giá trị, `dr8_sources`, `notes` và `internal_conflict` cũ để nguyên văn ở `repair[].removed`.

Mẫu quyết định ghi `pages [9, 20]`. Tôi thêm tr.19 vì ảnh tr.19 có cùng ô TIÊM BẮP ("Trẻ em:1/5-1/3 ống").

Chạy lại phép thử của kiểm toán (`grade_short`, tolerance 0; 2 = đúng Bộ Y tế, 5 = không quy được):

| mẩu | 0,2 ml | 0,25 ml | 0,3 ml | 0,4 ml | 0,5 ml | 1 ml |
|---|---|---|---|---|---|---|
| -031 (< 10 kg) trước → sau | 2 → 2 | 2 → **5** | 2 → **5** | 5 | 5 | 5 |
| -032 (≈ 10 kg) | 2 → **5** | 2 | 2 → **5** | 5 | 5 | 5 |
| -033 (≈ 20 kg) | 2 → **5** | 2 → **5** | 2 | 5 | 5 | 5 |
| -034 (> 30 kg) | 2 → **5** | 2 → **5** | 2 → **5** | 5 | 2 | 5 |
| -035 (người lớn) | 5 | 5 | 5 | 5 | 2 | 2 |

Bộ chấm phân biệt lại được từng mức cân nặng. -089: "5–10 phút/lần" từ 2 thành 5.

**Phán đoán cần người điều phối xem: -035.** Sơ đồ ghi "Người lớn: 1/2 ống", hẹp hơn chính văn 0,5–1 ml. Bỏ mục này
khỏi `vn` không đổi kết quả chấm. Tôi vẫn gắn `internal_conflict`, vì quy tắc là "trùng → same_value_locations, khác →
internal_conflict", và vì đây là trường hợp đối xứng với -031: ở -031 giá trị chính văn nằm trong khoảng sơ đồ, nhưng
người điều phối vẫn gắn mâu thuẫn. Hệ quả là mẩu liều tiêm bắp người lớn ra khỏi tập xác nhận. Nếu người điều phối coi
"sơ đồ hẹp hơn" là không mâu thuẫn, chỉ cần chuyển ghi chú sang `same_value_locations` và xóa `internal_conflict` của
-035; giá trị không phải sửa.

## Lỗi hệ thống đã xử lý (rà toàn văn bản)

1. **S1 — `required_terms` thiếu pha liều.** Sửa 10 mẩu kiểm toán nêu: -067, -069, -086 ("tối đa"); -100, -103 ("tổng
   liều"); -101, -104 ("bolus"); -102, -105 ("sau bolus"/truyền); -087 ("duy trì"). Ở -087, khóa `route` trước đây gộp
   cả "duy trì"; nay `route` chỉ còn từ chỉ đường dùng. Rà thêm cùng lỗi:
   - -106: thêm phase "bolus" (số lần bolus);
   - -085: thêm phase "liều đầu" (suy từ "sau đó duy trì"), để tách khỏi -086 và -087 cùng quần thể trẻ em;
   - -084: thêm route "tiêm tĩnh mạch" (5 phút là thời gian tiêm, khác truyền duy trì), như -080.

   Sau sửa, mã tái hiện của kiểm toán trả về rỗng. -029/-030 khớp regex mở rộng chỉ vì có chữ "HA tối đa", nên không phải pha liều.
2. **S2 — điều kiện "và/hoặc" không ghi `ambiguity`.** Đã rà các câu có nhiều điều kiện. Ngoài -129/-130 không thấy
   mẩu nào tách điều kiện nối bằng "và" mà thiếu cờ. Đang có cờ: -002, -063, -079, -080, -087, -111.
3. **S3 — DR8 cùng văn bản.** Đã xử lý 7/7 mẩu. Không còn mẩu nào có `dr8_sources` same_document. Rà mọi
   `same_value_locations`: các mục còn lại đều cùng giá trị (-012/-013 chú thích sơ đồ "< 90 / > 30%", -046 "1-2 lít" =
   1.000–2.000 ml, -066 "1-2mg/kg"…).
4. **S4 — bỏ sót mục cat chỉ định/nơi điều trị.** Ngoài -156, -157 (tr.9) và -158 (tr.16), rà toàn văn bản tìm thêm
   **-155**: tr.8 III.6, vế đầu "Thiết lập đường truyền adrenalin tĩnh mạch … kim tiêm to … hoặc đặt catheter tĩnh mạch".
   Vế sau của cùng câu (đường truyền thứ hai) đã là -028. Cỡ kim vẫn ở `_skipped` dòng 6. Các mục biên giới khác không
   có giá trị nên chỉ ghi vào `_coverage.md`, không tạo mẩu.
5. **S5a — quần thể suy từ cấu trúc.** Ghi `population_inferred`:
   - ["severity"] cho -027…-030 và -037;
   - ["severity", "route"] cho -031…-035;
   - ["severity", "age"] cho -036;
   - ["response"] cho -038;
   - ["response", "access"] cho -040…-043;
   - ở mẩu mới: -155 ["severity"], -156 ["response", "access", "current_treatment"].

   27 mẩu chỉ có "độ II–III" ở `condition` được ghi một lần trong `_coverage.md`.
6. **S5c — `required_terms` rỗng.** Sau sửa không còn mẩu nào có `required_terms` rỗng.
7. **Mẩu nhắc lại (D38).** Rà bằng mã mọi cặp mẩu cùng slot và cùng giá trị. Không có cặp nào cùng quần thể và cùng can
   thiệp, vì người trích đã ghi vị trí lặp lại bằng `same_value_locations`. Vì vậy không gắn `restates` cho mẩu nào.

## Điểm bác bỏ

**0.** Tôi không thấy điểm nào của kiểm toán sai. Có ba chỗ tôi làm khác hoặc làm thêm so với gợi ý:

| Chỗ | Gợi ý của kiểm toán | Tôi làm | Lý do |
|---|---|---|---|
| Bỏ sót tr.9 | 1 mẩu | 2 mẩu | §5.1, khác bối cảnh |
| -035 | không đòi | gắn `internal_conflict` | Áp đúng quy tắc của người điều phối |
| Rà toàn văn bản | không nêu | thêm -155 và pha liều ở -084, -085, -106 | Cùng loại lỗi hệ thống |

## 5 ví dụ (span nguyên văn lớp OCR; trang PDF; đã so ảnh)

1. **-157** (tr.9, procedure/cat `indicated`, mẩu mới). Span: "b) Nếu đã có đường truyền tĩnh mạch, truyền tĩnh mạch liên
   tục adrenalin (pha adrenalin với dung dịch natriclorid 0,9%) cho người. bệnh kém đáp ứng với adrenalin tiêm bắp và đã
   được truyền đủ dịch." `ocr_reading`: "…cho người bệnh…".
2. **-156** (tr.9, procedure/cat `indicated`, người lớn, mẩu mới). Span kết thúc bằng "Chuyên ngay sang truyền tĩnh mạch
   liên tục khi đã thiết lập được đường truyên." Ảnh: "Chuyển … đường truyền."
3. **-158** (tr.16, procedure/cat {`call_emergency`, `nearest_facility`}, mẩu mới). Span: "3) Khi có dầu hiệu phản vệ:
   “Tiêm bắp adrenalin ngay lập tức” “Gọi 115 hoặc đến cơ sở khám, chữa bệnh gần nhất”". Ảnh: "Gọi 115".
4. **-031** (tr.9, dose/num ml, trẻ sơ sinh hoặc < 10 kg). Span: "a) Trẻ sơ sinh hoặc trẻ < 10kg: 0,2ml (tương đương
   1/5 ống)." `vn` = {0,2 ml}, đã bỏ "1/5–1/3 ống" của sơ đồ. `internal_conflict` pages [9, 19, 20].
5. **-104** (tr.12, dose/num ml/kg, trẻ em, gây mê/gây tê). Span: "- Trẻ em: tổng liều 10ml/kg, trong đó bolus 2ml/kg,
   tiếp theo truyền tĩnh mạch 0,2-0,5ml/kg/phút." `vn` = {2 ml/kg} (không đổi). Thêm `required_terms.phase` "bolus".

## Việc còn mở (cho người điều phối)

1. **Bước ghép cần chạy lại cho 7 mẩu S3.** `data/interim/match_candidates.jsonl` có -031…-035, -037, -089, và
   `atoms_matched_parts.jsonl`/`atoms_raw.jsonl` còn bản 154 mẩu cũ: chúng được tính với `vn` cũ (có giá trị sơ đồ). 4
   mẩu mới chưa có ứng viên đối chiếu. Tôi không sửa các tệp này (ngoài phạm vi).
2. **Nhất quán với quy tắc S3, chưa gắn cờ** (ngoài phạm vi quyết định, vì các mẩu này không có `dr8_sources`):
   - sơ đồ tr.19 ghi "Diphenhydramin: 10-50mg" không phân tuổi (`_skipped` dòng 33), so với -073 (người lớn 25–50 mg) và
     -074 (trẻ em 10–25 mg);
   - chú thích sơ đồ "HA tâm thu < 90mmHg" không phân tuổi, so với -011 (trẻ em < 70 mmHg).

   Nếu người điều phối áp quy tắc S3 cho cả giá trị sơ đồ không ghi quần thể, cần gắn `internal_conflict` cho -073, -074
   (có thể cả -011).
3. **Thí điểm (ngoài phạm vi).** `tests/test_decoys.py` có ghi chú "P-anaphylaxis-03 … MoH 200 µg and 200–333.3 µg (TT51)".
   Nghĩa là bản thí điểm có thể đang hợp tập giá trị sơ đồ cùng văn bản; nên xét lại theo quyết định 01:27.
4. **Khóa mới `extraction.vn_incomplete` (-111).** Chưa có mã nào đọc khóa này; cần cài ở bước dựng câu hỏi (T4.1).
5. **S6 và "Cần NGƯỜI so lại" lớp OCR** (tr.10, 11, 19, 20): chờ người.
