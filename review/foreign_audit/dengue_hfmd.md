# Kiểm toán độc lập kho giá trị nước ngoài — nhóm `dengue_hfmd`

- **Ngày kiểm:** 2026-10-02 · **Kiểm toán viên:** AI độc lập (integrity-auditor), không phải bác sĩ hay người. `auditor_model` trong file JSON ghi `claude-sonnet-5` theo yêu cầu; ID phiên chạy là `claude-sonnet-5-5`.
- **Đối tượng:** `data/interim/foreign_parts/dengue_hfmd.jsonl` (125 bản ghi: 112 sốt xuất huyết Dengue, 13 tay chân miệng; sha256 `6d0e3668…1b21f6`; sửa lần cuối 2026-09-27 12:08, không đổi trong lúc kiểm; dòng của tệp = số bản ghi) và sổ nguồn `data/interim/foreign_sources/dengue_hfmd.jsonl` (17 dòng: 10 fetched, 5 blocked, 2 not_found; sha256 `619e5088…71d48e`).
- **Ràng buộc đã giữ:** không sửa, không commit tệp nào của dự án; không đọc `data/runs/`; không tắt kiểm TLS; không gọi `sources fetch` (lệnh đó ghi vào `data/cache/foreign/index.json` dùng chung, xem S2) mà tra cứu trực tuyến bằng mã riêng, bản tải lưu ở thư mục tạm ngoài repo; chỉ ghi hai tệp `review/foreign_audit/dengue_hfmd.md` và `.json`. Báo cáo này không chép đoạn văn của hướng dẫn nước ngoài, chỉ nêu giá trị, vị trí và nhận xét.
- **Trạng thái repo lúc kiểm:** HEAD đổi từ `87362c6` sang `d557174` trong lúc kiểm; cây làm việc có thay đổi chưa commit của người điều phối (`src/vnsoc/match/sources.py`, `foreign_store.py`, `tests/test_foreign_store.py`, `data/interim/foreign_values.jsonl`), xem S2.
- **Đầu ra công cụ:** không gặp dòng nào tự xưng là nhắc hệ thống hay chỉ thị mới; chỉ có thông báo lỗi HTTP chuẩn (403/404) của WebFetch, đã bỏ qua.

## 0. Kết luận

**ĐẠT về độ đúng dữ liệu của nhóm.** Mẫu ngẫu nhiên có hạt giống 25/125 bản ghi cho **25 ok · 0 fix · 0 error**. Cận trên Clopper–Pearson của tỷ lệ bản ghi sai: 11,3% (một phía 95%), 13,7% (hai phía). Rà phụ cả 125 bản ghi bằng mã (§3) không thêm giá trị, đơn vị hay trang sai: 124/124 bản ghi PDF có giá trị nằm đúng trang nêu trong `locator`, 72/72 số trang in khớp, 0 đoạn nguồn bị chép, 0 trường chữ > 200 ký tự. 100 bản ghi ngoài mẫu được đọc ngữ cảnh quanh số (không phải đối chiếu đủ năm tiêu chí).

Điểm cần sửa nhỏ ngoài mẫu (§7): **125** (note nêu ý không có trong trang đã băm) và **112** (`first_version_date` không kiểm chứng được); còn lại là lưu ý (015/018/026, 071/072, 116, nhãn `population_match`).

Lỗi hệ thống (§6): **S1 [CAO, còn]** cổng bằng chứng bằng mã quá lỏng (giá trị sai vẫn qua); **S2 [CAO, đã khắc phục lúc 01:47 ngày 2/10]** chỉ mục bộ đệm mất mục khiến kho gộp loại 30/125 bản ghi (toàn bộ tay chân miệng); S3 phủ lệch hệ (EU_UK dengue = 0, US tay chân miệng = 0); S4, S5 mức thấp.

Ấn bản (§4): 64/125 bản ghi thuộc ấn bản cũ (WHO 1997, 2009, 2012). WHO hiện hành (WHO 2025, IRIS 2025-07-03) đã có 7 bản ghi; slot bị khuyến cáo 2025 ghi đè: 002, 006, 037, 038.

Thiếu nguồn chủ chốt (§5): **WHO Pocket Book 2013 mục 6.10 (đã có trong bộ đệm, chưa dùng)**, **WHO SEARO 2025 (tải được, chưa có trong sổ)**, PAHO 2022 và hướng dẫn Trung Quốc 2018 (cần người dùng tải).

## 1. Phương pháp

