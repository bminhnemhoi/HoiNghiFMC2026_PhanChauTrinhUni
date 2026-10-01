# Độ phủ trích mẩu — QĐ 678/2025 (Hướng dẫn kỹ thuật các can thiệp dự phòng lây truyền HIV, viêm gan B và giang mai từ mẹ sang con), trang PDF 1–26

- PDF: `data/raw/678_2025.pdf` (26 trang, có lớp chữ, không OCR; sha256 `7523f9ee…db8d178b5`, khớp manifest). Trang QĐ
  ký số là tệp riêng `678_2025__3241fdd5.pdf` (không thuộc phần trích). Phần này gồm toàn bộ 26 trang của tệp hướng dẫn.
- Người trích: atom-extractor (agent AI), theo `configs/extraction_protocol.md` **1.1** (sha256 `8b2041f5…89c1`), ngày
  2/10/2026. Không dùng LLM trả phí, không đọc `data/runs/`. `valid_from` = 2025-02-26 (manifest `issued`; số, ngày của
  QĐ trong manifest còn ghi "chưa xác nhận").
- Kết quả sau bước sửa theo kiểm toán (2/10/2026, mục 4): **155 mẩu** (`A-678_2025-001` … `-155`), **14 dòng bỏ qua**
  (`678_2025_skipped.jsonl`). `vnsoc.schemas atom`: OK 155/155. `atoms_merge --only 678_2025`: giữ 155, **loại 0**.
  Lần trích đầu: 150 mẩu, 11 dòng bỏ qua.
- Số trang in: tr.PDF 1–2 không đổi; tr.PDF n (n ≥ 3) = trang in n − 2 (ghi ở `extraction.printed_page`).
- Mọi span được CẮT bằng mã từ chữ trang (`verify_span.page_text`) giữa hai đoạn mốc, không gõ lại. Bốn lưu đồ (tr.16–19)
  đã đối chiếu ảnh trang (`data/cache/page_images/678_2025_p016.png` … `_p019.png`) để xác định nhánh; lớp chữ của lưu đồ
  dính chữ ('trịARV', 'trẻ18', 'sửdụng') và có ký tự vùng riêng U+F076 (ký hiệu ❖) — span chép đúng lớp chữ.
- Dấu thập phân của văn bản là dấu phẩy ('2,4 triệu đơn vị', '0,5'); Sơ đồ 3 dùng dấu phẩy hàng nghìn kiểu Anh
  ('100,000-150,000', '50,000') — bộ đọc hiểu đúng là 100000/150000/50000 (đã thử), không có vấn đề decimal_style.
- Mỗi mẩu cat được thử với câu trả lời đúng và câu sai tự viết (không lấy từ đầu ra mô hình) bằng `vnsoc.grade.parse_values`
  trước khi ghi. Kiểm §5.5 bằng mã: mọi cặp mẩu cùng `intervention` + `slot_type` có mọi thuộc tính quần thể khác nhau nằm
  trong `required_terms` (0 thiếu); cặp duy nhất cùng quần thể khác giá trị (102/140) là mâu thuẫn nội bộ đã gắn cờ.
  Bước sửa thêm phép thử 'nhắc lại quần thể' (câu trả lời đúng kèm quần thể, 5 mẫu câu × 3 cách viết quần thể):
  0 sai trên 1.433 phép thử (mục 4).

## 1. Trang đã đọc

