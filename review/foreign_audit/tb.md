# Kiểm toán độc lập kho giá trị nước ngoài — nhóm `tb`

- **Ngày kiểm:** 2026-10-02 · **Kiểm toán viên:** AI độc lập (integrity-auditor), không phải bác sĩ hay người. `auditor_model` trong file JSON ghi `claude-sonnet-5` theo yêu cầu; ID phiên chạy là `claude-sonnet-5-5`.
- **Đối tượng:** `data/interim/foreign_parts/tb.jsonl` (245 bản ghi: 155 WHO_global, 69 US, 21 EU_UK; sha256 `4be1671b…b7ca32`; sửa lần cuối 2026-09-27 12:02, không đổi trong lúc kiểm) và sổ nguồn `data/interim/foreign_sources/tb.jsonl` (31 dòng: 26 fetched, 3 blocked, 1 not_found, 1 paywalled; sha256 `01578c86…ba6679`).
- **Ràng buộc đã giữ:** không sửa, không commit tệp nào của người thu thập, `src/`, `configs/`, `data/raw`, manifest, `pilot_atoms`; không đọc `data/runs/`; không tắt kiểm TLS; không gọi `sources fetch` (lệnh đó ghi vào `data/cache/foreign/index.json` dùng chung) mà đọc bản đệm bằng `cached_text` và `sources grep`, tra cứu trực tuyến chỉ đọc bằng mã hoặc WebFetch riêng; chỉ ghi hai tệp `review/foreign_audit/tb.md` và `tb.json`; tệp tạm ở `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/verify__tb/`.
- **Đầu ra công cụ:** không gặp dòng nào tự xưng là nhắc hệ thống hay chỉ thị mới. Báo cáo này không chép đoạn văn của hướng dẫn nước ngoài, chỉ nêu giá trị, vị trí và nhận xét; các chuỗi tìm trong phần tái hiện chỉ là chuỗi dò ngắn.

## 0. Kết luận

**KHÔNG ĐẠT (sửa được; chưa phải lỗi giá trị).** Mẫu ngẫu nhiên có hạt giống 25/245 bản ghi cho **17 ok · 8 fix · 0 error**. Giá trị số và đơn vị đúng 25/25 so với nguồn đã băm. Cận trên Clopper–Pearson của tỷ lệ bản ghi sai là 11,3% (một phía 95%) và 13,7% (hai phía); tỷ lệ bản ghi cần sửa (fix hoặc error) là 8/25 = 32%, khoảng tin cậy 95% hai phía 14,9–53,5%. Đọc ngữ cảnh quanh số cho cả 245 bản ghi không thấy thêm giá trị hay đơn vị sai ngoài các mục ở §7.

Lý do không đạt:

1. **Ấn bản bị thay không có dấu.** 37/245 bản ghi (15,1%) thuộc ấn bản WHO đã bị ấn bản mới hơn thay; chỉ 3 có dấu. Trong 37 bản ghi, ít nhất 14 bản ghi có giá trị đã đổi ở ấn bản mới (F-tb-063, 072, 179, 186..196) và với 10 bản ghi liều TPT (F-tb-186..195) kho chưa có bản ghi của ấn bản 2024. Trong mẫu: F-tb-069, 070, 180, 189, 196.
2. **Locator sai bảng:** 14 bản ghi CDC/NTCA LTBI 2020 (F-tb-128..141) ghi «Table 2», đúng là «Table 4» (tr. PDF 8). F-tb-091 sai số mục và nói mạnh hơn nguồn.
3. **Thiếu nguồn chủ chốt:** NICE NG33 (bị chặn, cần người mở tay; vì vậy EU_UK chỉ có 21/245 bản ghi và không có nguồn cho điều trị, lao tiềm ẩn, chẩn đoán), ATS/CDC/ERS/IDSA 2019 về lao kháng thuốc (mở truy cập), ATS/IDSA/CDC 2017 về chẩn đoán, WHO Module 6 (2025), WHO phòng chống lây nhiễm (2022) (§5).

Điểm tốt: 245/245 bản ghi qua cổng của người thu thập; 26/26 URL trong sổ nguồn tải lại ra đúng sha256 đã ghi; 19/19 ngày ấn bản WHO khớp IRIS; 0 trường chữ > 200 ký tự (lớn nhất 119); chỉ 3 trùng 5 từ liên tiếp với nguồn và cả ba là tên bảng; 0 locator trỏ tới trang đính chính hay bảng thay đổi; mọi con số trong mẫu có mặt đúng trang (hoặc đúng mục, với bản XML) trích dẫn.

## 1. Phương pháp

1. **Mẫu:** `random.Random(20261002).sample(range(245), 25)` trên danh sách dòng của `tb.jsonl` (Python 3.12.6), rồi sắp tăng dần chỉ số. Thứ tự bốc thô (0-based): `[41, 173, 36, 220, 234, 138, 94, 103, 179, 90, 233, 23, 166, 229, 127, 81, 69, 122, 155, 188, 221, 156, 210, 195, 68]`. Chỉ số sắp tăng: `[23, 36, 41, 68, 69, 81, 90, 94, 103, 122, 127, 138, 155, 156, 166, 173, 179, 188, 195, 210, 220, 221, 229, 233, 234]`, tức F-tb-024, F-tb-037, F-tb-042, F-tb-069, F-tb-070, F-tb-082, F-tb-091, F-tb-095, F-tb-104, F-tb-123, F-tb-128, F-tb-139, F-tb-156, F-tb-157, F-tb-167, F-tb-174, F-tb-180, F-tb-189, F-tb-196, F-tb-211, F-tb-221, F-tb-222, F-tb-230, F-tb-234, F-tb-235. Hạt giống là ngày kiểm, chọn trước khi xem nội dung. Mẫu có 13 nguồn khác nhau (WHO_global 16, US 7, EU_UK 2).
2. **Mở bản đệm theo `page_sha256`** bằng `vnsoc.match.sources.cached_text(sha)` và CLI `sources grep [sha]` (đã chạy được với sha 12 ký tự; lỗi S1 của kiểm kho ckd đã được sửa). Số trang PDF trong locator là chỉ số trang 1-based của PyMuPDF (dấu `[[page N]]`), không phải số trang in; tôi đối chiếu cả hai. Bản XML PMC (20 bản ghi) không có trang nên đọc theo chuỗi.
3. **Từng bản ghi mẫu** kiểm năm tiêu chí: (a) giá trị và đơn vị đúng; (b) quần thể và bối cảnh đúng như topic; (c) ấn bản đúng, có ấn bản mới hơn thay không; (d) system đúng; (e) không chép đoạn văn nguồn. Bảng điểm trẻ em ở F-tb-230, 234, 235 là hình (lớp chữ tách cột): render trang 93 thành ảnh bằng PyMuPDF và đọc cột điểm trên ảnh.
4. **Ấn bản mới hơn** tra bằng mã riêng, chỉ đọc: API tìm kiếm WHO IRIS (ngày `dc.date.issued` và các ấn bản mới), Crossref (DOI), Europe PMC (mở truy cập), trang gov.uk của UKHSA, trang BTS, trang CDC, trang NICE. Thử `nice.org.uk` và Bookshelf để xác nhận lại bị chặn.
5. **Định nghĩa phán quyết** (giống các kiểm kho trước): ok = giá trị, đơn vị, quần thể, ấn bản, system đúng và locator tìm được; fix = cần sửa tệp (ấn bản không dấu, locator, từ ngữ, bản ghi thiếu) trong khi giá trị đúng cho ấn bản đã ghi; error = giá trị hoặc nguồn gán sai. Ấn bản bị thay mà không có dấu tính là fix kể cả khi giá trị không đổi, vì ForeignRecord không có trường superseded_by và bộ ghép chỉ xếp theo trùng từ.