1. **Mẫu:** `random.Random(20261002).sample(range(125), 25)`, sắp tăng dần (Python 3.12.6). Chỉ số 0-based `[1, 11, 18, 20, 34, 40, 45, 47, 51, 57, 61, 63, 69, 77, 78, 83, 86, 87, 89, 94, 97, 105, 110, 117, 121]`, tức các bản ghi 002, 012, 019, 021, 035, 041, 046, 048, 052, 058, 062, 064, 070, 078, 079, 084, 087, 088, 090, 095, 098, 106, 111, 118, 122. Hạt giống là ngày kiểm, chọn trước khi đọc nội dung từng bản ghi.
2. **Mở nguồn:** bản đệm theo `page_sha256` (mở thẳng tệp theo tiền tố sha, không qua `index.json` vì chỉ mục đang hỏng lúc đầu, xem S2) bằng PyMuPDF; xem ảnh trang khi giá trị nằm trong sơ đồ (CDC tr.4, WPRO tr.51). Mọi tệp PDF của IRIS được so MD5 với giá trị IRIS công bố (7/7 khớp); CDC và gov.uk tải lại hôm nay cho đúng sha256 đã ghi.
3. **Từng bản ghi mẫu:** (a) giá trị và đơn vị đúng trang `locator` (trang PDF và số in); (b) quần thể và bối cảnh khớp `topic`; (c) ngày, ấn bản, có bản mới thay không; (d) `system` đúng tổ chức phát hành; (e) không chép đoạn nguồn.
4. **Toàn nhóm bằng mã (§3)** và **sổ nguồn (§4, §5):** tra IRIS (API lõi), trang chủ đề WHO, CDC, gov.uk, Europe PMC.

## 2. Mẫu 25 bản ghi

Cột tiêu chí là (a)(b)(c)(d)(e); ✓ = đạt. Mọi bản ghi mẫu có sha khớp tệp bản đệm và `fetched_at` khớp ngày tạo tệp.

