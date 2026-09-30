# Độ phủ trích mẩu — Thông tư 51/2017/TT-BYT (Hướng dẫn phòng, chẩn đoán và xử trí phản vệ), trang PDF 1–20

- PDF: `data/raw/TT51_2017.pdf` (20 trang, bản quét ký số từ kcb.vn, sha256 `cab611be…bd93a` khớp manifest). Không có lớp
  chữ: toàn bộ 20 trang dùng lớp OCR kèm (`data/interim/ocr/TT51_2017`, tesseract 5.4 vie+eng 300 dpi), áp tự động bởi
  `vnsoc.extract.verify_span`. Số trang in = số trang PDF.
- Người trích: atom-extractor (agent AI, không phải người), theo `configs/extraction_protocol.md` **1.1** (sha256
  `8b2041f5…89c1`), ngày 2026-10-01. Span cắt thẳng từ lớp chữ trang (giữa hai mốc nguyên văn), không gõ lại.
- OCR: mọi con số, đơn vị, dấu so sánh của từng mẩu đã được so với ảnh trang (`data/cache/page_images/TT51_2017_pNNN.png`;
  dòng có số phóng 300 dpi) — ghi `extraction.ocr_checked = true`, `ocr_check`, và chữ đúng theo ảnh ở
  `extraction.ocr_reading`. Chỗ OCR sai làm đổi giá trị: tr.9 mục tiêu và tr.19 '≥ 90/≥ 70 mmHg' (OCR '>'), tr.18 test nội
  bì '≥ 3mm' (OCR '>'): giá trị ghi theo ảnh; bộ chấm coi ngưỡng điểm '>' và '≥' là trùng nên vẫn đọc lại được. Chỗ OCR
  làm mất chữ số (tr.10 'Smg', tr.11 '1- -Smg', tr.19–20 'Img/kg') → không tạo mẩu, ghi `_skipped`. **Cần người so lại.**
- Kết quả: **154 mẩu** (classification/cat 4, dose/num 41, duration/num 19, first_line/cat 5, first_line/drugs 21, procedure/cat 36, procedure/drugs 2, procedure/num 12, schedule/num 2, target/num 2, threshold/num 10); bỏ qua có lý do **34 dòng** (ambiguous_scope 5, drug_table_gap 1, other 5, unit_gap 23).
- Tập giá trị cùng văn bản: giá trị của sơ đồ Phụ lục X đưa vào tập `vn` của mẩu Phụ lục III qua `extraction.dr8_sources`
  (khóa `same_document: true`, span tr.19/20 được verify_span kiểm) — mẩu A-TT51_2017-031, A-TT51_2017-032, A-TT51_2017-033, A-TT51_2017-034, A-TT51_2017-035, A-TT51_2017-037, A-TT51_2017-089. Vị trí lặp lại cùng giá trị ghi ở
  `extraction.same_value_locations` (không thêm giá trị). Hợp tập DR8 với văn bản khác (QĐ 3942/2014, 3312/2015...) KHÔNG
  làm ở bước này (§5.10).
- Mâu thuẫn nội bộ (§5.8, `extraction.internal_conflict`): A-TT51_2017-034, A-TT51_2017-037, A-TT51_2017-089 — tiêm bắp trẻ > 30 kg 0,5 ml vs sơ đồ 'Trẻ em
  1/5–1/3 ống'; chuyển TM 'sau 2-3 lần' vs '> 2 lần'; theo dõi giai đoạn cấp 3–5 vs 5–10 phút/lần.
- Phạm vi mơ hồ (§5.7, `extraction.ambiguity`): A-TT51_2017-002, A-TT51_2017-063, A-TT51_2017-079, A-TT51_2017-080, A-TT51_2017-087; quần thể còn lại ghi `_skipped` (ambiguous_scope).
- Điều 4–6 của Thông tư (tr.2–3) là nội dung chuyên môn (không phải trang quyết định/hành chính) nên được đọc và lấy mẩu;
  nội dung trùng phụ lục chỉ ghi vị trí. `valid_from` = 2018-02-15 (Điều 7 khoản 1; manifest ghi ngày ban hành 29/12/2017).
- Câu 'không được sử dụng/kê đơn' → tập nhãn {not_indicated, contraindicated}; 'không áp dụng/không thử' → not_indicated
  (mẫu phủ định nhận cả 'chống chỉ định').

## Trang đã đọc