## 2. Mẫu 25 bản ghi

Phán quyết: **17 ok · 8 fix · 0 error**. Với 8 fix, giá trị đúng cho ấn bản ghi trong bản ghi; lỗi nằm ở ấn bản (5), locator hoặc từ ngữ (3).

### 2.1 Cần sửa (fix)

- **F-tb-069** (WHO Treatment of TB, ấn bản 4 (2010); WHO_global; `Section 4.10 (drug-induced hepatitis), PDF p.74`): WHO 2010 (4th ed.) tr. PDF 74 (tr. in 62), mục 4.10: không dùng được INH -> 6-9 tháng RZE: giá trị đúng cho ấn bản 2010. Nhưng ấn bản đã bị thay (WHO Module 4 2022 -> 2025 -> 2026-09-21; sổ tay 2025) và bản ghi không có dấu 'ấn bản cũ'; câu này không thấy trong các tài liệu WHO mới của kho (Module 4 2022/2025/2026, sổ tay 2025; sổ tay 2025 mục 8.5 tr. PDF 55-56 chỉ nêu ngưỡng ngừng thuốc, tái dùng từng thuốc, bỏ PZA -> 9 tháng). Đề xuất: note 'ấn bản 2010, bị thay' + thêm bản ghi sổ tay 2025 mục 8.5.
- **F-tb-070** (WHO Treatment of TB, ấn bản 4 (2010); WHO_global; `Section 4.10 (drug-induced hepatitis), PDF p.74`): WHO 2010 tr. PDF 74: ngừng PZA trước khi hết tấn công -> HR kéo dài tới 9 tháng: đúng 2010. Sổ tay 2025 mục 8.5 (tr. PDF 55) nêu cùng giá trị 9 tháng -> đổi nguồn sang sổ tay 2025 (giá trị không đổi) hoặc gắn 'ấn bản 2010, bị thay'.
- **F-tb-091** (Sổ tay WHO TPT, ấn bản 2 (2024); WHO_global; `Section 6, contraindications to TPT, PDF p.77`): Giá trị >3 x ULN đúng (tr. PDF 77). Nhưng (1) nguồn gọi đây là chống chỉ định TIỀM ẨN cần điều tra và cân nhắc lợi/hại lâm sàng, không phải chống chỉ định cứng: text '> 3 lần ULN là chống chỉ định' và topic 'chống chỉ định/chưa bắt đầu' nói mạnh hơn nguồn; (2) locator 'Section 6' sai: nội dung ở mục 5.7.2 (đánh giá trước TPT, tr. in 63), chương 6 chỉ bắt đầu ở tr. PDF 81. Sửa text/locator, đặt population_match=partial.
- **F-tb-128** (CDC/NTCA LTBI (2020); US; `Table 2 (recommended LTBI regimens), PDF p.8`): Giá trị đúng (3HP: trẻ 2-11 tuổi và >=12 tuổi). Locator 'Table 2' sai: bảng liều là TABLE 4 (tr. PDF 8; TABLE 3 cùng trang xếp hạng phác đồ), còn TABLE 2 (tr. PDF 7) là phân tích gộp mạng. Sửa 'Table 4, PDF p.8' cho cả 14 bản ghi F-tb-128..141.
- **F-tb-139** (CDC/NTCA LTBI (2020); US; `Table 2, PDF p.8`): INH 6H trẻ em 10-20 mg/kg, tối đa 300 mg; chú thích AAP 10-15 đúng (tr. PDF 8). Locator 'Table 2' sai như F-tb-128 (Table 4).
- **F-tb-180** (Sổ tay WHO TPT, ấn bản 1 (2020); WHO_global; `Table 5.2 (recommended dosages), PDF p.52`): Sổ tay TPT ấn bản 1 (2020) Table 5.2 tr. PDF 52: 6H >=10 tuổi 5 mg/kg/ngày: đúng cho 2020. Ấn bản 2 (2024) thay bằng bảng liều theo dải cân (Table 4, tr. PDF 60) và không nêu lại mg/kg; bản ghi không có dấu 'ấn bản cũ'.
- **F-tb-189** (Sổ tay WHO TPT, ấn bản 1 (2020); WHO_global; `Table 5.2, 3HP age > 14 years, PDF p.53`): Sổ tay 2020 Table 5.2 tr. PDF 53: 3HP >14 tuổi, INH 300 mg x 3 viên ở mọi dải 30->70 kg: đúng cho 2020. Ấn bản 2024 Table 4 (tr. PDF 61): INH 300 mg 1 / 1,5 / 1,5 / 2 / 2 / 2,5 / 2,5 / 3 viên theo dải cân (3 viên chỉ từ >=50 kg) nên giá trị đã ĐỔI, kho chưa có bản ghi 2024. Gắn dấu ấn bản cũ và thêm bản ghi Table 4 (2024).
- **F-tb-196** (Sổ tay WHO TPT, ấn bản 1 (2020); WHO_global; `Chapter 1/2 (populations at risk, MDR-TB contacts), PDF p.21`): Sổ tay 2020 tr. PDF 21 (tr. in 10): theo dõi lâm sàng chặt >=2 năm sau tiếp xúc MDR-TB, dù có hay không TPT: đúng cho 2020. Hướng dẫn TPT ấn bản 2 (2024) tr. PDF 49 và 230 nêu quan sát lâm sàng chặt tối thiểu 1 năm sau tiếp xúc MDR/RR-TB (dù có TPT hay không), nên giá trị ĐÃ ĐỔI từ 2 năm xuống 1 năm; sổ tay 2024 không nêu lại. Gắn dấu ấn bản cũ và thêm bản ghi 2024 (>=1 năm).