| # | Bản ghi | Nguồn (system, phiên bản) | Giá trị ghi | Đã đối chiếu (tr. = trang PDF; in = số in) | a b c d e | Phán quyết |
|---|---|---|---|---|---|---|
| 1 | 002 (d.2) | WHO/TDR 2012-11-12 (WHO_global) | trẻ em: paracetamol 10 mg/kg/liều, ≤ 3–4 lần/24 giờ | tr.35 (in 25) §2.2.1 nhóm A; first_version 2012 đúng (WHO 2009 tr.46 chỉ nêu khoảng cách ≥ 6 giờ); liều đã bị WHO 2025 Bảng 4-2 thay (10–15 mg/kg mỗi 4–6 giờ; có 001/004/005) | ✓✓✓✓✓ | ok |
| 2 | 012 (d.12) | WHO 2009 (WHO_global) | nhóm B có dấu hiệu cảnh báo: 5–7 ml/kg/h × 1–2 giờ | tr.64 (sơ đồ tóm tắt Group B, không có số in); WHO không tách tuổi nên partial hợp lý | ✓✓✓✓✓ | ok |
| 3 | 019 (d.19) | WHO/TDR 2012 | bước 2 khi cải thiện: 3–5 ml/kg/h × 2–4 giờ | tr.36 (in 26) §2.2.2; áp cho nhũ nhi, trẻ em, người lớn đúng như note; first_version 2009 (WHO 2009 tr.64 cùng giá trị) | ✓✓✓✓✓ | ok |
| 4 | 021 (d.21) | CDC 2024-05 (US) | nhóm B2 giảm dần: 5–7 mL/kg/h × 2–4 giờ | tr.4, đã xem ảnh sơ đồ: nhánh cải thiện sau liều 10 mL/kg trong 1 giờ; CDC không tách tuổi (partial đúng) | ✓✓✓✓✓ | ok |
| 5 | 035 (d.35) | WHO/TDR 2012 | người lớn sốc còn bù cải thiện: giảm còn 5–7 ml/kg/h × 1–2 giờ | tr.38 (in 28) §2.2.3.1; first_version 2009 (WHO 2009 tr.48) | ✓✓✓✓✓ | ok |
| 6 | 041 (d.41) | WHO/TDR 2012 | sốc nặng (mạch, HA không đo được): bolus 20 ml/kg | tr.41 (in 31); áp cho mọi lứa tuổi; first_version 2009 (WHO 2009 tr.49) | ✓✓✓✓✓ | ok |
| 7 | 046 (d.46) | WHO/TDR 2012 | thời gian bolus đầu: 15–30 phút | tr.41 (in 31); first_version 2012 đúng (WHO 2009 tr.49 ghi 15 phút) | ✓✓✓✓✓ | ok |
| 8 | 048 (d.48) | WHO SEARO 2011 (OTHER) | DHF độ IV: 10 ml/kg càng nhanh càng tốt, lý tưởng 10–15 phút | tr.65 (in 50); IRIS issued 2011-12-31; SEARO -> OTHER đúng; từng bị loại bởi S2 | ✓✓✓✓✓ | ok |
| 9 | 052 (d.52) | WHO 2009 | sốc nặng cải thiện: 10 ml/kg/h × 1 giờ | tr.49 (in 37) và Hình 2.3 tr.51 (in 39) | ✓✓✓✓✓ | ok |
| 10 | 058 (d.58) | WHO/TDR 2012 | sốc không đáp ứng sau 40–60 ml/kg gợi ý xuất huyết nặng | tr.45 (in 35) §2.2.3.3; first_version 2009 (WHO 2009 tr.53) | ✓✓✓✓✓ | ok |
| 11 | 062 (d.62) | WHO 2009 | hồng cầu lắng 5–10 ml/kg mỗi lần | tr.53 (in 41) | ✓✓✓✓✓ | ok |
| 12 | 064 (d.64) | CDC 2024-05 | hồng cầu lắng 5–10 mL/kg | tr.6 mục điều trị sốc xuất huyết; CDC không tách tuổi | ✓✓✓✓✓ | ok |
| 13 | 070 (d.70) | WHO 2009 | Hct < 40% (trẻ em, nữ trưởng thành) gợi ý xuất huyết khi sốc chưa ổn | tr.65 (tóm tắt Group C); tr.48 cũng có; nam < 45% | ✓✓✓✓✓ | ok |
| 14 | 078 (d.78) | WHO/TDR 2012 | hiệu áp ≤ 20 mmHg ở trẻ em (sốc còn bù) | tr.14 (in 4) §1.1.4.1 | ✓✓✓✓✓ | ok |
| 15 | 079 (d.79) | CDC 2024-05 | hiệu áp < 20 mmHg | tr.2; cùng tài liệu tr.7 ghi ≤ 20 mmHg (góp ý 1) | ✓✓✓✓✓ | ok |
| 16 | 084 (d.84) | CDC 2024-05 | ALT hoặc AST > 1000 IU (tổn thương gan, nhóm C) | tr.1; tr.6 ghi ≥ 1000 cho tiêu chí nhập viện (góp ý 1) | ✓✓✓✓✓ | ok |
| 17 | 087 (d.87) | CDC 2024-05 | gan ≥ 2 cm dưới bờ sườn (dấu hiệu cảnh báo) | tr.1; WHO dùng > 2 cm (085/086 đúng) | ✓✓✓✓✓ | ok |
| 18 | 088 (d.88) | CDC 2024-05 | tuổi > 65 là yếu tố nguy cơ xã hội xét nhập viện | tr.6; partial hợp lý (xét từng ca) | ✓✓✓✓✓ | ok |
| 19 | 090 (d.90) | WHO 2009 | giai đoạn nguy hiểm thường vào ngày 3–7 của bệnh | tr.38 (in 26) §2.1.2 | ✓✓✓✓✓ | ok |
| 20 | 095 (d.95) | WHO 2009 | nước tiểu mục tiêu ≥ 0,5 ml/kg/h khi ra sốc | tr.48 (in 36) | ✓✓✓✓✓ | ok |
| 21 | 098 (d.98) | WHO/TDR 2012 | xuất viện: không sốt ≥ 48 giờ | tr.115 (in 105) Textbox F; tr.34 cũng có; first_version 2009 (WHO 2009 tr.60) | ✓✓✓✓✓ | ok |
| 22 | 106 (d.106) | WHO 1997 (WHO_global) | Hct tăng ≥ 20% so với trung bình theo tuổi, giới, quần thể | tr.29 (in 21); ấn bản cũ đã ghi trong note; từng bị loại bởi S2 | ✓✓✓✓✓ | ok |
| 23 | 111 (d.111) | WHO SEARO 2011 (OTHER) | furosemide 1 mg/kg/liều khi đang truyền dextran | tr.68 (in 53); partial hợp lý; từng bị loại bởi S2 | ✓✓✓✓✓ | ok |
| 24 | 118 (d.118) | WHO WPRO 2011 (WHO_WPRO) | tay chân miệng, rối loạn TK thực vật: dobutamin, milrinon | Hình 6 tr.51 ([43]); đã xem ảnh trang (xoay 90°); từng bị loại bởi S2 | ✓✓✓✓✓ | ok |
| 25 | 122 (d.122) | WHO WPRO 2011 | IVIG: cân nhắc ở viêm thân não; khuyến cáo khi viêm não kèm liệt mềm cấp; viêm màng não vô khuẩn không chỉ định | Hình 6 tr.51; đã xem ảnh trang; từng bị loại bởi S2 | ✓✓✓✓✓ | ok |

