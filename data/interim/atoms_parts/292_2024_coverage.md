# Độ phủ trích mẩu — QĐ 292/QĐ-BYT ngày 06/02/2024 (Hướng dẫn chẩn đoán và điều trị bệnh tay chân miệng), trang PDF 1–24

- Người trích: atom-extractor (agent AI, không phải người), theo `configs/extraction_protocol.md` **1.1** (sha256
  `8b2041f5…89c1`), ngày 2026-10-02. Làm thủ công theo giao thức 1.1 (agent AI thay LLM trả phí; không gọi API).
- PDF: `data/raw/292_2024.pdf` (24 trang, sha256 `af11fa4d…0fce0` khớp manifest), bản quét sao y ký số của Sở Y tế Thanh Hóa
  (benhvienhatrung.vn). Không có lớp chữ: cả 24 trang dùng lớp OCR kèm (`data/interim/ocr/292_2024`, tesseract 5.4
  vie+eng 300 dpi), áp tự động bởi `vnsoc.extract.verify_span`. Số trang in = số trang PDF − 1 (trang 7 trở đi).
- Span CẮT thẳng từ lớp chữ OCR của trang (giữa hai mốc nguyên văn), không gõ lại; chữ đúng theo ảnh ghi ở
  `extraction.ocr_reading`. Mọi chữ số, đơn vị, dấu so sánh của từng mẩu đã được so với ảnh trang (render 100 dpi toàn
  trang, 220 dpi vùng có số; tệp ảnh ở thư mục tạm, không ghi vào dự án) → `extraction.ocr_checked = true`. **Cần người so lại**
  (DECISIONS 2026-09-26T14:30).
- Lỗi OCR có hệ thống ở văn bản này: '≥' đọc thành '>' (giá trị ghi theo ảnh; bộ chấm coi ngưỡng điểm '>' và '≥' là trùng
  nên vẫn đọc lại được); 'lần' đọc thành 'lằn' (số đọc không đơn vị → theo đơn vị mẩu); số mũ '⁰C' đọc thành '0C'
  ('390C' = 39 °C → bộ đọc hiểu 390: không tạo mẩu); 'µg' đọc thành 'ng'/'pg'; '6' đọc thành 'ó'. Mẩu nào bộ đọc không
  đọc lại được đúng giá trị theo ảnh thì KHÔNG tạo, ghi `_skipped` (reason other, ghi chú ocr_error).
- `valid_from` = 2024-02-06 (Điều 3: hiệu lực từ ngày ký; manifest). Không có văn bản sửa đổi.


## Kết quả

- **275 mẩu**; bỏ qua có lý do **36 dòng** (ambiguous_scope 1, drug_table_gap 6, image_only 3, other 12, span_across_pages 5, unit_gap 9).


| slot_type / value_kind | số mẩu |
|---|---|
| classification / cat | 11 |
| classification / num | 20 |
| dose / num | 44 |
| duration / num | 41 |
| first_line / cat | 3 |
| first_line / drugs | 11 |
| procedure / cat | 87 |
| procedure / num | 2 |
| schedule / num | 1 |
| target / num | 12 |
| threshold / cat | 5 |
| threshold / num | 38 |

## Mẩu gắn cờ (số cuối của atom_id A-292_2024-NNN)

- Mâu thuẫn nội bộ (§5.8, `extraction.internal_conflict`; bước câu hỏi loại khỏi tập xác nhận): 093, 096, 118, 123, 261, 266.
- Phạm vi mơ hồ (§5.7, `extraction.ambiguity`): 006, 023, 063, 113, 165, 172, 265.
- Quần thể suy ra (`extraction.population_inferred`): 047, 052, 250.
- Bộ đọc chỉ đọc lại được số KHÔNG kèm đơn vị (đơn vị trên lớp OCR bị méo, hoặc ô bảng không ghi đơn vị): giá trị lấy theo đơn vị của mẩu, đơn vị thật theo ảnh (`extraction.reader_unit_assumed`) — người kiểm OCR nên so các mẩu này trước: 006, 011, 015, 027, 035, 129, 130, 137, 141, 154, 169, 170, 175, 198, 201, 202, 203, 204, 205, 209, 221, 232, 241, 243, 256.
- Cùng giá trị ở vị trí khác của văn bản (`extraction.same_value_locations`, không thêm giá trị): 014, 102, 176, 177, 178, 266.