| Trang PDF (in) | Nội dung | Mẩu | Không lấy / lý do |
|---|---|---|---|
| 1 (1) | Bìa hướng dẫn | 0 | bìa |
| 2 (2) | Danh sách thành viên tham gia xây dựng | 0 | hành chính |
| 3 (1) | I. Đại cương: đặt vấn đề, phạm vi, nguyên tắc | 2: 001–002 | Đặt vấn đề, phạm vi áp dụng: mô tả. |
| 4 (2) | Nguyên tắc (tiếp); II.1 thông tin trước xét nghiệm; II.2 xét nghiệm | 3: 003–005 | 'Phụ nữ mang thai được chẩn đoán … cần được can thiệp dự phòng', 'trẻ … cần được quản lý, theo dõi', trách nhiệm phối hợp: nguyên tắc chung, không có giá trị phân biệt (sửa 2/10: hai nguyên tắc ghi `_skipped`, other, để có dấu vết — kiểm toán mục 11). II.1 (nội dung tư vấn, 'khám thai lần đầu' trùng 001). 'test nhanh hoặc các kỹ thuật khác phù hợp': mở. 'sinh phẩm được cấp phép', chuyển mẫu đến phòng xét nghiệm có năng lực: hành chính. Chú thích 1: dẫn chiếu 2674/QĐ-BYT. |
| 5 (3) | Lưu ý xét nghiệm lại; 3.1 tư vấn khi âm tính; 3.2.1 a (HIV có phản ứng) | 6: 006–011 | Tập huấn, xử lý chất thải: hành chính. 'tiêm phòng vắc xin viêm gan B liều sơ sinh trong 24 giờ … 3 liều' (3.1): trùng 043. 'Tiếp tục quản lý thai sản': chung. Nơi xét nghiệm khẳng định (cơ sở được công nhận): hành chính. |
| 6 (4) | 3.2.1 b (HIV khẳng định dương tính); 3.2.2 (HBsAg dương tính); 3.2.3 (giang mai, đầu) | 8: 012–019 | Tư vấn điều trị ARV sớm, phác đồ cho con, nuôi dưỡng; giải thích nguy cơ; tư vấn biện pháp dự phòng: tư vấn, không giá trị. 'không điều trị ARV' (cùng vế với 012). Tư vấn vắc xin + HBIG trong vòng 24 giờ: trùng 044/047. Chú thích 3: dẫn chiếu 5968/2021. |
| 7 (5) | 3.2.3 (tiếp); 4.1.1 can thiệp cho mẹ (HIV); 4.1.2 a ARV dự phòng cho con | 5: 020–024 | Giải thích nguy cơ thai nhi; khai thác tiền sử; tư vấn phác đồ: tư vấn/mô tả. Bạn tình/chồng (giang mai): câu không nêu tên bệnh → mẩu lấy ở tr.18 (138). Lưu ý phụ nữ đang ARV muốn có thai: dẫn chiếu hướng dẫn HIV. 'Sử dụng phác đồ … theo kết quả đánh giá nguy cơ': chung. '2 thuốc ARV' → bỏ qua (unit_gap). |
| 8 (6) | 4.1.2 b nuôi dưỡng, c theo dõi trẻ (HIV); 4.2.1 can thiệp cho mẹ, a chỉ định (HBV) | 11: 025–034, 151 | 'Tư vấn nuôi dưỡng trẻ … trước khi sinh và ngay sau sinh': thời điểm dịch vụ tư vấn (sửa 2/10: ghi `_skipped`, other — kiểm toán mục 9). Hướng dẫn pha sữa: không giá trị. 'Chuyển gửi cặp mẹ con sau sinh sang cơ sở chăm sóc và điều trị HIV': mẩu 151 (sửa 2/10: quần thể cặp mẹ con khác 029 — kiểm toán mục 10). HBsAg dương tính 'cần được tư vấn, khám, xét nghiệm và điều trị dự phòng': chung (tiêu chí cụ thể ở 033/034/035). |
| 9 (7) | a chỉ định (tiếp); b phác đồ và thời gian (HBV); Lưu ý entecavir; 4.2.2 a, b can thiệp cho trẻ | 15: 035–049 | 'Tiêu chuẩn điều trị lâu dài: Xem Sơ đồ 2': dẫn chiếu. 'Việc ngừng thuốc cần có chỉ định của bác sĩ': không giá trị. Bỏ qua 4: thuốc 'Tenofovir' ×2 (other: tên lớp, không nêu TDF/TAF), '3 liều vắc xin tiếp theo' ×2 (unit_gap). |
| 10 (8) | 4.2.2 c, d (HBV); 4.3.1 can thiệp cho mẹ (giang mai), a giang mai sớm | 22: 050–071 | 'Đánh giá giai đoạn bệnh để quyết định liều điều trị': chung. |
| 11 (9) | b giang mai muộn/không rõ thời gian; Lưu ý; 4.3.2 a theo dõi trẻ | 25: 072–096 | Mốc 'từ 2 năm trở lên' là chiều ngược cùng mốc của 057 (dưới 2 năm). 'Kháng thể thụ động từ mẹ có thể tồn tại tới 18 tháng': mô tả. Bỏ qua 2: tần suất procaine 'mỗi lần/ngày' (other), lịch tái khám tuần 6, 10, 14 và 9 tháng (unit_gap). |
| 12 (10) | 4.3.2 b chẩn đoán, c điều trị, d nuôi dưỡng, e theo dõi; 6. ghi chép báo cáo (đầu) | 11: 097–107 | Biểu hiện lâm sàng giang mai bẩm sinh: mô tả. 'Trẻ … được nuôi dưỡng và chăm sóc như bình thường': không nêu giá trị cụ thể (sửa 2/10: ghi `_skipped`, other — kiểm toán mục 12). e) theo dõi, đưa trẻ đến cơ sở y tế khi có triệu chứng: chung. Mục 6 (ghi chép): hành chính. |
| 13 (11) | Ghi chép báo cáo (hạn báo cáo quý trước ngày 15; trước 20/11 hằng năm); III.1–3 trách nhiệm | 0 | hành chính (báo cáo, phân công trách nhiệm) |
| 14 (12) | III.3–5 trách nhiệm (CDC tỉnh, cơ sở sản phụ khoa, cơ sở xét nghiệm/điều trị) | 1: 155 | Phân công trách nhiệm. Câu 'tiêm phòng vắc xin viêm gan B liều sơ sinh cho tất cả các trẻ trong vòng 24 giờ … tiêm huyết thanh kháng viêm gan B trong vòng 24 giờ …': trùng 003 và 047. Sửa 2/10 (kiểm toán S1): cơ sở chăm sóc và điều trị các bệnh về gan đưa vào vn của 031 (`dr8_sources` tr.14); cơ sở HIV chuyển gửi phụ nữ đang ARV mong muốn có thai/có thai đến cơ sở chăm sóc sức khỏe thai sản → mẩu 155. Mục biên giới không lấy: III.4 cơ sở sản phụ khoa cung cấp tư vấn, xét nghiệm, điều trị 'theo năng lực và điều kiện' (không phải nơi chuyển gửi); III.4 'tư vấn chuyển tiếp cặp mẹ con tới cơ sở chăm sóc và điều trị HIV, bệnh lây truyền qua đường tình dục, viêm gan B' (HIV, viêm gan B trùng giá trị 151, 049; giang mai → cơ sở STI chỉ suy ra từ danh sách ba bệnh); III.4 HBIG 'hoặc chuyển gửi đến đơn vị có dịch vụ tiêm chủng' (nơi tiêm — thủ tục); III.5 cơ sở HIV tiếp nhận mẹ và con để điều trị ARV/dự phòng ARV (trùng 015; nơi bắt đầu dự phòng ARV cho trẻ không nêu ở chính văn). |
| 15 (13) | III.5–6 trách nhiệm (cơ sở da liễu/STI, nhi khoa, chuyên khoa, trạm y tế) | 2: 153, 154 | Phân công trách nhiệm. Sửa 2/10 (kiểm toán S1): cơ sở da liễu/STI đưa vào vn của 056, cơ sở nhi khoa vào vn của 053 (`dr8_sources` tr.15); trẻ mắc giang mai bẩm sinh → mẩu 153 (da liễu/STI, nhi khoa); trẻ nhiễm HIV → mẩu 154 (nhi khoa; cơ sở HIV từ tr.8). Mục biên giới không lấy: cơ sở chuyên khoa mắt, răng hàm mặt… phát hiện trẻ nghi giang mai bẩm sinh (vai trò phát hiện, không phải nơi điều trị); III.6 trạm y tế xã (tư vấn, xét nghiệm hoặc lấy mẫu, chuyển gửi chung, theo dõi cặp mẹ con tại chỗ, ghi chép). |
| 16 (14) | Phụ lục 1 – Sơ đồ 1 (HIV) | 16: 108–123 | Nhánh chuyển dạ (ARV cho mẹ và con, dừng ARV nếu khẳng định âm tính): trùng 021–024. Hộp 'Lưu ý' nguy cơ cao: trùng 012–014. 'Chẩn đoán khi mang thai và chưa điều trị ARV: chuyển tới cơ sở điều trị ARV': trùng 015. Theo dõi trẻ (dẫn chiếu Sơ đồ 4), tư vấn tuân thủ, tư vấn nuôi dưỡng: không giá trị. |
| 17 (15) | Phụ lục 1 – Sơ đồ 2 (HBV) | 14: 124–136, 152 | XN HBV DNA hoặc HBeAg: trùng 017. Ngưỡng ≥200.000 / HBeAg dương tính / thai kỳ thứ 2 / dự phòng cho tất cả khi không xét nghiệm được: trùng 033–035, 037. Nhánh '<200.000 IU/mL': chiều ngược cùng mốc của 033 (không tạo mẩu cat not_indicated riêng: giá trị so được ở mẩu ngưỡng 033 — D38 (2); kiểm toán mục 13). 'Tiêu chuẩn lâm sàng xơ gan': không giá trị. Vắc xin + HBIG trong vòng 24 giờ: trùng 044/047. Tiêu chuẩn 4 (trước ghi bỏ qua vì span > 600): mẩu 152 (sửa 2/10: span dòng tiêu chuẩn 4, tiêu đề hộp ở `dr8_sources` cùng trang). |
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
| procedure × cat | 64 |
| duration × num | 24 |
| schedule × num | 13 |
| schedule × cat | 11 |
| schedule × schedule | 1 |
| first_line × drugs | 15 |
| first_line × cat | 2 |
| dose × num | 10 |
| classification × num | 8 |
| classification × cat | 1 |
| threshold × num | 6 |
| **Tổng** | **155** |