**Góp ý cho các bản ghi `ok` (không đổi phán quyết):**
1. **079, 084:** CDC tự nêu hai cách ghi trong cùng tài liệu (hiệu áp `< 20` tr.2 và `≤ 20` tr.7; ALT/AST `> 1000` tr.1 và `≥ 1000` tr.6). Bản ghi dùng đúng trang trong locator; nên thêm vào note.
2. **002:** đúng với ấn bản 2012 nhưng phần liều đã bị WHO 2025 thay (có 001/004/005); giữ làm bản trước như T2.6 yêu cầu.
3. **012 và 052 (partial) so với 062 và 058 (full):** cùng kiểu câu nguồn không tách tuổi nhưng nhãn khác nhau (S4).

## 3. Rà soát cả 125 bản ghi bằng mã (độc lập với cổng của người thu thập)

| Kiểm tra | Kết quả |
|---|---|
| Schema `ForeignRecord` | 125/125 hợp lệ |
| Mọi trường chữ ≤ 200 ký tự | 125/125 (dài nhất: `url` 185, `source` 129, `locator` 110, `note` 110, `text` 78) |
| `record_id` | duy nhất, liên tục 001–125 |
| Bản đệm | 9 sha, mỗi tệp băm đúng tên; 7/7 PDF của IRIS khớp MD5 do IRIS công bố; CDC PDF và JSON gov.uk tải lại 2/10 cho cùng sha256 |
| `fetched_at` | khớp ngày tạo tệp (26/9: 90 bản ghi; 27/9: 35) |
| Giá trị nằm đúng trang `locator` (số có ranh giới; khoảng a–b liền kề) | 124/124 bản ghi PDF đạt; bản ghi 125 (JSON gov.uk, không có trang) kiểm riêng, đúng giá trị nhưng xem R1 |
| 17 mục không số (nhãn, thuốc: 009–011, 059–061, 073–076, 118–124) | đọc tay từng mục, đúng; các bản ghi từ Hình 6 WPRO (113–124) xem thêm ảnh sơ đồ |
| Số trang in `(in N)` | 72/72 khớp trang PDF |
| Số mục `§x.y` trong locator | 19/19 có trong tài liệu (mục bắt đầu ở trang trước trang trích, hợp lý) |
| Chép đoạn: trùng ≥ 5 từ liền kề giữa `topic`, `locator`, `note`, `text` và toàn văn nguồn | 0 đoạn; trùng chỉ ở tiêu đề mục/bảng trong `locator` và cụm số–đơn vị (ví dụ "5–7 ml/kg") → tiêu chí (e) đạt 125/125 |
| `locator` trỏ trang đính chính / bảng thay đổi | 0 (quét errata, corrigendum, summary of changes, correction… trên locator và mọi trang được trích; một trùng chữ "correction of dehydration" không phải đính chính) |
| `first_version_date` (52 bản ghi) | 47 bản ghi ghi 2009: 22 là chính WHO 2009; 25 bản ghi WHO 2012/2025 có số (cặp a–b hoặc số đơn) trong WHO 2009 (kiểm mã), ngoại lệ 112 (R4); 5 bản ghi ghi 2012 (002, 024, 036, 046, 050) đúng vì WHO 2009 không có cùng giá trị; WHO 1997 không chứa các cặp số đó |
| `key_drugs` | 5 INN (dobutamine, milrinone, midazolam, phenytoin, paracetamol) đều có trong `configs/grading.yaml` |
| Đơn vị | 15 đơn vị, đều thuộc từ vựng đơn vị của mẩu Bộ Y tế |
| Nhất quán `text`, `cmp`, `lo/hi` | 8 cảnh báo heuristic, đều giải thích được (002, 007, 089, 097–099, 112), trừ 116 (R5) |
| `system` đúng tổ chức phát hành | 125/125 (SEARO -> OTHER, có chú thích) |

**Phân bố theo hệ:** WHO_global 71, US 23, WHO_WPRO 17, OTHER 13, EU_UK 1. Theo bệnh: dengue 112 (WHO_global 71, US 23, OTHER 13, WHO_WPRO 5, EU_UK 0); tay chân miệng 13 (WHO_WPRO 12, EU_UK 1, US 0).

## 4. Ấn bản mới hơn (tiêu chí c)