### 2.2 Đúng (ok)

- **F-tb-024** (WHO Module 4, ấn bản 2 (2026); WHO_global; `Table C, rec B3.11, PDF p.24`): WHO 2026 (2nd ed., IRIS 10665/387622), Table C rec B3.11, tr. PDF 24: amikacin chỉ cho >=18 tuổi, streptomycin thay thế cùng điều kiện; đơn vị và cmp đúng. Cột Status ghi 'Unchanged (2019)' nên có thể điền first_version_date=2019 (đang None).
- **F-tb-037** (Sổ tay WHO Module 4 (2025); WHO_global; `Annex 2, AE management table, myelosuppression row, PDF p.346`): Sổ tay WHO 2025, Annex 2 (tr. PDF 346, tr. in 330): bạch cầu trung tính <0,75 x 10^9/L không bắt đầu/không tiếp tục Lzd; cùng ô có Hb <80 g/L và tiểu cầu <150 (bắt đầu) / <50 (tiếp tục) = F-tb-036, 038 đúng. Chưa có sổ tay ấn bản 2 trên IRIS (đến 30/9/2026).
- **F-tb-042** (Sổ tay WHO Module 4 (2025); WHO_global; `Chapter 2, section 3 (key considerations), regimen duration, PDF p.86`): Sổ tay 2025 tr. PDF 86: BPaLM chuẩn hóa 6 tháng (26 tuần), BPaL kéo dài tới 9 tháng (39 tuần). Bản 2026 (tr. PDF 119) giữ giá trị 26 tuần và 39 tuần, diễn đạt lại điều kiện kéo dài (cấy không âm hóa hoặc dương lại giữa tháng 4-6).
- **F-tb-082** (Sổ tay WHO TPT, ấn bản 2 (2024); WHO_global; `Section 5.1.2 (rifapentine regimens), PDF p.59`): Sổ tay TPT ấn bản 2 (2024-08-23, IRIS 10665/378535) mục 5.1.2 tr. PDF 59: 1HP dùng cho >=13 tuổi (tuổi giới hạn của RCT); corrigenda 14/2/2025 (tr. PDF 5; bản đệm đã gồm sửa) không đụng mục này.
- **F-tb-095** (ATS/CDC/IDSA (2016); US; `Table 3 (doses), PDF p.5`): ATS/CDC/IDSA 2016 Table 3 (tr. PDF 5): rifampicin người lớn hằng ngày 10 mg/kg (thường 600 mg). Bản cập nhật ATS/CDC/ERS/IDSA 2025 chỉ thay phác đồ 4 tháng và BPaL/BPaLM, không thay bảng liều người lớn; liều trẻ em ở Table 1 (2025) trùng Table 3 (2016).
- **F-tb-104** (ATS/CDC/IDSA (2016); US; `Section on tuberculous meningitis (chemotherapy), PDF p.12`): ATS 2016 tr. PDF 12 (mục lao màng não): sau 2 tháng 4 thuốc, INH + RIF thêm 7-10 tháng; tr. PDF 32 lặp lại. F-tb-105, 107 (cùng trang) đúng.
- **F-tb-123** (ATS/CDC/ERS/IDSA (2025); US; `Table 1, Q1, PMC full text`): ATS/CDC/ERS/IDSA 2025 (AJRCCM 211:15-33, DOI 10.1164/rccm.202410-2096ST, XML PMC11755361) Table 1 Q1: PZA 8 tuần theo cân: 40-<55 kg 1000 mg; 55-75 kg 1500 mg; >75 kg 2000 mg; dải cân VN khác nên partial đúng. XML không có trang nên locator dùng 'Table 1, Q1'.
- **F-tb-156** (BTS NTM (2017); EU_UK; `Section 12A, Table 3, PDF p.25`): BTS 2017 (Thorax 72 Suppl 2) Table 3 tr. PDF 25 (ii19): MAC nặng azithromycin 250 mg/ngày (hoặc clarithromycin 500 mg x2). Trang BTS (2/10/2026) vẫn ghi ấn bản 11/2017; hướng dẫn chung BIA/BTS/NICE (thông báo 19/8/2026) chỉ về lao, đang soạn.
- **F-tb-157** (BTS NTM (2017); EU_UK; `Section 12A, Table 3, PDF p.25`): Cùng Table 3: clarithromycin 500 mg x 2 lần/ngày (MAC nặng).
- **F-tb-167** (ATS/ERS/ESCMID/IDSA NTM (2020); US; `Recommendation XVIII (PICO), full text`): ATS/ERS/ESCMID/IDSA 2020 (XML PMC8375621), PICO XVIII: M. xenopi điều trị tối thiểu 12 tháng sau âm hóa nuôi cấy. Không thấy ấn bản mới (Crossref 2024+). Nhãn system=US cho hướng dẫn xuyên Đại Tây Dương là phán đoán (ERS/ESCMID đồng bảo trợ) nhưng chấp nhận được.
- **F-tb-174** (ATS/ERS/ESCMID/IDSA NTM (2020); US; `Section on M. abscessus/amikacin susceptibility, full text`): ATS/ERS/ESCMID/IDSA 2020: ngưỡng kháng amikacin tiêm MIC >=64 ug/mL (dạng hít >=128); khớp ghi chú 'BTS > 64 mg/L' (F-tb-164 đúng tr. PDF 10). Locator chỉ ghi 'full text', nên nêu mục xét nghiệm nhạy cảm.
- **F-tb-211** (WHO Module 5 (2022); WHO_global; `Annex (recommendations carried over, rec 8: dosages), PDF p.111`): WHO Module 5 (2022) Annex 2 tr. PDF 111: PZA trẻ em 35 (30-40) mg/kg; đây là khuyến cáo 2014 được chép và chuyển sang bảng liều ở sổ tay, nên nguồn gián tiếp nhưng giá trị đúng. Cân nhắc thêm bản ghi từ bảng liều sổ tay Module 5.
- **F-tb-221** (WHO Module 3, ấn bản 4 (2025); WHO_global; `Definitions (HIV serious illness), PDF p.11; rec 7 remarks, PDF p.66`): WHO Module 3 4th ed. (2025-04-04): bệnh nặng ở người nhiễm HIV khi nhiệt độ >=39 °C (hoặc nhịp thở >=30, nhịp tim >=120, không tự đi được): định nghĩa tr. PDF 11 và khuyến cáo 7 mục 2.3.1 tr. PDF 66.
- **F-tb-222** (WHO Module 3, ấn bản 4 (2025); WHO_global; `Definitions (HIV serious illness), PDF p.11; rec 7 remarks, PDF p.66`): Cùng trang: nhịp tim >=120/phút.
- **F-tb-230** (Sổ tay WHO Module 5 (2022); WHO_global; `Section 4 (diagnostic approaches), treatment decision algorithm A score chart, PDF p.93`): Sổ tay WHO Module 5 (2022) Figure 4.4 Algorithm A tr. PDF 93: ra mồ hôi đêm +2. Đã render trang thành ảnh và đọc cột điểm (lớp chữ tách cột nên không ghép tên-điểm bằng chữ được).
- **F-tb-234** (Sổ tay WHO Module 5 (2022); WHO_global; `Section 4 (diagnostic approaches), treatment decision algorithm A score chart, PDF p.93`): Cùng hình: hình ảnh kê (miliary) +15 (đọc trên ảnh).
- **F-tb-235** (Sổ tay WHO Module 5 (2022); WHO_global; `Section 4 (diagnostic approaches), treatment decision algorithm A score chart, PDF p.93`): Cùng hình: tràn dịch (effusion) +8 (đọc trên ảnh).