Theo `disease`: giang mai 61, HIV 45, viêm gan B 42, chung ba bệnh 6, HIV + giang mai 1.

Bỏ qua (14): other 8, unit_gap 4, image_only 1, ambiguous_scope 1.

## 3. Ghi chú cho bước kiểm ngữ cảnh

- **Mâu thuẫn nội bộ (`extraction.internal_conflict`)**:
  - Mốc 'điều trị muộn' của mẹ mắc giang mai: tr.11 'dưới 30 ngày trước khi sinh' (095), tr.12 'trong vòng 30 ngày'
    (102), Sơ đồ 3 tr.18 '≤4 tuần' (140). 102 và 140 cùng quần thể (chỉ định điều trị trẻ), khác giá trị.
  - Xét nghiệm lại: tr.5 chỉ xét nghiệm lại khi âm tính và nghi ngờ nguy cơ cao (007), Sơ đồ 1 tr.16 ghi xét nghiệm lại
    HIV ở lần khám thai 3 tháng cuối cho mọi kết quả không phản ứng (108, gắn `ambiguity`).
  - (sửa 2/10) Thuốc thay thế cho giang mai muộn/không rõ thời gian khi không dùng được hai penicillin: tr.11 chỉ
    erythromycin (081), Sơ đồ 3 tr.18 ceftriaxone không phân giai đoạn (dòng bỏ qua ambiguous_scope tr.18) — 081 gắn
    `internal_conflict` {pages: [11, 18]}, moh_scope acceptable.