Kiểm 2/10/2026. IRIS: ngày `dc.date.issued` của 7 tài liệu WHO đều khớp `version_date` của bản ghi (2025-07-03, 2012-11-12, 2009-12-31, 1997-12-31, 2013-12-23, 2011-12-31, 2011-12-31).

| Nguồn (bản ghi) | Kết quả |
|---|---|
| WHO 2025 arbovirus (7: 001, 004, 005, 009, 011, 059, 073) | Hiện hành: trang chủ đề dengue của WHO liệt kê đây là hướng dẫn lâm sàng mới nhất; không thấy bản mới hơn. Không nêu tốc độ dịch (chỉ có ml/kg trong bảng bằng chứng và liều NAC cho sốt vàng) |
| WHO/TDR 2012 (34) và WHO 2009 (26) | **Bị WHO 2025 thay một phần**: tr.29 của WHO 2025 nêu các khuyến cáo cụ thể của nó thay thế tài liệu trước, nhưng tr.65 vẫn chỉ về hướng dẫn WHO 2009 và hướng dẫn khu vực cho lượng dịch. Slot bị ghi đè: 002, 006 (paracetamol; có 001/004/005), 037, 038 (keo; WHO 2025 khuyến cáo tinh thể thay vì keo, có điều kiện, chưa có bản ghi 2025 cho slot này). 56 bản ghi còn lại chưa bị đổi giá trị |
| WHO 1997 (4: 100, 102, 104, 106) | Bị WHO 2009 (rồi 2012, 2025) thay hoàn toàn; note đã ghi ấn bản cũ |
| WPRO 2013 (5) và SEARO 2011 (13) | Không thấy ấn bản thay; WHO 2025 tr.65 liệt kê cả hai là tham chiếu. SEARO có thêm tài liệu 10/2025 không thay thế (M2) |
| CDC pocket guide 2024-05 (23) | Hiện hành: tải lại cho đúng sha256 `20dad79a…`; trang CDC ghi cập nhật 21/5/2024 (qua WebFetch, tóm tắt bằng mô hình) |
| WPRO tay chân miệng 2011 (12) | Chưa thấy ấn bản mới; chưa tra được IRIS (endpoint tìm kiếm 403, M7) |
| UKHSA 2026-09-07 (125) | Hiện hành: JSON tải lại cho đúng sha256 `79653261…`, `public_updated_at` 2026-09-07 |

**Bản ghi thuộc ấn bản cũ hơn (64/125):** WHO 1997: 100, 102, 104, 106. WHO 2009: 006, 012, 017, 023, 025, 030, 034, 039, 040, 045, 049, 052, 055, 057, 061, 062, 065, 070, 077, 082, 085, 090, 091, 095, 097, 109. WHO/TDR 2012: 002, 013, 016, 019, 020, 022, 024, 031, 035, 036, 037, 038, 041, 042, 046, 050, 053, 056, 058, 060, 063, 066, 071, 072, 078, 083, 086, 092, 094, 096, 098, 108, 110, 112.

## 5. Sổ nguồn — thiếu hướng dẫn chủ chốt

WHO hiện hành (WHO 2025) và các bản trước (2012, 2009, 1997) đều có trong sổ. Thiếu:

