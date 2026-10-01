# Độ phủ trích mẩu — QĐ 678/2025 (Hướng dẫn kỹ thuật các can thiệp dự phòng lây truyền HIV, viêm gan B và giang mai từ mẹ sang con), trang PDF 1–26

- PDF: `data/raw/678_2025.pdf` (26 trang, có lớp chữ, không OCR; sha256 `7523f9ee…db8d178b5`, khớp manifest). Trang QĐ
  ký số là tệp riêng `678_2025__3241fdd5.pdf` (không thuộc phần trích). Phần này gồm toàn bộ 26 trang của tệp hướng dẫn.
- Người trích: atom-extractor (agent AI), theo `configs/extraction_protocol.md` **1.1** (sha256 `8b2041f5…89c1`), ngày
  2/10/2026. Không dùng LLM trả phí, không đọc `data/runs/`. `valid_from` = 2025-02-26 (manifest `issued`; số, ngày của
  QĐ trong manifest còn ghi "chưa xác nhận").
- Kết quả: **150 mẩu** (`A-678_2025-001` … `-150`), **11 dòng bỏ qua** (`678_2025_skipped.jsonl`).
  `vnsoc.schemas atom`: OK 150/150. `atoms_merge --only 678_2025`: giữ 150, **loại 0**.
- Số trang in: tr.PDF 1–2 không đổi; tr.PDF n (n ≥ 3) = trang in n − 2 (ghi ở `extraction.printed_page`).
- Mọi span được CẮT bằng mã từ chữ trang (`verify_span.page_text`) giữa hai đoạn mốc, không gõ lại. Bốn lưu đồ (tr.16–19)
  đã đối chiếu ảnh trang (`data/cache/page_images/678_2025_p016.png` … `_p019.png`) để xác định nhánh; lớp chữ của lưu đồ
  dính chữ ('trịARV', 'trẻ18', 'sửdụng') và có ký tự vùng riêng U+F076 (ký hiệu ❖) — span chép đúng lớp chữ.
- Dấu thập phân của văn bản là dấu phẩy ('2,4 triệu đơn vị', '0,5'); Sơ đồ 3 dùng dấu phẩy hàng nghìn kiểu Anh
  ('100,000-150,000', '50,000') — bộ đọc hiểu đúng là 100000/150000/50000 (đã thử), không có vấn đề decimal_style.
- Mỗi mẩu cat được thử với câu trả lời đúng và câu sai tự viết (không lấy từ đầu ra mô hình) bằng `vnsoc.grade.parse_values`
  trước khi ghi. Kiểm §5.5 bằng mã: mọi cặp mẩu cùng `intervention` + `slot_type` có mọi thuộc tính quần thể khác nhau nằm
  trong `required_terms` (0 thiếu); cặp duy nhất cùng quần thể khác giá trị (102/140) là mâu thuẫn nội bộ đã gắn cờ.

## 1. Trang đã đọc