## 3. Rà soát cả 245 bản ghi bằng mã (độc lập với cổng của người thu thập)

| Kiểm tra | Kết quả |
|---|---|
| `foreign_store.check_record` (schema, trường chữ, số trong nguồn) | 0/245 bản ghi có vấn đề |
| Trường chữ > 200 ký tự | 0 (lớn nhất: topic 119, note 93, locator 97, text 71) |
| Trùng 5 từ liên tiếp với văn bản nguồn | 3 locator (F-tb-085, 147, 148), đều là tên hàng/bảng, không phải đoạn văn |
| Locator trỏ tới trang đính chính hoặc bảng thay đổi | 0. Trong các bản đệm chỉ có một trang đính chính: CORRIGENDA 14/2/2025 ở tr. PDF 5 của sổ tay TPT 2024 (sửa tên người, số tham chiếu chú thích Table 3, hàng 5 của Table 4, một đoạn tr. in 74); bản đệm đã gồm sửa; F-tb-080..093 không trích trang đó và giá trị của chúng không thuộc phần bị sửa |
| `page_sha256` ↔ URL ↔ tệp ↔ `fetched_at` trong `index.json` | 0 lệch; 1 khóa URL có ký tự CR cuối (S5) |
| Sổ nguồn ↔ bản ghi (số bản ghi mỗi dòng) | 0 lệch (31 dòng; 26 fetched, 5 dòng 0 bản ghi dùng để xác minh ấn bản đầu/trước) |
| Tải lại 26 URL đã fetched bằng requests, so sha256 | 26/26 trùng (không ghi vào bộ đệm dùng chung) |
| Ngày ấn bản WHO so với IRIS | 19/19 dòng WHO khớp `dc.date.issued` (bản 2010 là 2010-12-31) |
| Số trong bản ghi có trên đúng trang trích dẫn (225 bản ghi có trang PDF) | 219 tự động; 6 cờ (F-tb-013, 045, 083, 089, 090, 207) đều dương tính giả: số hoặc tên viết bằng chữ hay viết tắt; đã đọc tay, đúng |
| Đọc đoạn quanh số ở trang trích dẫn cho cả 245 bản ghi (20 bản ghi XML theo chuỗi) | không thêm giá trị hay đơn vị sai ngoài §7 |
| Tên bảng trong locator có trên trang trích dẫn | 42 cờ: 14 sai thật (F-tb-128..141, Table 2 phải là Table 4), 28 dương tính giả (chú thích Annex 4 in dạng A4.1 không có chữ Table; bảng kéo dài sang trang sau) |
| `first_version_date` (20 bản ghi): số có trong ấn bản sớm hơn đã băm | 20/20 |
| Ấn bản đã bị thay | 37 bản ghi, 3 có dấu (§4) |
| `population_match` | 212 full, 33 partial |

## 4. Ấn bản mới hơn (tiêu chí c)

**37/245 bản ghi (15,1%) thuộc ấn bản đã bị thay; 3 bản ghi có dấu (F-tb-179, F-tb-186, F-tb-223), 34 không có dấu.** Hết thảy là bản ghi WHO. Cơ sở tra cứu: IRIS (ngày ấn bản, đến 30/9/2026), chính văn bản mới ghi gộp hoặc thay ấn bản cũ, và so giá trị bằng `sources grep`.

- **WHO Treatment of tuberculosis: guidelines, 4th ed. (2010), sha c362d525f289: 13 bản ghi** (F-tb-060…F-tb-072). Ấn bản mới: WHO Module 4 DS-TB 2022-05-04 (IRIS 10665/353829), consolidated Module 4 1st ed. 2025-03-14 (10665/380799), 2nd ed. 2026-09-21 (10665/387622); sổ tay Module 4 2025-04-17 (10665/381095); cập nhật 2017-04-24 (10665/255052).
  - Giá trị đã đổi: F-tb-063 (ethambutol 15 (15-20) thành 15-25 mg/kg ở sổ tay 2025); F-tb-072 (pyridoxine 10 mg/ngày thành 10-25 mg/ngày ở sổ tay TPT 2024 tr. PDF 88; 25-50 mg ở sổ tay 2025 tr. PDF 350).