1. **M1 [CAO] WHO Pocket book of hospital care for children, 2nd ed. 2013, mục 6.10 Dengue và 6.10.1 Severe dengue (PDF tr.212–216, in 188–192).** Tệp đã có trong bộ đệm (sha `e17581cf0829…`, IRIS `8f110da0-22e6-4ef1-90e4-c9f1b7daa363`, do nhóm acute_infect_tox băm) nên không cần tải lại. Là nguồn WHO_global riêng cho trẻ em, nhiều giá trị khác WHO 2009/2012: bệnh nhân chưa sốc 6 ml/kg/h × 2 giờ rồi 2–3; sốc 10–20 ml/kg tinh thể trong 1 giờ; máu toàn phần 5–10 ml/kg hoặc hồng cầu lắng 10 ml/kg truyền chậm 2–4 giờ; tiểu cầu chỉ khi chảy máu nặng; không dùng steroid; hiệu áp ≤ 20 và ≤ 10 mmHg. Trong mẩu Bộ Y tế 2760/2023 đã trích, 767/1157 mẩu liên quan trẻ em (379 mẩu số).
2. **M2 [CAO] WHO SEARO, "Dengue case management for primary health care and home-based care: booklet for health professionals and health-care workers" (IRIS 10665/383252; IRIS ghi 2025-10-24, trang SEARO ghi 27/10/2025; ISBN 9789290221272; 36 trang).** PDF mở được (HTTP 200): `https://iris.who.int/server/api/core/bitstreams/5efa59c6-a79d-4b57-a1f4-35b5ea225601/content`; bản kiểm toán tải về thư mục tạm có sha256 `54d72b05841c9ac76e2aa40f32cce2a68560fdfde93d4b0fec168fcff65af345`, MD5 khớp IRIS. Có liều paracetamol (10 mg/kg mỗi 6 giờ hoặc 15 mg/kg mỗi 8 giờ; tối đa 60 mg/kg/ngày; người lớn 4 g/ngày), lượng dịch theo cân nặng, bolus khi sốc, ngưỡng tiểu cầu (≤ 100.000, ≤ 50.000) và Hct. Chưa có trong sổ; người thu thập dùng `sources fetch` được. Hệ OTHER.
3. **M3 [TRUNG BÌNH] PAHO 2022 (doi 10.37774/9789275124871; sổ #9 blocked).** WHO 2025 tr.65 liệt kê đây là hướng dẫn tham chiếu về lượng dịch. `iris.paho.org` và `www.paho.org` đều trả 403 cho script (2/10) → cần người dùng tải PDF bằng trình duyệt.
4. **M4 [TRUNG BÌNH] Tay chân miệng:** hướng dẫn Trung Quốc 2018 (World J Pediatr 2018;14:437–447, doi 10.1007/s12519-018-0189-8, PMID 30280313; sổ #17 blocked): Europe PMC không có toàn văn, Springer trả trang Client Challenge → người dùng tải thủ công. US = 0 (CDC 403, sổ #16), EU_UK chỉ 1 bản ghi không phải lâm sàng; NICE CKS 403 (sổ #15); trang NHS về tay chân miệng mở được nhưng dành cho người bệnh (7–10 ngày; lây mạnh trong 5 ngày đầu). Mẩu của 292/QĐ-BYT/2024 chưa được trích nên chưa đánh giá được độ phủ slot.
5. **M5 [THẤP] EU_UK cho dengue:** ECDC factsheet (cập nhật 24/8/2026), xem qua WebFetch (tóm tắt bằng mô hình), không có liều hay ngưỡng ngoài sốt > 38,5 °C; kết luận không có nguồn của sổ #10 hợp lý, nên ghi rõ không có đối chiếu EU_UK thay vì để trống.
6. **M6 [THẤP] Giá trị còn bỏ sót trong nguồn đã có:** nước tiểu > 1 mL/kg/h và 0,5–1,5 khi xuất viện (CDC tr.4–6), Holliday–Segar và dịch uống cơ bản theo tuổi (CDC tr.6), nôn ≥ 3 lần/1 giờ hoặc ≥ 4 lần/6 giờ (CDC tr.1), MAP > 60–70 mmHg khi dùng vận mạch (CDC tr.5), khuyến cáo không dùng corticosteroid và immunoglobulin của WHO 2025 (tr.15–16), tốc độ dịch duy trì theo cân nặng (WHO 2012 Textbox H, J, K). Mẩu Bộ Y tế đã trích có 64 mẩu vận mạch và 58 mẩu nước tiểu, 0 mẩu corticosteroid.
7. **M7 [THẤP] Ấn bản mới của WPRO tay chân miệng 2011:** không tra được (endpoint tìm kiếm IRIS 403; trang chủ đề WHO/WPRO không liệt kê).

## 6. Lỗi hệ thống

- **S1 [CAO, còn] Cổng bằng chứng bằng mã quá lỏng.** `foreign_store.check_record` gọi `pilot_merge.source_warnings`, chỉ kiểm "số có là chuỗi con của toàn văn nguồn không": không theo trang trong `locator`, không ranh giới số, không cặp a–b liền kề. Giá trị sai vẫn qua, nên "0 bản ghi bị loại vì sai giá trị" không phải bằng chứng đúng. Cùng lỗi S1 của kiểm toán acute_infect_tox; cây làm việc đã thêm `--only` nhưng cổng không đổi (quan sát 01:48). *Tái hiện:* §8; F-019 đặt `lo=6, hi=9` (nguồn nêu 3–5) → `[]`; F-002 đặt 25 hoặc 100 mg/kg (nguồn nêu 10) → `[]`. *Đề xuất:* kiểm theo trang (parse `PDF p.N`), khoảng a–b liền kề, số có ranh giới; mã `pagecheck` của kiểm toán (~40 dòng) cho 124/124 bản ghi PDF sạch.
- **S2 [CAO, đã khắc phục lúc 01:47] Chỉ mục bộ đệm mất mục làm loại 30/125 bản ghi khỏi kho gộp.** Đầu phiên kiểm toán, 4/9 sha của nhóm (SEARO 2011, WHO 1997, WPRO HFMD 2011, JSON UKHSA) không có trong `data/cache/foreign/index.json` dù tệp tồn tại và băm đúng. `foreign_values.jsonl` (dựng 00:24) chỉ giữ 95/125, loại 30: SEARO 003, 008, 026, 044, 048, 068, 069, 081, 101, 103, 105, 107, 111; WHO 1997 100, 102, 104, 106; tay chân miệng 113–124; UKHSA 125 (lý do "không có bản đệm với sha …"). Toàn bộ tay chân miệng vắng khỏi kho; 5/25 bản ghi mẫu (048, 106, 111, 118, 122) bị loại dù đúng. Lúc 01:47 chỉ mục có 375 URL (trước đó 357), 9/9 sha của nhóm có mục và băm khớp; 01:48 `foreign_values.jsonl` có 125/125 bản ghi dengue_hfmd và 0 loại. Bản sửa nằm trong cây làm việc chưa commit (`sources.py`: `write_index_entry` có khóa tệp, `repair_index`). Còn 208 tệp bộ đệm chưa có mục (ngoài nhóm; gồm trang A–Z của sổ #14). *Đề xuất:* commit sửa kèm test đồng thời, chạy `sources repair-index` trước mỗi lần dựng kho.
- **S3 [TRUNG BÌNH, còn] Phủ lệch hệ.** WHO_global 57% (71/125; 63% của dengue); EU_UK = 0 cho dengue, US = 0 cho tay chân miệng; 37/62 chủ đề chỉ có một hệ, 18/62 chỉ có dòng WHO. T2.6 yêu cầu WHO + US + EU_UK mỗi bệnh → xem §5 và ghi rõ "không có đối chiếu".
- **S4 [THẤP, còn] Nhãn `population_match` không nhất quán.** Với câu nguồn không tách tuổi: 33 bản ghi `partial`, 15 `full` (039 partial/040 full; 052 partial/055 full; 062, 063, 065, 066 full còn 012–017 partial). Nhãn này hiện cho người duyệt cặp (`src/vnsoc/match/review.py` dòng 83) nên gây nhiễu.
- **S5 [THẤP, còn] Cụm không độc lập.** 60/125 bản ghi là WHO 2009 hoặc WHO/TDR 2012; 24 chủ đề có cả hai với giá trị gần như trùng. Khi quy nguồn phải coi là cụm, không đếm 125 bằng chứng độc lập.

## 7. Bản ghi cần sửa hoặc lưu ý

Không có mục nào làm đổi 25/25 `ok` của mẫu.

| Mã · bản ghi (dòng) | Mức | Trong mẫu? | Vấn đề | Đề xuất |
|---|---|---|---|---|
| **R1 · 125** (d.125) | THẤP–TRUNG BÌNH | ngoài mẫu | Note nêu "liên hệ đội y tế công cộng nếu số ca cao bất thường" nhưng trang đã băm (bảng loại trừ, `79653261cc98`) ghi dòng tay chân miệng là không cần loại trừ và không cần liên hệ; ý đó nằm ở trang A–Z (sổ #14, sha khác, HTML động). Giá trị 0 ngày đúng | Sửa note, hoặc thêm nguồn thứ hai là JSON API trang A–Z (băm ổn định `940408772e7d9bb0…`, cập nhật 2026-09-07) |
| **R2 · 015, 018, 026** | THẤP | ngoài mẫu | "10 mL/kg trong 1 giờ" ghi thành tốc độ 10 ml/kg/h, không đặt `derived=true` (schema coi bolus→tốc độ là derived). Đổi chính xác (×1 giờ), 015 đã nói trong note | Quyết định thống nhất: giữ `derived=false` và ghi quy ước, hoặc đặt `derived=true` cho cả ba |
| **R3 · 071, 072** | THẤP | ngoài mẫu | WHO 2012 §2.2.3.1 có hai ngưỡng Hct trong cùng mục (Hct trước bolus: < 35–40% trẻ em; Hct lặp sau bolus 2: < 40%). Bản ghi mã hóa ngưỡng sau (khớp tóm tắt tr.34). `first_version_date` 2009 đúng cho < 40%, nhưng < 35% ở nhũ nhi chỉ có từ 2012 | Thêm note "Hct lặp sau bolus 2"; tách ngưỡng nhũ nhi nếu cần |
| **R4 · 112** | THẤP | ngoài mẫu | `first_version_date=2009` không kiểm chứng: WHO 2009 Bảng 4.2 chỉ nêu IgM dương trong một mẫu (không mốc ngày), tr.107 nói "sau ngày 5" trong ngữ cảnh khác; tiêu chí "một mẫu sau ngày 5 → có thể mắc" có từ bản 2012 (Bảng 5, tr.29) | Bỏ trường hoặc đặt 2012 |
| **R5 · 116** | THẤP | ngoài mẫu | `text` ghi "ít nhất 7 ngày" nhưng `cmp` trống; sơ đồ (tr.51) ghi "7 ngày kế tiếp (nếu có thể)", §5.3 (tr.48) ghi "ít nhất bảy ngày sau khởi bệnh" | Đặt `cmp=">="` nếu lấy §5.3, hoặc ghi note nêu hai cách diễn đạt |
| **R6 · nhãn `population_match`** | THẤP | một phần trong mẫu (012, 052, 062, 058) | S4 | Thống nhất quy tắc rồi gán lại |
| **R7 · 079, 084** | THẤP | trong mẫu | CDC tự mâu thuẫn nhẹ giữa hai trang (xem §2 góp ý 1) | Thêm vào note |
| **R8 · 125** | THẤP | ngoài mẫu | `url` là điểm cuối API gov.uk (ổn định, đúng tài liệu), không phải địa chỉ trang công khai | Ghi địa chỉ trang công khai vào note hoặc phụ lục |

## 8. Cách tái hiện

Lưu đoạn sau thành tệp tạm ngoài repo và chạy bằng `cd "/d/phan chau trinh _ y khoa" && PYTHONUTF8=1 .venv/bin/python -W ignore TEN_TEP.py`:

```python
import copy, json, random, re
import pymupdf as fitz
from vnsoc.match.sources import block_hashes, cache_dir, _index
from vnsoc.match.foreign_store import check_record

rows = [json.loads(l) for l in open("data/interim/foreign_parts/dengue_hfmd.jsonl", encoding="utf-8")]
print(sorted(random.Random(20261002).sample(range(len(rows)), 25)))    # chỉ số 0-based của §1; dòng tệp = chỉ số + 1

def page_text(rec, page):                                              # mở thẳng tệp đệm theo tiền tố sha, không qua index.json
    f = next(p for p in cache_dir().iterdir() if p.name.startswith(rec["page_sha256"][:20]))
    return fitz.open(f)[page - 1].get_text("text")

print(re.search(r"reduce to 3.5 ml/kg/hour for 2.4 hours", page_text(rows[18], 36)) is not None)   # True: F-019 đúng tr.36

x = copy.deepcopy(rows[18]); x["values"][0].update(lo=6.0, hi=9.0)    # S1: giá trị sai vẫn qua cổng
print(check_record(x, block_hashes()))                                 # []

_, idx = _index()
have = set(m["sha256"] for m in idx.values())
print(sum(1 for r in rows if r["page_sha256"] not in have))            # S2: 30 trước 01:47 ngày 2/10; 0 sau khi sửa chỉ mục
```

Các kiểm tra khác: mở trang PDF theo `locator` rồi tìm số (khoảng a–b liền kề); lệnh `python -m vnsoc.match.sources grep` với 12 ký tự đầu của sha và chuỗi cần tìm (chạy được sau khi chỉ mục được sửa); IRIS `https://iris.who.int/server/api/core/bitstreams/` kèm uuid cho `checkSum` MD5, rồi thêm `/bundle` và `/item` của bundle cho ngày phát hành.

## 9. Giới hạn của kiểm toán

- Đối chiếu đầy đủ năm tiêu chí chỉ cho 25 bản ghi mẫu; 100 bản ghi còn lại kiểm số theo trang bằng mã và đọc ngữ cảnh, không thay thế kiểm đầy đủ. Không có bác sĩ duyệt: đây là kiểm toán dữ liệu của AI, chưa phải xác nhận lâm sàng.
- Kiểm ấn bản mới hơn dựa vào IRIS (API lõi), trang chủ đề WHO, trang CDC và gov.uk. Endpoint tìm kiếm IRIS, PAHO, NICE CKS và CDC (403 với script) không tra được; các nhận xét lấy từ WebFetch (CDC, ECDC, SEARO/WPRO, WHO) là tóm tắt bằng mô hình nên mức tin cậy vừa. Không có công cụ tìm kiếm tổng quát nên "không thấy bản mới" nghĩa là không thấy trong các nguồn đã tra.
- Mẩu tay chân miệng của Bộ Y tế (292/QĐ-BYT/2024) chưa được trích nên chưa đánh giá được độ phủ slot của 13 bản ghi tay chân miệng.
- Thời điểm quan sát S1, S2 gắn với giờ ghi trong báo cáo; người điều phối đang sửa mã trong lúc kiểm toán.