| Trang PDF (in) | Nội dung | Mẩu | Không lấy / lý do |
|---|---|---|---|
| 1 (1) | Bìa hướng dẫn | 0 | bìa |
| 2 (2) | Danh sách thành viên tham gia xây dựng | 0 | hành chính |
| 3 (1) | I. Đại cương: đặt vấn đề, phạm vi, nguyên tắc | 2: 001–002 | Đặt vấn đề, phạm vi áp dụng: mô tả. |
| 4 (2) | Nguyên tắc (tiếp); II.1 thông tin trước xét nghiệm; II.2 xét nghiệm | 3: 003–005 | 'Phụ nữ mang thai được chẩn đoán … cần được can thiệp dự phòng', 'trẻ … cần được quản lý, theo dõi', trách nhiệm phối hợp: nguyên tắc chung, không có giá trị phân biệt. II.1 (nội dung tư vấn, 'khám thai lần đầu' trùng 001). 'test nhanh hoặc các kỹ thuật khác phù hợp': mở. 'sinh phẩm được cấp phép', chuyển mẫu đến phòng xét nghiệm có năng lực: hành chính. Chú thích 1: dẫn chiếu 2674/QĐ-BYT. |
| 5 (3) | Lưu ý xét nghiệm lại; 3.1 tư vấn khi âm tính; 3.2.1 a (HIV có phản ứng) | 6: 006–011 | Tập huấn, xử lý chất thải: hành chính. 'tiêm phòng vắc xin viêm gan B liều sơ sinh trong 24 giờ … 3 liều' (3.1): trùng 043. 'Tiếp tục quản lý thai sản': chung. Nơi xét nghiệm khẳng định (cơ sở được công nhận): hành chính. |
| 6 (4) | 3.2.1 b (HIV khẳng định dương tính); 3.2.2 (HBsAg dương tính); 3.2.3 (giang mai, đầu) | 8: 012–019 | Tư vấn điều trị ARV sớm, phác đồ cho con, nuôi dưỡng; giải thích nguy cơ; tư vấn biện pháp dự phòng: tư vấn, không giá trị. 'không điều trị ARV' (cùng vế với 012). Tư vấn vắc xin + HBIG trong vòng 24 giờ: trùng 044/047. Chú thích 3: dẫn chiếu 5968/2021. |
| 7 (5) | 3.2.3 (tiếp); 4.1.1 can thiệp cho mẹ (HIV); 4.1.2 a ARV dự phòng cho con | 5: 020–024 | Giải thích nguy cơ thai nhi; khai thác tiền sử; tư vấn phác đồ: tư vấn/mô tả. Bạn tình/chồng (giang mai): câu không nêu tên bệnh → mẩu lấy ở tr.18 (138). Lưu ý phụ nữ đang ARV muốn có thai: dẫn chiếu hướng dẫn HIV. 'Sử dụng phác đồ … theo kết quả đánh giá nguy cơ': chung. '2 thuốc ARV' → bỏ qua (unit_gap). |
| 8 (6) | 4.1.2 b nuôi dưỡng, c theo dõi trẻ (HIV); 4.2.1 can thiệp cho mẹ, a chỉ định (HBV) | 10: 025–034 | 'Tư vấn nuôi dưỡng trẻ … trước khi sinh và ngay sau sinh': thời điểm dịch vụ tư vấn. Hướng dẫn pha sữa: không giá trị. 'Chuyển gửi cặp mẹ con sau sinh sang cơ sở chăm sóc và điều trị HIV': cùng giá trị 029. HBsAg dương tính 'cần được tư vấn, khám, xét nghiệm và điều trị dự phòng': chung (tiêu chí cụ thể ở 033/034/035). |
| 9 (7) | a chỉ định (tiếp); b phác đồ và thời gian (HBV); Lưu ý entecavir; 4.2.2 a, b can thiệp cho trẻ | 15: 035–049 | 'Tiêu chuẩn điều trị lâu dài: Xem Sơ đồ 2': dẫn chiếu. 'Việc ngừng thuốc cần có chỉ định của bác sĩ': không giá trị. Bỏ qua 4: thuốc 'Tenofovir' ×2 (other: tên lớp, không nêu TDF/TAF), '3 liều vắc xin tiếp theo' ×2 (unit_gap). |
| 10 (8) | 4.2.2 c, d (HBV); 4.3.1 can thiệp cho mẹ (giang mai), a giang mai sớm | 22: 050–071 | 'Đánh giá giai đoạn bệnh để quyết định liều điều trị': chung. |
| 11 (9) | b giang mai muộn/không rõ thời gian; Lưu ý; 4.3.2 a theo dõi trẻ | 25: 072–096 | Mốc 'từ 2 năm trở lên' là chiều ngược cùng mốc của 057 (dưới 2 năm). 'Kháng thể thụ động từ mẹ có thể tồn tại tới 18 tháng': mô tả. Bỏ qua 2: tần suất procaine 'mỗi lần/ngày' (other), lịch tái khám tuần 6, 10, 14 và 9 tháng (unit_gap). |
| 12 (10) | 4.3.2 b chẩn đoán, c điều trị, d nuôi dưỡng, e theo dõi; 6. ghi chép báo cáo (đầu) | 11: 097–107 | Biểu hiện lâm sàng giang mai bẩm sinh: mô tả. 'Trẻ … được nuôi dưỡng và chăm sóc như bình thường': không nêu giá trị cụ thể. e) theo dõi, đưa trẻ đến cơ sở y tế khi có triệu chứng: chung. Mục 6 (ghi chép): hành chính. |
| 13 (11) | Ghi chép báo cáo (hạn báo cáo quý trước ngày 15; trước 20/11 hằng năm); III.1–3 trách nhiệm | 0 | hành chính (báo cáo, phân công trách nhiệm) |
| 14 (12) | III.3–5 trách nhiệm (CDC tỉnh, cơ sở sản phụ khoa, cơ sở xét nghiệm/điều trị) | 0 | Phân công trách nhiệm. Câu 'tiêm phòng vắc xin viêm gan B liều sơ sinh cho tất cả các trẻ trong vòng 24 giờ … tiêm huyết thanh kháng viêm gan B trong vòng 24 giờ …': trùng 003 và 047. Cơ sở bệnh truyền nhiễm/bệnh về gan nhận phụ nữ mang thai nhiễm HBV: ghi ở `extraction.ambiguity` của 031. |
| 15 (13) | III.5–6 trách nhiệm (cơ sở da liễu/STI, nhi khoa, chuyên khoa, trạm y tế) | 0 | Phân công trách nhiệm. Cơ sở da liễu/STI điều trị phụ nữ mang thai mắc giang mai và cơ sở nhi khoa theo dõi trẻ mắc HIV/HBV/giang mai: ghi ở `extraction.ambiguity` của 056 và 053. |
| 16 (14) | Phụ lục 1 – Sơ đồ 1 (HIV) | 16: 108–123 | Nhánh chuyển dạ (ARV cho mẹ và con, dừng ARV nếu khẳng định âm tính): trùng 021–024. Hộp 'Lưu ý' nguy cơ cao: trùng 012–014. 'Chẩn đoán khi mang thai và chưa điều trị ARV: chuyển tới cơ sở điều trị ARV': trùng 015. Theo dõi trẻ (dẫn chiếu Sơ đồ 4), tư vấn tuân thủ, tư vấn nuôi dưỡng: không giá trị. |
| 17 (15) | Phụ lục 1 – Sơ đồ 2 (HBV) | 13: 124–136 | XN HBV DNA hoặc HBeAg: trùng 017. Ngưỡng ≥200.000 / HBeAg dương tính / thai kỳ thứ 2 / dự phòng cho tất cả khi không xét nghiệm được: trùng 033–035, 037. Nhánh '<200.000 IU/mL': chiều ngược cùng mốc của 033. 'Tiêu chuẩn lâm sàng xơ gan': không giá trị. Vắc xin + HBIG trong vòng 24 giờ: trùng 044/047. Bỏ qua 1: tiêu chuẩn 4 (other: span > 600). |
| 18 (16) | Phụ lục 1 – Sơ đồ 3 (giang mai) | 6: 137–142 | Điều trị theo RDT/RPR, benzathine 1 liều / liều 2–3 cách 1 tuần, procaine 10/20 ngày, erythromycin → điều trị trẻ, không dùng doxycycline: trùng tr.10–11. Tái khám tuần 6, 10, 14 và 9 tháng: trùng dòng bỏ qua tr.11. 'Mẹ điều trị sớm (> 4 tuần)': chiều ngược của 140. 'Có triệu chứng lâm sàng của giang mai bẩm sinh → ĐIỀU TRỊ': gần trùng 100. Liều, thời gian thuốc của trẻ: trùng 104–107. Khám trẻ, hỏi tiền sử mẹ: trùng 097. Chú thích VDRL thay RPR: cùng giá trị 055. Bỏ qua 2: hộp 'ÂM TÍNH' (image_only), ceftriaxone không phân giai đoạn (ambiguous_scope). |
| 19 (17) | Phụ lục 1 – Sơ đồ 4 (xét nghiệm HIV cho trẻ phơi nhiễm) | 8: 143–150 | 'PHƠI NHIỄM HIV KHI MỚI SINH 0-2 ngày tuổi': trùng 026. 'Không thể nhiễm HIV trừ khi vẫn cho con bú', hộp ghi chú nguy cơ khi bú mẹ: diễn giải/mô tả. Theo dõi lâm sàng thường xuyên: không giá trị. Bỏ qua 1: 'trẻ18 tháng tuổi' (other: lớp chữ dính). |
| 20 (18) | Phụ lục 2 – chỉ số theo dõi, đánh giá | 0 | chỉ số chương trình (không phải khuyến cáo) |
| 21 (19) | Phụ lục 3 – mẫu báo cáo | 0 | biểu mẫu |
| 22 (20) | Phụ lục 3 (tiếp) | 0 | biểu mẫu ('trẻ trên 18 tháng … huyết thanh': tên chỉ số) |
| 23 (21) | Phụ lục 4 – phiếu theo dõi cặp mẹ con (HIV) | 0 | biểu mẫu (cột 'XN NAT (<18 tháng tuổi)', 'KHÁNG THỂ (≥18 tháng tuổi)', 'trước 72h hay sau 72h': hướng dẫn ghi phiếu) |
| 24 (22) | Phụ lục 4 – phiếu theo dõi (HBV) | 0 | biểu mẫu (cột 'Trong vòng 24h sau sinh', '2/3/4 tháng tuổi') |
| 25 (23) | Phụ lục 4 – phiếu theo dõi (giang mai) | 0 | biểu mẫu |
| 26 (24) | Trang trắng (chỉ số trang) | 0 | trang trắng |