## Trang đã đọc

| Trang PDF (in) | Nội dung | Mẩu | Bỏ qua | Ghi chú (không lấy / bỏ qua) |
|---|---|---|---|---|
| 1 | Quyết định 292/QĐ-BYT (căn cứ, Điều 1–4, nơi nhận, chữ ký) | 0 | 0 | Trang quyết định — không có mẩu. Điều 3: hiệu lực từ ngày ký (06/02/2024). |
| 2 | Bìa hướng dẫn | 0 | 0 | Không có mẩu. |
| 3 | Danh sách ban biên soạn | 0 | 0 | Không có mẩu. |
| 4 | Danh sách ban biên soạn (tiếp) | 0 | 0 | Không có mẩu. |
| 5 | Mục lục | 0 | 0 | Không có mẩu. |
| 6 | Mục lục (tiếp) | 0 | 0 | Không có mẩu. |
| 7 (6) | I. Đại cương; II.1.1 triệu chứng lâm sàng (các giai đoạn) | 0 | 0 | Mô tả dịch tễ, tác nhân, diễn tiến (ủ bệnh 3–7 ngày, khởi phát 1–2 ngày, toàn phát 3–10 ngày, loét 2–3 mm, tổn thương da < 7 ngày) — mô tả, không lấy (cùng quy ước các văn bản khác). |
| 8 (7) | II.1.1 (tiếp), 1.2 các thể lâm sàng; 2.1 xét nghiệm cơ bản; 2.2 xét nghiệm theo dõi | 7 (001–007) | 0 | Không lấy: thời điểm biến chứng ngày 2–5/7, thể tối cấp 24–48 giờ (mô tả); CRP < 10 mg/L (giới hạn bình thường); mô tả dịch não tủy. |
| 9 (8) | 2.3 xét nghiệm vi rút; 2.4 MRI; 3 chẩn đoán; 4 chẩn đoán phân biệt; 5 biến chứng (thời điểm) | 7 (008–014) | 0 | Không lấy: 3.1 chẩn đoán ca lâm sàng 'dựa vào lâm sàng và dịch tễ' (định nghĩa, không có giá trị); chẩn đoán phân biệt (danh mục mô tả); thời điểm biến chứng (mô tả). |
| 10 (9) | 5.1 biến chứng thần kinh; 5.2 biến chứng tim mạch, hô hấp; 6 phân độ: độ 1, độ 2a | 9 (015–023) | 2 | Không lấy: 5.1 (mô tả; cơn giật mình 1–2 giây là mô tả); 'Da nổi bông...' và 'Phù phổi cấp' (không có giá trị); 'Có ≥ 1 dấu hiệu' (đếm dấu hiệu, tầm thường, không tạo mẩu). Bỏ qua: tần suất < 2 lần/30 phút (unit_gap), 39⁰C (OCR '390C'). |
| 11 (10) | 6.2.2 độ 2b nhóm 1, nhóm 2; 6.3 độ 3; tiêu đề 6.4 độ 4 | 18 (024–041) | 2 | Mỗi gạch đầu dòng dấu hiệu là một mẩu: dấu hiệu có ngưỡng số → num (ngưỡng), không có số → cat (độ). Không lấy: 'Có dấu hiệu thuộc nhóm 1 hoặc nhóm 2', 'Có ≥ 1 dấu hiệu' (đếm), 'mạch chậm cần đánh giá thêm' (không giá trị), 'mức P thang AVPU' (đã nằm trong mẩu Glasgow). Bỏ qua: ≥ 2 lần/30 phút (unit_gap), hiệu chỉnh mạch theo nhiệt độ (unit_gap). |
| 12 (11) | Tiêu chí độ 4; III.1 nguyên tắc điều trị; III.2 phân tuyến điều trị (xã, huyện, tỉnh) | 16 (042–057) | 1 | Không lấy: các nguyên tắc chung không giá trị (cấp cứu kịp thời, phân độ đúng, theo dõi sát, dinh dưỡng); 'Hội chẩn với tuyến trên' (thủ tục). Bỏ qua: dấu hiệu độ 4 không số (span_across_pages: nhãn độ 4 ở tr.11). |
| 13 (12) | III.2.4 tuyến cuối; III.3 điều trị cụ thể; 3.1 độ 1 (nơi điều trị, hạ sốt, chăm sóc, nghỉ học, nhập viện, tái khám, dấu hiệu tái khám ngay) | 21 (058–078) | 5 | Không lấy: 'Đánh giá, phân loại và xử trí theo phân độ' (nguyên tắc); dinh dưỡng, vệ sinh răng miệng, nghỉ ngơi, tránh lây lan (lời khuyên chung không giá trị). Bỏ qua: antacid, povidone-iodine (drug_table_gap), khoảng cách Paracetamol uống (ambiguous_scope), 39⁰C (OCR), 'tái khám mỗi ngày' (không số). |
| 14 (13) | 3.1 (tiếp: dấu hiệu tái khám ngay); 3.2 độ 2; 3.2.1 độ 2a (thuốc, theo dõi, yếu tố nguy cơ); 3.2.2 độ 2b (nơi điều trị, tư thế, oxy, phenobarbital) | 29 (079–107) | 4 | Không lấy: 'nên bố trí trẻ cùng phân độ vào cùng phòng' (tổ chức), 'Điều trị như độ 1', 'theo dõi sát, hướng dẫn người nhà dấu hiệu chuyển độ' (không giá trị), 'Hạ sốt nếu trẻ có sốt'. Bỏ qua: dấu hiệu tái khám ngay đầu trang (span_across_pages), 'chia 2 lần' (unit_gap), 39⁰C và 6 l/phút (OCR). |
| 15 (14) | 3.2.2 độ 2b (tiếp): Immunoglobulin, chống phù não, theo dõi; 3.3 độ 3: nơi điều trị, oxy, chỉ định đặt nội khí quản, phenobarbital | 28 (108–135) | 4 | Không lấy: '(Phụ lục 2: cân nặng hiệu chỉnh ...)' (dẫn chiếu), 'trẻ không đáp ứng phenobarbital ... đánh giá dấu hiệu chuyển độ 3' (không giá trị). Bỏ qua: '1 liều duy nhất' (unit_gap), dịch 1/2–3/4 nhu cầu (unit_gap), Mannitol/NaCl 3% (drug_table_gap), oxy 6 lít/phút (OCR). |
| 16 (15) | 3.3.4 Immunoglobulin; 3.3.5 Dobutamin; 3.3.6 Milrinone; 3.3.7; 3.3.8 hạ sốt tích cực (chỉ định, cách làm) | 30 (136–165) | 3 | Không lấy: 3.3.7 (điều chỉnh nước-điện giải, không giá trị), 'Lau mát hạ sốt'. Bỏ qua: liều khởi đầu Dobutamin (OCR 'ng'), tên Dobutamin ở tiêu đề (OCR), ngưỡng > 40 °C trước Methylprednisolone (span_across_pages). |
| 17 (16) | Methylprednisolone (tiếp từ tr.16); 3.3.9 co giật; 3.3.10 HA động mạch xâm lấn; 3.3.11 lọc máu liên tục; 3.3.12 theo dõi; 4.4 độ 4: nơi điều trị, an thần đặt nội khí quản | 32 (166–197) | 2 | Không lấy: 'Theo dõi sát HA khi truyền' (không giá trị). Bỏ qua: tên thuốc 'Methyl prednisolone' (drug_table_gap), HA trung bình < 50 mmHg (OCR 'SO'). Các mẩu Methylprednisolone dùng span tr.17 (điều kiện mở đầu ở cuối tr.16). |
| 18 (17) | 4.4.1 b) bảng cài đặt máy thở ban đầu, c) mục tiêu; 4.4.2 chống sốc a)–d), chỉ định CVP | 21 (198–218) | 5 | Không lấy: 'Đo áp lực tĩnh mạch trung ương, huyết áp động mạch xâm lấn' ở nhánh c) và d) (trùng các danh sách chỉ định tường minh), dẫn chiếu Phụ lục 2. Bỏ qua: I/E 1/2 (unit_gap), Dobutamine 5–20 (OCR 'ng'), 15 phút và LR/NS của test dịch (unit_gap, drug_table_gap), chỉ định HA xâm lấn (span_across_pages). |
| 19 (18) | Chỉ định HA xâm lấn (tiếp từ tr.18); 4.4.2 e) đánh giá đáp ứng hồi sức; 4.4.3; 4.4.4 Immunoglobulin; 4.4.5; 4.4.6 ECMO (chỉ định) | 25 (219–243) | 3 | Không lấy: 'sau đó điều chỉnh tốc độ theo CVP và đáp ứng lâm sàng' (không giá trị), 4.4.3 (điều trị rối loạn điện giải..., không giá trị), 4.4.5 (dẫn chiếu độ 3), 'huyết động chưa ổn định, chỉ số tim thấp, men tim tăng cao' (không số). Bỏ qua: 15 phút/'giờ đầu' (unit_gap), Adrenaline tối đa và Noradrenaline (OCR 'ng'), lactate > 5 (OCR 'S'), '1 liều duy nhất' (đã ghi ở tr.15). |
| 20 (19) | ECMO (tiếp: nước tiểu, rối loạn nhịp; không chỉ định); 4.4.7 kháng sinh; 4.4.8; 4.4.9 theo dõi; IV chăm sóc điều dưỡng; V tiêu chuẩn xuất viện; VI.1 (tiêu đề) | 13 (244–256) | 1 | Không lấy: '(Xin ý kiến thông qua hội chẩn Bệnh viện)' (thủ tục), 4.4.8 (không giá trị), IV (cần có lưu đồ — tổ chức), V a) độ 2b–4 (4 điều kiện không có số), V b) 'Ăn được qua đường miệng', 'đủ 4 điều kiện' (đếm). Bỏ qua: tiêu chí ECMO đầu trang (span_across_pages). |
| 21 (20) | VI.1 nguyên tắc phòng bệnh (tiếp); VI.2 phòng bệnh tại cơ sở y tế; VI.3 phòng bệnh ở cộng đồng | 3 (257–259) | 1 | Không lấy: 'Trên thế giới hiện nay đã có vắc xin phòng bệnh' (mô tả, không phải khuyến cáo cho quần thể), phòng ngừa chuẩn, cách ly theo nhóm, khẩu trang, xử lý chất thải, vệ sinh cá nhân, rửa đồ chơi, hạn chế tiếp xúc (không giá trị). Bỏ qua: hóa chất Cloramin B như lựa chọn (drug_table_gap, ghi ở SKIPS). |
| 22 (21) | Phụ lục 1: lưu đồ phiếu đánh giá, phân độ và xử trí (độ 1 → độ 4) | 2 (260–261) | 1 | Lớp OCR chỉ có một phần lưu đồ (tiêu chí độ 3 một phần, độ 2b nhóm 2, nhóm 1, độ 2a và ô xử trí 2b, 2a). Giá trị trùng phần chữ ghi ở same_value_locations; mẩu mới: xét nghiệm độ 2a (CTM, đường huyết nhanh) và nơi nằm của độ 2a có yếu tố nguy cơ (mâu thuẫn với tr.14, gắn internal_conflict). Ô độ 4, ô xử trí độ 3, ô độ 1: image_only. |
| 23 (22) | Phụ lục 2: cân nặng hiệu chỉnh (bù dịch, thở máy, liều Immunoglobulin) và bảng cân nặng theo tuổi/giới | 4 (262–265) | 1 | Bảng số chỉ có trên ảnh → image_only. 'chỉ ước tính cho những giờ đầu' (không số) không tạo mẩu. |
| 24 (23) | Phụ lục 3: lưu đồ chăm sóc điều dưỡng (độ 1, độ 2, độ 3–4) | 10 (266–275) | 1 | Lớp OCR chỉ có ô độ 2. Không lấy: 'Nằm phòng riêng theo nhóm TCM' (tổ chức), 'Phenobarbital uống hoặc truyền TM', 'Immunoglobulin truyền TM (Độ 2b nhóm 2)', 'Thở oxy cannula (Độ 2b)' (trùng phần chữ, ghi same_value_locations), chú thích cân nặng hiệu chỉnh (trùng Phụ lục 2). Mẩu theo dõi 6-12 giờ của độ 2b nhóm 1 mâu thuẫn với tr.15/tr.22 (internal_conflict). Ô độ 1, ô độ 3–4: image_only. |