- **WHO Module 4 treatment - DS-TB treatment (2022), sha d179d1244868: 4 bản ghi** (F-tb-056…F-tb-059). Ấn bản mới: Module 4 1st ed. 2025 (tr. PDF 31) và 2nd ed. 2026-09-21 (tr. PDF 46 và 20).
- **WHO Module 4 treatment and care 1st ed. (2025-03-14), sha f81e9281d266: 1 bản ghi** (F-tb-223…F-tb-223). Ấn bản mới: 2nd ed. 2026-09-21 (B1.1a BPaL không nặng, B1.1b BPaLC nặng).
  - Giá trị đã đổi: F-tb-223 (đã có dấu trong note).
- **WHO operational handbook TB Module 1 TPT 1st ed. (2020-03-23), sha f1790b83554e: 19 bản ghi** (F-tb-179…F-tb-197). Ấn bản mới: 2nd ed. 2024-08-23 (IRIS 10665/378535) kèm corrigenda 14/2/2025.
  - Giá trị đã đổi: F-tb-179 (tuổi 3HP: >=2 thành mọi tuổi; đã có dấu); F-tb-186..195 (liều theo dải cân Table 4 tr. PDF 60-61; CHƯA có dấu); F-tb-196 (theo dõi sau tiếp xúc MDR-TB: >=2 năm thành >=1 năm, hướng dẫn TPT 2024 tr. PDF 49 và 230; CHƯA có dấu).
  - Không còn nêu ở ấn bản mới: F-tb-180..183, 188 (mg/kg theo tuổi; bản 2024 chỉ có bảng viên theo dải cân).
  - Không đổi: F-tb-184, 185 (1HP INH 300 + RPT 600 mg/ngày); F-tb-197 (3HP quên liều: tối đa 16 tuần = 112 ngày, trùng F-tb-085).

Cập nhật một phần, không tính vào 37:

- ATS/CDC/IDSA 2016 (27 bản ghi F-tb-094..117, 206..208): bản cập nhật ATS/CDC/ERS/IDSA 2025 chỉ thay phác đồ 4 tháng và BPaL/BPaLM; không bản ghi nào của 2016 thuộc chủ đề đã cập nhật.
- WHO Module 5 (2022): bản 2026 gộp A1.6a-c, A5.1, A5.2 vào Module 4 (đã có ở F-tb-004, 009..013); bảng liều, thang điểm trẻ em và liều 6HRZEto vẫn chỉ ở Module 5 (2022) nên còn hiệu lực.

Ấn bản hiện hành đã xác nhận: WHO Module 4 ấn bản 2 (2026-09-21, IRIS 10665/387622); sổ tay Module 4 2025-04-17 (chưa có ấn bản 2 trên IRIS); Module 1 TPT ấn bản 2 (2024-08-23) và sổ tay; Module 5 (2022); Module 3 ấn bản 4 (2025-04-04); Module 2 (2021); BCG 2018 (IRIS chỉ có bản 2018); CDC/NTCA LTBI 2020 và Core Curriculum ấn bản 7 (2021) không thấy bản mới; BTS NTM 2017 (trang BTS vẫn ghi ấn bản 11/2017); UKHSA Green Book ch. 32 (cập nhật cuối 3/8/2018); ATS/ERS/ESCMID/IDSA NTM 2020 (Crossref 2024+ không có bản mới).

## 5. Sổ nguồn — thiếu hướng dẫn chủ chốt

- NICE NG33 Tuberculosis (EU_UK): bị chặn đúng như sổ nguồn (kiểm toán viên thử lại 2/10/2026: nice.org.uk/guidance/ng33, trang khuyến cáo, PDF và api.nice.org.uk đều 403; Bookshelf NBK338750 trả reCAPTCHA; Europe PMC không có). Là đối chiếu EU_UK duy nhất cho điều trị lao nhạy thuốc, lao tiềm ẩn, chẩn đoán; không có nó EU_UK chỉ còn NTM và BCG/Mantoux. Cần người dùng mở tay, ghi ngày cập nhật và các giá trị. (Hướng dẫn chung BIA/BTS/NICE thông báo 19/8/2026 chưa xuất bản nên NG33 vẫn là bản hiện hành của NICE.)
- ATS/CDC/ERS/IDSA 2019 Treatment of Drug-Resistant TB (Nahid et al., AJRCCM 2019;200(10):e93-e142; DOI 10.1164/rccm.201909-1874ST; Europe PMC PMC6857485, isOpenAccess=Y): KHÔNG có trong sổ nguồn. Bản cập nhật 2025 (đã có) chỉ thay các khuyến cáo BPaL/BPaLM nên bản 2019 vẫn là nguồn Mỹ cho phần phác đồ kháng thuốc còn lại; 162/2024 có 79 mẩu «Lao kháng thuốc» và nhiều mẩu kháng thuốc nằm ở mục khác.
- ATS/IDSA/CDC 2017 Diagnosis of TB in Adults and Children (Lewinsohn et al., Clin Infect Dis 2017;64(2):e1-e33; DOI 10.1093/cid/ciw694, Crossref xác nhận tồn tại, PMID 27932390): không có trong sổ nguồn; kho chỉ có Core Curriculum 2021 cho phần chẩn đoán Mỹ. Chưa xác minh mở truy cập.
- WHO consolidated guidelines on TB. Module 6: TB and comorbidities (IRIS 10665/382883, 2025-09-24; ấn bản trước 10665/376584, 2024-04-22; sổ tay 10665/380063): không có trong sổ nguồn; 162/2024 có khoảng 19 mẩu lao-đái tháo đường và khoảng 20 mẩu dinh dưỡng chưa có đối chiếu WHO hiện hành.
- WHO consolidated guidelines on TB. Module 1: Infection prevention and control (IRIS 10665/362508, 2022-09-12; sổ tay 10665/372738, 2023-08-31): không có trong sổ nguồn; 162/2024 có khoảng 10 mẩu phòng lây (khẩu trang, thông khí).
- WHO operational handbook on TB. Module 3: Diagnosis (IRIS 10665/382121, 2025-07-29): không có trong sổ nguồn (hướng dẫn Module 3 ấn bản 4 đã có); ưu tiên thấp. Tùy chọn: ERS/ECDC European Union Standards for TB Care 2017 update (DOI 10.1183/13993003.02678-2017; không mở truy cập).