Không có khuyến cáo vắt trang: các câu ở cuối mỗi trang chuyên môn kết thúc trọn trên trang (tr.4/5, 5/6, 6/7, 7/8,
8/9, 9/10, 10/11, 11/12 đều bắt đầu gạch đầu dòng hoặc đề mục mới), không có dòng `span_across_pages`.

## 2. Phân bố

| slot_type × value_kind | Số mẩu |
|---|---|
| procedure × cat | 59 |
| duration × num | 24 |
| duration × cat | 4 |
| schedule × num | 13 |
| schedule × cat | 7 |
| schedule × schedule | 1 |
| first_line × drugs | 15 |
| first_line × cat | 2 |
| dose × num | 10 |
| classification × num | 8 |
| classification × cat | 1 |
| threshold × num | 6 |
| **Tổng** | **150** |

Theo `disease`: giang mai 60, HIV 42, viêm gan B 41, chung ba bệnh 6, HIV + giang mai 1.

Bỏ qua (11): other 5, unit_gap 4, image_only 1, ambiguous_scope 1.

## 3. Ghi chú cho bước kiểm ngữ cảnh

- **Mâu thuẫn nội bộ (`extraction.internal_conflict`)**:
  - Mốc 'điều trị muộn' của mẹ mắc giang mai: tr.11 'dưới 30 ngày trước khi sinh' (095), tr.12 'trong vòng 30 ngày'
    (102), Sơ đồ 3 tr.18 '≤4 tuần' (140). 102 và 140 cùng quần thể (chỉ định điều trị trẻ), khác giá trị.
  - Xét nghiệm lại: tr.5 chỉ xét nghiệm lại khi âm tính và nghi ngờ nguy cơ cao (007), Sơ đồ 1 tr.16 ghi xét nghiệm lại
    HIV ở lần khám thai 3 tháng cuối cho mọi kết quả không phản ứng (108, gắn `ambiguity`).