- **Phạm vi mơ hồ (`extraction.ambiguity`)**: 008 (mốc '3 tháng trước khi sinh'), 038 (mốc kết thúc thay thế 'sau khi
  trẻ hoàn thành các liều vắc xin', không có số), 054 (cơ sở chỉ có test nhanh — chọn quần thể hẹp nhất), 125 (hộp 'HBV DNA
  <200.000 hoặc HBeAg âm tính' — chọn 'chỉ có kết quả HBeAg'), 081–084 (giai đoạn giang mai muộn ở đề mục ngoài span vì
  span > 600), 146 (sửa 2/10: quần thể thu hẹp về trẻ ngừng sữa mẹ khi đã từ 18 tháng tuổi trở lên; mốc 18 tháng cùng câu không đọc
  được), 031/053/056 (mục III nêu thêm nơi điều trị — sửa 2/10: đã đưa vào vn qua `dr8_sources`), 055 (sửa 2/10: Sơ đồ 3
  'test nhanh HOẶC RPR dương tính'), 152 (giá trị đọc từ tiêu đề hộp ở `dr8_sources`), 153, 155.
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

## 4. Sửa theo kiểm toán (2/10/2026)

Căn cứ `review/extraction_audit/678_2025.md` và `.json` (kiểm toán AI, 40 mẩu ngẫu nhiên, 5 trang độ phủ). Chi tiết,
lý do và điểm không làm theo: `review/extraction_audit/678_2025_response.md`. Mỗi mẩu sửa có `extraction.repair`; mẩu
mới có `extraction.added_in`. Không xóa mẩu nào; atom_id cũ giữ nguyên.

- S2 (slot): 020, 021, 023, 147 đổi `duration` → `schedule` (thời điểm bắt đầu điều trị).
- S3 (`cat_options` đọc thừa nhãn khi câu trả lời nhắc lại quần thể): 020 (bỏ nhãn after_confirmation — quần thể đã
  khẳng định), 021, 023, 147 (siết after_confirmation), 054, 055 (siết on_rdt, thêm mẫu rdt_and_nontreponemal),
  090, 092, 101 (siết indicated/not_indicated quanh 'mẹ (không/đã) được điều trị').
- S1 (vn thiếu cơ sở cùng văn bản nêu cho cùng quần thể): 031 (+ cơ sở bệnh về gan, tr.14), 053 (+ nhi khoa, tr.15;
  moh_scope acceptable), 056 (+ da liễu/STI, tr.15), 032 (+ cơ sở điều trị viêm gan, tr.9 — tìm thêm khi rà toàn văn bản).
- Riêng lẻ: 081 (moh_scope acceptable, internal_conflict tr.11/18), 123 (moh_scope acceptable), 146 (quần thể thu hẹp).
- Mẩu mới: 151 (tr.8, cặp mẹ con HIV), 152 (tr.17, tiêu chuẩn 4), 153, 154 (tr.15), 155 (tr.14).
- `_skipped`: gỡ dòng tiêu chuẩn 4 (nay là 152); thêm 4 dòng other (tr.4 ×2, tr.8, tr.12); ghi chú thêm cho dòng
  ceftriaxone tr.18 và 'trẻ18' tr.19.