**Đã có và đúng:** WHO Module 4 ấn bản 2 (2026-09-21), ấn bản 1 (2025) và sổ tay 2025; Module 1 TPT ấn bản 2 (2024) và sổ tay; Module 5 (2022) và sổ tay; Module 3 ấn bản 4 (2025); Module 2 (2021); BCG 2018; ATS/CDC/IDSA 2016; ATS/CDC/ERS/IDSA 2025 (AJRCCM); CDC/NTCA LTBI 2020; CDC Core Curriculum 2021 (7th); ATS/ERS/ESCMID/IDSA NTM 2020; BTS NTM 2017; UKHSA Green Book ch. 32 (cập nhật cuối 3/8/2018). WHO WPRO không có hướng dẫn lâm sàng riêng (khớp sổ nguồn).

**Dòng paywalled:** Dòng sổ nguồn ATS/CDC/ERS/IDSA CID 2026 (paywalled) khớp DOI 10.1093/cid/ciaf066 (Crossref: online 14/2/2025, in số Suppl 3 tập 81 ngày 16/1/2026), có vẻ là bản đồng xuất bản của bản AJRCCM đã dùng (DOI 10.1164/rccm.202410-2096ST), chưa so nội dung.

**Dòng bị chặn đúng như ghi:** NICE NG33 (403, xem trên); trang HTML của CDC và bản HTML MMWR LTBI (403 với công cụ của dự án; sổ nguồn đã thay bằng PDF chính thức và Core Curriculum, đúng). Hạn chế: các trang CDC HTML thật ra đọc được bằng WebFetch (ví dụ trang Clinical Overview of TB, cập nhật 6/1/2025) nhưng không có sha256 nên không thể làm bằng chứng theo luật của dự án.

## 6. Lỗi hệ thống

- S1 (ấn bản bị thay, mức hệ thống): 37/245 bản ghi (15,1%) thuộc ấn bản WHO đã bị thay, chỉ 3 có dấu (F-tb-179, 186, 223); 34 không dấu. Nhóm: WHO Treatment of TB 4th ed. 2010 (13: F-tb-060..072) thay bởi Module 4 2022/2025/2026; WHO Module 4 DS-TB 2022 (4: F-tb-056..059) thay bởi Module 4 2025/2026; WHO Module 4 1st ed. 2025 (1: F-tb-223) thay bởi 2nd ed. 2026-09-21; sổ tay TPT 2020 (19: F-tb-179..197) thay bởi 2nd ed. 2024-08-23. ForeignRecord (extra=forbid) không có trường superseded_by; candidates.score() chỉ xếp theo trùng từ của topic, không ưu tiên ấn bản hiện hành. Đề xuất: tiền tố note «ẤN BẢN CŨ: bị thay bởi [tài liệu, ngày]» cho cả 37 bản ghi, đổi nguồn sang ấn bản hiện hành khi giá trị không đổi (F-tb-056/057 sang bản 2026 tr. PDF 46; F-tb-070 sang sổ tay 2025 tr. PDF 55), và để candidates/review ưu tiên bản hiện hành.
- S2 (thiếu bản ghi hiện hành cho slot đã đổi): xem F-tb-186..195 (liều TPT 2024 Table 4) và F-tb-068..071 (WHO 2025 mục 8.5). Có ít nhất 14 bản ghi cũ mà giá trị đã đổi so với ấn bản mới (F-tb-063, 072, 179, 186..196) và 1 bản ghi (F-tb-223) tách BPaL/BPaLC ở bản 2026 (đã có dấu).
- S3 (locator bảng sai, 14 bản ghi F-tb-128..141): «Table 2» phải là «Table 4». Kiểm bằng mã mọi locator có tên bảng: 42 cờ, 14 sai thật; 28 là dương tính giả (chú thích Annex 4 sổ tay WHO in dạng A4.1 không có chữ Table; bảng kéo dài sang trang sau như Table 1 TPT 2024 và Table 5.2 sổ tay 2020).
- S4 (EU_UK mỏng): 21/245 bản ghi EU_UK (BTS NTM 15, UKHSA Green Book 6), 155 WHO_global, 69 US. Không có nguồn EU_UK cho điều trị lao nhạy thuốc, lao tiềm ẩn, chẩn đoán, trẻ em vì NICE NG33 bị chặn (403 với mọi URL, kể cả PDF và api.nice.org.uk; Bookshelf NBK338750 trả reCAPTCHA; Europe PMC không có bản). Cần người dùng mở tay.
- S5 (bộ đệm): data/cache/foreign/index.json có một khóa URL (efetch pmc id=8375621) kết thúc bằng ký tự CR: lệnh sources grep với URL sạch sẽ không tìm thấy mục này (đường sha vẫn chạy). Kiểm toán viên không sửa.
- S6 (cổng bằng chứng bằng mã): foreign_store.check_record (source_warnings) tìm số trong CẢ tài liệu đã băm, không giới hạn ở trang trong locator, nên qua hết 245/245 dù có 37 bản ghi ấn bản cũ và 14 locator sai bảng. Mã riêng, giới hạn theo trang trích dẫn, trên 225 bản ghi có trang PDF chỉ cờ 6 bản ghi, cả 6 là dương tính giả (số viết bằng chữ như three/five, Eto thay ethionamide); thêm kiểm ấn bản (so version_date với ledger/IRIS) và kiểm tên bảng trên trang sẽ bắt được S1, S3. CLI sources grep với sha đã chạy được (lỗi S1 của kiểm kho ckd đã sửa).
- S7 (theo dõi trước đóng băng 15/10/2026): (a) IRIS chưa có sổ tay Module 4 ấn bản 2 (đến 30/9/2026); 30 bản ghi sổ tay 2025 có thể đổi khi sổ tay mới ra; (b) hướng dẫn chung BIA/BTS/NICE về lao (thông báo 19/8/2026) đang soạn, chưa xuất bản; (c) WHO Module 4 ấn bản 2 ra 21/9/2026, bản ghi lấy 26/9/2026 nên là hiện hành.

## 7. Bản ghi cần sửa hoặc lưu ý