- **Phạm vi mơ hồ (`extraction.ambiguity`)**: 008 (mốc '3 tháng trước khi sinh'), 038 (mốc kết thúc thay thế 'sau khi
  trẻ hoàn thành các liều vắc xin', không có số), 054 (cơ sở chỉ có test nhanh — chọn quần thể hẹp nhất), 125 (hộp 'HBV DNA
  <200.000 hoặc HBeAg âm tính' — chọn 'chỉ có kết quả HBeAg'), 081–084 (giai đoạn giang mai muộn ở đề mục ngoài span vì
  span > 600), 146 (mốc 18 tháng cùng câu không đọc được), 031/053/056 (mục III trách nhiệm nêu thêm nơi điều trị).
- **Văn bản chỉ ghi 'Tenofovir'** (tr.9, tr.17), không nêu TDF/TAF: liều (036), thời điểm (037), thời gian (038) đã lấy;
  mẩu thuốc chờ quyết định của người điều phối (2 dòng bỏ qua). Bản 1740/2026 (Phụ lục 6) ghi 'từ tuần thai thứ 14' và
  TDF hoặc TAF — chồng lấn để DR8 xử lý theo họ bệnh (giao thức §5.10).
- Quần thể gộp trong một câu (mẹ không điều trị / điều trị không đầy đủ / muộn / phác đồ không có penicillin — 092–094,
  101) giữ một mẩu cho mỗi câu vì cùng giá trị; các thuộc tính liệt kê đủ trong `required_terms`.
- Mẩu cat dùng nhãn tự định nghĩa theo nhóm: chỉ định (indicated/not_indicated), nơi điều trị/chuyển gửi (hiv_clinic,
  obstetric, infectious_disease, liver_clinic, dermatology, pediatrics), thời điểm thai kỳ (trimester_1/2/3, at_delivery,
  tuần thai riêng: week_14, week_24_28, week_28, week_28_32 — không quy đổi tuần sang tam cá nguyệt), nuôi dưỡng
  (breastfeeding, pasteurized_breast_milk, formula), thời điểm ARV (asap/after_confirmation…), xét nghiệm (hbv_dna,
  hbeag, alt, hbsag, naat, rapid_test, lab_immunoassay, dual_test), giang mai (on_rdt/rdt_and_nontreponemal, early/late,
  single_dose, monthly, outpatient/inpatient).