| Trang | Nội dung | Mẩu | Bỏ qua | Ghi chú (không lấy / bỏ qua) |
|---|---|---|---|---|
| 1 | Thông tư: căn cứ, Điều 1 (phạm vi), Điều 2 (giải thích từ ngữ), Điều 3 (danh mục phụ lục) | 0 | 0 | Trang văn bản pháp quy — định nghĩa mô tả, không có khuyến cáo có giá trị. |
| 2 | Điều 3 (tiếp); Điều 4 nguyên tắc dự phòng (khoản 1–6); Điều 5 khoản 1 | 5 (001–005) | 0 | Không tạo mẩu: Điều 4 khoản 2 (cùng nội dung PL VIII khoản 1 → mẩu tr.17, ghi same_value_locations); đoạn ngoại lệ khoản 3 (hội chẩn + đồng ý bằng văn bản: thủ tục); khoản 4 (báo cáo ADR: hành chính); Điều 5 khoản 1 (adrenalin là thuốc thiết yếu — trùng mẩu thuốc đầu tay tr.8). |
| 3 | Điều 5 khoản 2–5; Điều 6 khoản 1–3; Điều 7–9 (hiệu lực, tham chiếu, trách nhiệm) | 4 (006–009) | 0 | Không tạo mẩu: Điều 5 khoản 4 (đào tạo); Điều 6 khoản 1 (trùng PL III mục I.3 → mẩu tr.8); Điều 6 khoản 2 (dẫn chiếu); Điều 7–9 hành chính (hiệu lực 15/02/2018 dùng cho valid_from). |
| 4 | Điều 9 (tiếp), nơi nhận, chữ ký | 0 | 0 | Trang hành chính — không có mẩu. |
| 5 | PL I: triệu chứng gợi ý, 3 bệnh cảnh lâm sàng, chẩn đoán phân biệt (đầu) | 4 (010–013) | 3 | Bỏ qua (unit_gap) 3 mốc đếm triệu chứng; chẩn đoán phân biệt là danh mục mô tả. |
| 6 | PL I chẩn đoán phân biệt (tiếp) | 0 | 0 | Danh mục mô tả — không có mẩu. |
| 7 | PL II phân độ 4 mức | 4 (014–017) | 2 | 4 mẩu phân độ (cat); bỏ qua (unit_gap) 'có từ 2 biểu hiện', '4 mức độ'. |
| 8 | PL III mục I–III | 11 (018–028) | 1 | Bỏ qua (unit_gap) cỡ kim 14/16G. Không tạo mẩu: I.2 (ai phải xử trí — ghi ở mẩu tr.19 'nhân viên y tế được phép tiêm bắp'), I.4, III.2 (dẫn chiếu mục IV), III.4 oxy (cùng giá trị mẩu tr.10; lớp OCR người lớn '6-101/phút' bị đọc sai nên dùng span tr.10), III.5 câu dẫn, III.7 (hội ý, báo cáo, hội chẩn: tổ chức). |
| 9 | PL III mục IV: mục tiêu, liều tiêm bắp, nhắc lại, chuyển tĩnh mạch, tiêm TM chậm, truyền TM liên tục, dịch, theo dõi | 23 (029–051) | 3 | Bỏ qua: tỉ lệ 1/10 (unit_gap), số liều TM chậm tối đa (other), mốc '1 giờ/lần đến 24 giờ' (other). Mục tiêu ≥ theo ảnh (OCR '>'). |
| 10 | Bảng tham khảo pha loãng/tốc độ truyền; PL III mục V.1–V.3 (đầu) | 21 (052–072) | 10 | Bỏ qua: 8 dòng bảng (unit_gap, đơn vị /phút ở tiêu đề cột), salbutamol khí dung 5 mg (OCR 'Smg'), tần suất 4–6 lần/ngày ở người lớn (ambiguous_scope). Không tạo mẩu: V.1.b bóp bóng AMBU (không điều kiện/giá trị), hàm lượng bình xịt 100 µg (thông số sản phẩm), '1 ml có 4 µg' (giá trị suy ra), 'tốt nhất qua bơm tiêm điện' (thiết bị). |
| 11 | PL III mục V.3 (tiếp: kháng H1, H2, glucagon, vận mạch); mục VI theo dõi | 19 (073–091) | 3 | Bỏ qua: glucagon người lớn 1–5 mg (OCR '1- -Smg'), glucagon duy trì ở người lớn và pha/tiêm ranitidin ở người lớn (ambiguous_scope). Không tạo mẩu: 'bảo đảm đường thở vì glucagon gây nôn' (lời khuyên, không giá trị), VI.4 (ngừng cấp cứu). |
| 12 | PL IV mục I.1 (chẹn beta), I.2 (gây mê, gây tê) | 15 (092–106) | 0 | Không tạo mẩu: I.1.a, I.2.a (mô tả), nồng độ sản phẩm Lipofundin/Intralipid 20%. |
| 13 | PL IV mục I.3 (cản quang), II.1 (gắng sức), II.2 (vô căn) | 14 (107–120) | 1 | Bỏ qua: '> 2 lần/2 tháng' (unit_gap). Không tạo mẩu: I.3.a (cơ chế), II.1.a–b (mô tả), II.1.c 'điều trị theo PL III' và II.2.b (dẫn chiếu), II.2.a (định nghĩa). |
| 14 | PL V: thành phần hộp thuốc (bảng), trang thiết bị tối thiểu tại cơ sở | 5 (121–125) | 7 | Bỏ qua 7 dòng dụng cụ (unit_gap: bản, cái, gói/hộp). Không tạo mẩu: mục II khoản 1–4, 6, 7 (danh mục trang thiết bị/thuốc không có số lượng). |
| 15 | PL VI: mẫu phiếu khai thác tiền sử dị ứng | 0 | 0 | Biểu mẫu — không có mẩu. |
| 16 | PL VII: mẫu thẻ theo dõi dị ứng (mặt trước, mặt sau) | 2 (126–127) | 0 | Không tạo mẩu: mặt trước (biểu mẫu), mục 1) dấu hiệu nhận biết (mô tả), 'Gọi 115...' (số điện thoại). |
| 17 | PL VIII: chỉ định làm test da (khoản 1–8) | 9 (128–136) | 0 | Không tạo mẩu: khoản 4 (dẫn chiếu PL IX); yêu cầu đồng ý bằng văn bản ở khoản 7 (thủ tục pháp lý). |
| 18 | PL IX: kỹ thuật test lẩy da và test nội bì | 15 (137–151) | 1 | Bỏ qua: chứng dương histamin 1 mg/ml (drug_table_gap). Không tạo mẩu: giải thích và ký phiếu đề nghị (thủ tục), danh mục dụng cụ và bơm tiêm 1 ml (thông số dụng cụ), kim nhựa ấn 'vuông góc' (không có số). Test nội bì: '≥ 3mm' theo ảnh (OCR '>'). |
| 19 | PL X mục I: sơ đồ chi tiết (bố cục nhiều cột; lớp OCR xen cột — đã đọc theo ảnh, phóng 300 dpi) | 2 (152–153) | 2 | Giá trị trùng/thuộc tập của mẩu PL III ghi ở extraction.dr8_sources (same_document: theo dõi 5–10 phút/lần) hoặc same_value_locations (mục tiêu ≥ 90/≥ 70, tiêm bắp 1/2 ống và 1/5–1/3 ống, nhắc lại 3–5 phút, > 2 lần tiêm bắp, TM chậm 50–100 µg, trẻ em không TM chậm, 0,1 µg/kg/phút, NaCl 1–2 lít và 10–20 ml/kg/10–20 phút, methylprednisolon 1–2 mg/kg người lớn, salbutamol xịt, 1–2 giờ/lần ≥ 24 giờ, thẻ dị ứng, khám lại 4–6 tuần, chú thích tụt HA < 90 mmHg / > 30%, ngừng tiếp xúc, nằm đầu thấp). Bỏ qua: diphenhydramin 10–50 mg và methylprednisolon mg/kg cho trẻ em (ambiguous_scope); diphenhydramin độ I 1 mg/kg (OCR 'Img/kg' ở cả tr.19 và tr.20) ghi ở dòng trang 20. |
| 20 | PL X mục II: sơ đồ tóm tắt; ghi chú in khổ A1/A2; chữ ký | 1 (154) | 1 | Giá trị tiêm bắp (Người lớn 1/2 ống; Trẻ em 1/5–1/3 ống) và '> 2 lần' đưa vào tập vn của mẩu tr.9 qua extraction.dr8_sources (same_document). Ghi chú in sơ đồ: hành chính. Diphenhydramin độ I 'Img/kg' → _skipped. |