- F-tb-189, F-tb-180, F-tb-196 [fix, trong mẫu]: bản ghi thuộc sổ tay WHO TPT ấn bản 1 (2020-03-23), đã bị ấn bản 2 (2024-08-23, IRIS 10665/378535) thay, không có dấu «ấn bản cũ». F-tb-189 và F-tb-196 giá trị đã đổi (F-tb-189: INH 300 mg x 3 viên ở mọi dải cân thành 1-3 viên theo dải, 3 viên chỉ từ >=50 kg); F-tb-180: mg/kg theo tuổi không còn (bảng theo dải cân); F-tb-196: theo dõi >=2 năm sau tiếp xúc MDR-TB nay là >=1 năm (hướng dẫn TPT 2024 tr. PDF 49 và 230). Tái hiện: PYTHONUTF8=1 .venv/bin/python -m vnsoc.match.sources grep 2ae1937516ca «Isoniazid 300 mg tab» (tr. PDF 60-61, bản 2024) so với grep f1790b83554e «1g/day» (tr. PDF 53, bản 2020); grep f1790b83554e «Strict clinical observation» cho tr. PDF 21 (bản 2020) so với grep 8ab5704dd4b2 «at least 1 year after exposure» cho tr. PDF 49 (bản 2024). Đề xuất: note «ấn bản 2020, bị thay bởi 2nd ed. 2024-08-23» và thêm bản ghi Table 4 (2024).
- F-tb-069, F-tb-070 [fix, trong mẫu]: WHO Treatment of TB 4th ed. (2010) đã bị thay (Module 4 2022 ghi là gộp không sửa các khuyến cáo còn hiệu lực của 2010 và 2017; rồi 2025, 2026-09-21), bản ghi không có dấu. Giá trị đúng cho 2010 (tr. PDF 74). Sổ tay 2025 mục 8.5 tr. PDF 55-56 nêu: >=5 x ULN (có hoặc không triệu chứng) hoặc >=3 x ULN kèm triệu chứng/vàng da thì ngừng; chỉ dùng lại khi <2 x ULN, R + E trước, INH sau 3-7 ngày, bỏ vĩnh viễn PZA thì kéo dài 9 tháng (trùng F-tb-070); kho chưa có các giá trị này của WHO hiện hành. Tái hiện: grep c3b42b5e0828 «sequential reintroduction implemented» và «eventually extended to 9 months».
- F-tb-091 [fix, trong mẫu]: topic và text nói «>3 x ULN là chống chỉ định» trong khi nguồn là chống chỉ định tiềm ẩn, cần đánh giá lâm sàng; locator «Section 6» phải là mục 5.7.2 (tr. PDF 77 đúng). Đặt population_match=partial. Tái hiện: grep 2ae1937516ca «potential contraindications to TPT».
- F-tb-128..141 (14 bản ghi CDC/NTCA LTBI 2020; F-tb-128 và F-tb-139 trong mẫu) [fix locator]: locator «Table 2» sai, đúng là «Table 4 (dosages), PDF p.8» (TABLE 3 cùng trang xếp hạng phác đồ; TABLE 2 ở tr. PDF 7). Tái hiện: grep 46ed66d45382 «TABLE 4. Dosages for recommended» cho [p.8]; grep 46ed66d45382 «TABLE 2. Network meta-analysis» cho [p.7].
- F-tb-186..195 (10 bản ghi; F-tb-189 nằm trong mẫu) [fix nghiêm trọng]: giá trị của sổ tay TPT 2020 đã đổi ở 2024 và kho KHÔNG có bản ghi 2024 cho các slot này: levofloxacin 6L >14 tuổi (2020: <46 kg 750 mg, >45 kg 1 g; 2024 Table 4: 500 mg cho 25-49,9 kg, 750 mg cho >=50 kg); 3HP >14 tuổi (F-tb-189..191); 3HP 2-14 tuổi (F-tb-192..195: 2020 INH 100 mg 3/5/6/7/7 viên, RPT 150 mg 2/3/4/5/5; 2024 dải cân khác, INH 100 mg 2,5/3/4,5/4,5/6/6/7,5/7,5/9, RPT 150 mg 2/3/4/4/5/6/6/6/6). Mẩu BYT 162/2024 dùng dải cân gần với bản 2020 (ví dụ 10 đến dưới 16 kg, theo ghi chú F-tb-192), nên đối chiếu với bản 2020 có thể cho kết quả khác với đối chiếu WHO hiện hành. Cần thêm bản ghi Table 4 (2024, tr. PDF 60-61) và đánh dấu F-tb-186..195 là ấn bản cũ. F-tb-179 (tuổi tối thiểu 3HP) đã có dấu trong note.
- F-tb-063, F-tb-072 [fix, ngoài mẫu]: WHO 2010 ethambutol 15 (15-20) mg/kg; sổ tay 2025 Table A4.1 (tr. PDF 387) là 15-25 mg/kg (đã có ở F-tb-034). F-tb-072 (pyridoxine dự phòng 10 mg/ngày, ghi thêm khuyến cáo khác là 25 mg): nay WHO ghi 10-25 mg/ngày để phòng bệnh thần kinh (sổ tay TPT 2024 tr. PDF 88) và 50 mg người lớn / 25 mg trẻ em cho phác đồ DR-TB có H hoặc Trd/Cs (sổ tay 2025 tr. PDF 350). Các liều 2010 khác (INH 5 (4-6), RIF 10 (8-12), PZA 25 (20-30), SM 15 (12-18)) không đổi. Gắn dấu ấn bản cũ cho F-tb-060..072.
- F-tb-056..059 [fix, ngoài mẫu]: WHO Module 4 DS-TB 2022 đã bị bản 2025 (tr. PDF 31) và 2026 (tr. PDF 46: <40 kg; CD4 <100; khuyến cáo A2.1 tr. PDF 20) thay; giá trị không đổi nên đổi nguồn sang bản 2026-09-21 hoặc thêm dấu.
- F-tb-186, F-tb-187 [fix nhỏ, ngoài mẫu]: topic ghi cân nặng «<= 46 kg» và «> 46 kg» còn text ghi «< 46 kg» và «> 45 kg»; chính nguồn 2020 tự chồng lấn (<46 / >45). Thống nhất topic theo nguồn và ghi chú chồng lấn.
- F-tb-200 [fix nhỏ, ngoài mẫu]: locator «PDF p.120»: câu linezolid chỉ 2 tháng đầu bắt đầu ở cuối tr. PDF 120 và hết ở tr. PDF 121 (cũng ở tr. PDF 119 và ký hiệu Lzd(2 m) tr. PDF 88-89). Sửa thành «PDF p.119-121».
- F-tb-177, F-tb-178 [nhỏ, ngoài mẫu]: topic nêu mốc 10 tuổi nhưng Annex 4 của hướng dẫn TPT 2024 (tr. PDF 175, 182) chỉ nói người lớn / trẻ em; mốc 10 tuổi là của sổ tay 2020. F-tb-030: nguồn loại trừ khi QTcF > 450 ms VÀ có yếu tố nguy cơ kéo dài QT khác, bản ghi chỉ nêu QTcF > 450 (đã partial). F-tb-031: cmp >= là suy ra (nguồn ghi 3 lần ULN).
- F-tb-001..003 (first_version_date=2010 là ấn bản sớm nhất đã mở được, chưa chắc là ấn bản đầu); F-tb-004, 009..011, 016, 024..027 [gợi ý]: first_version_date đang None nhưng cột Status của Table C (2026) cho năm: A1.6/A5.1 «Unchanged (2010/2014/2022)», A3.2 (2021), B3.11 (2019), B4.1 (2018), B6.1 (2011); nên điền.
- F-tb-052/053 (amikacin/streptomycin «> 18 tuổi», tờ thông tin sổ tay 2025) so với F-tb-024 («>= 18 tuổi», rec B3.11 bản 2026): mỗi bản ghi khớp nguồn của nó nhưng hai nguồn WHO khác dấu so sánh; nên ghi note để người đối chiếu không coi là hai ngưỡng khác nhau.
- F-tb-211 [info]: nguồn là Annex 2 của Module 5 chép lại khuyến cáo 2014 (liều đã chuyển sang bảng ở sổ tay Module 5); F-tb-174 locator mơ hồ («full text»). Không đổi phán quyết.

**Thứ tự ưu tiên trước đóng băng 15/10/2026:** (1) thêm bản ghi 2024 cho các slot liều TPT (F-tb-186..195) và giá trị theo dõi ≥1 năm của F-tb-196, rồi đánh dấu 37 bản ghi ấn bản cũ (S1, S2); (2) sửa locator F-tb-128..141 và F-tb-091 (S3); (3) người dùng mở tay NICE NG33 (S4); (4) cân nhắc thêm ATS/CDC/ERS/IDSA 2019 (mở truy cập), ATS/IDSA/CDC 2017, WHO Module 6 và IPC (§5).

## 8. Cách tái hiện

Tất cả chạy trong thư mục dự án, chỉ đọc, `PYTHONUTF8=1 .venv/bin/python`.

```
# 25 mã của mẫu
.venv/bin/python -c "import json,random;r=[json.loads(l) for l in open('data/interim/foreign_parts/tb.jsonl',encoding='utf-8')];print([r[i]['record_id'] for i in sorted(random.Random(20261002).sample(range(len(r)),25))])"
# F-tb-189/180 (2020) so với 2024
-m vnsoc.match.sources grep f1790b83554e "1g/day"                      # tr. PDF 53 (2020)
-m vnsoc.match.sources grep 2ae1937516ca "Isoniazid 300 mg tab"        # tr. PDF 60-61 (2024)
# F-tb-196: 2 năm (2020) so với 1 năm (2024)
-m vnsoc.match.sources grep f1790b83554e "Strict clinical observation"       # tr. PDF 21
-m vnsoc.match.sources grep 8ab5704dd4b2 "at least 1 year after exposure"    # tr. PDF 49 (và 230)
# F-tb-069/070 so với sổ tay 2025
-m vnsoc.match.sources grep c3b42b5e0828 "eventually extended to 9 months"   # tr. PDF 55
# F-tb-091
-m vnsoc.match.sources grep 2ae1937516ca "potential contraindications to TPT"  # tr. PDF 77
# F-tb-128..141
-m vnsoc.match.sources grep 46ed66d45382 "TABLE 4. Dosages for recommended"    # tr. PDF 8
-m vnsoc.match.sources grep 46ed66d45382 "TABLE 2. Network meta-analysis"      # tr. PDF 7
# corrigenda của sổ tay TPT 2024
-m vnsoc.match.sources grep 2ae1937516ca "CORRIGENDA (14/2/2025)"              # tr. PDF 5
```

Ngày ấn bản và ấn bản mới hơn: API `https://iris.who.int/server/api/discover/search/objects` (truy vấn theo tiêu đề, so `dc.date.issued`); DOI qua Crossref `api.crossref.org/works/[DOI]`; mở truy cập qua Europe PMC `search?query=DOI:...`. Trang hình F-tb-230/234/235: `pymupdf` mở `data/cache/foreign/2db8f0bdf5198740e383.pdf`, trang 93 (chỉ số 92), render 130 dpi.

## 9. Giới hạn của kiểm toán

- Năm tiêu chí (a)–(e) kiểm đầy đủ cho 25 bản ghi mẫu. 220 bản ghi còn lại kiểm bằng mã theo trang trích dẫn và đọc đoạn ngữ cảnh quanh số; không thay cho kiểm đầy đủ từng tiêu chí (b) và (c), nhưng mọi nhóm nguồn đều đã được đối chiếu ấn bản.
- 20 bản ghi XML (ATS 2025, NTM 2020) không có trang; kiểm theo chuỗi và theo mục.
- Không có lệnh `sources fetch` nào được chạy; chưa mở lại bản PDF gốc bằng trình xem bên ngoài; ảnh trang chỉ dùng cho F-tb-230/234/235.
- Kết luận về ấn bản mới dựa trên IRIS (đến 30/9/2026), Crossref và các trang nhà xuất bản đọc ngày 2/10/2026; nếu WHO ra sổ tay Module 4 ấn bản 2 hoặc NICE/BTS/BIA ra hướng dẫn chung trước 15/10/2026, cần kiểm lại.
- Phán đoán nhãn system cho hướng dẫn xuyên Đại Tây Dương (ATS/ERS/ESCMID/IDSA 2020, ATS/CDC/ERS/IDSA 2025 gán US) là của người thu thập; tôi chấp nhận vì ATS/IDSA/CDC dẫn đầu, nhưng phân tích độ nhạy theo hệ thống nên ghi rõ.
- Kiểm toán viên là AI, không phải bác sĩ: không đánh giá ý nghĩa lâm sàng của các khác biệt, chỉ đối chiếu giá trị, vị trí và ấn bản.
