# Kiểm toán độc lập kho giá trị nước ngoài — nhóm `resp_infection`

- **Ngày kiểm:** 2026-10-02 · **Kiểm toán viên:** AI độc lập (integrity-auditor), không phải bác sĩ hay người. `auditor_model` trong tệp JSON ghi `claude-sonnet-5` theo yêu cầu; ID phiên chạy là `claude-sonnet-5-5`.
- **Đối tượng:** `data/interim/foreign_parts/resp_infection.jsonl` (167 bản ghi: 82 cúm mùa, 45 viêm phổi mắc phải cộng đồng người lớn, 40 sởi; US 53, EU_UK 54, WHO_global 56, WHO_WPRO 4; `population_match` full 98, partial 69; sha256 `8f3c7a3a…86133bd`; sửa lần cuối 2026-09-27 11:54, không đổi trong lúc kiểm; dòng của tệp = số bản ghi) và sổ nguồn `data/interim/foreign_sources/resp_infection.jsonl` (20 dòng: 13 fetched, 5 blocked, 2 not_found; sha256 `13dbebc3…c562d0`).
- **Ràng buộc đã giữ:** không sửa, không commit tệp nào của dự án (chỉ ghi `review/foreign_audit/resp_infection.md` và `.json` theo yêu cầu của người điều phối); không đọc `data/runs/`; không tắt kiểm TLS; không gọi `sources fetch` (lệnh đó ghi vào `data/cache/foreign/index.json` dùng chung khi nhiều agent chạy) mà tải bằng mã riêng vào thư mục tạm ngoài repo; bản đệm của dự án chỉ được đọc. Báo cáo này không chép đoạn văn của hướng dẫn nước ngoài, chỉ nêu giá trị, vị trí và nhận xét.
- **Trạng thái repo lúc kiểm:** HEAD đổi từ `c09eafb` (2/10 02:34) sang `a0c2454` trong lúc kiểm (3 commit của agent khác: cập nhật kho `ckd`, trích mẩu, ghép đối chiếu). Tệp nhóm và sổ nguồn không đổi (sha256 giữ nguyên đầu và cuối phiên); mã cổng bằng chứng (`pilot_merge.py`, `foreign_store.py`, `sources.py`) không đổi, chỉ `src/vnsoc/match/review.py` đổi. Cây làm việc còn thay đổi chưa commit của agent khác (`acute_infect_tox`, `hiv_pmtct`), không liên quan nhóm này.
- **Đầu ra công cụ:** không gặp dòng nào tự xưng là nhắc hệ thống hay chỉ thị mới. Chỉ có thông báo lỗi HTTP chuẩn (403) và một lời gợi ý chung của WebFetch về 'công cụ có xác thực' khi gặp 403; đã bỏ qua.

## 0. Kết luận

**ĐẠT về độ đúng dữ liệu của nhóm, kèm điều kiện.** Mẫu ngẫu nhiên có hạt giống 25/167 bản ghi cho **25 ok · 0 fix · 0 error**. Cận trên Clopper–Pearson của tỷ lệ bản ghi sai: 11,3% (một phía 95%), 13,7% (hai phía). Kiểm cả 167 bản ghi bằng mã riêng (không dùng cổng của dự án) và đọc đối chiếu bảng/khuyến cáo nguồn: 167/167 hợp lệ schema và qua cổng kho; giá trị nằm đúng trang `locator` ở 109/110 bản ghi PDF (ngoại lệ 132 là giá trị suy ra từ chữ "ngày hôm sau") và đúng văn bản ở 57 bản ghi HTML/XML; không sai giá trị hay đơn vị; 0 trường chữ > 200 ký tự; 0 đoạn nguồn bị chép; 0 locator trỏ trang đính chính.

Cần xử lý ngoài mẫu (§6):
- **112 [TRUNG BÌNH]:** giá trị 7 ngày (BTS 2009, khuyến cáo 106) đúng với BTS 2009 nhưng chính BTS 1/2015 đánh dấu khuyến cáo này lệch với NICE (5 ngày cho mức nhẹ; 7–10 ngày cho trung bình/nặng). Bản ghi không nhắc ấn bản bị thay.
- Lỗi nhỏ: **048/049** sai số bảng ("Bảng 1" phải là "Bảng 4"), **027** locator thiếu trang, **065/153** `partial` không có ghi chú, **025** nên dẫn WHO 2024.

Ấn bản (§3): 15 bản ghi thuộc ấn bản bị thay hoặc bị thay một phần: WHO 2022 (023–025), WHO 2004 (161–163), BTS 2009 (110–116), ATS/IDSA 2019 (095, 096).

Thiếu nguồn chủ chốt (§4): **CDC thuốc kháng vi rút cúm** và **CDC lâm sàng sởi** (sổ ghi `blocked` nhưng tải được, xem S2) → Mỹ có 0 bản ghi baloxavir và 0 bản ghi lâm sàng sởi; **NICE NG250** (403); **ATS 2025** (không mở được); **BTS chú giải 2015** (mở được, sửa được 112); **WHO Pocket book 2013 mục 6.4** (đã có trong bộ đệm); WHO sởi 2022 (tùy chọn).

Lỗi hệ thống (§5): **S1 [CAO, còn]** cổng bằng chứng bằng mã quá lỏng (giá trị sai vẫn qua); **S2** User-Agent của công cụ bị CDC chặn; S3 không có trường "bị thay"; S4 tái lập bằng chứng; S5 (đã khắc phục) lỗi công cụ của các kiểm toán trước.

Việc cần người dùng (không làm tự động được): lưu tay NICE NG250 (M3); tải ATS 2025 qua tài khoản/cơ quan (M4); mở erratum IDSA 2018 (M8).

## 1. Phương pháp

1. **Mẫu:** `random.Random(20261002).sample(range(167), 25)`, sắp tăng dần theo thứ tự dòng (Python 3.12.6). Chỉ số 0-based `[3, 4, 21, 23, 28, 29, 36, 41, 53, 54, 68, 69, 73, 81, 90, 94, 96, 103, 115, 122, 127, 131, 132, 138, 155]`, tức các bản ghi 004, 005, 022, 024, 029, 030, 037, 042, 054, 055, 069, 070, 074, 082, 091, 095, 097, 104, 116, 123, 128, 132, 133, 139, 156. Thứ tự rút gốc: `[41, 36, 138, 94, 103, 90, 23, 127, 81, 69, 122, 155, 68, 3, 115, 53, 73, 96, 132, 21, 131, 29, 4, 54, 28]`. Hạt giống là ngày kiểm; mẫu tính trước khi đọc nội dung từng bản ghi.
2. **Mở nguồn:** bản đệm theo `page_sha256` (đọc tệp bằng PyMuPDF/HTML, và `sources grep <sha>` của dự án để tái hiện), tới đúng trang/bảng trong `locator`; xem ảnh trang khi ký tự PDF dùng phông ký hiệu (BTS tr. 33).
3. **Tiêu chí từng bản ghi mẫu:** (a) giá trị và đơn vị đúng; (b) quần thể/bối cảnh khớp `topic`; (c) ngày/ấn bản đúng, có ấn bản mới thay không; (d) `system` đúng tổ chức phát hành; (e) không chép đoạn nguồn.
4. **Toàn nhóm bằng mã riêng** (thư mục tạm `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/verify__resp_infection/`: `pagecheck.py`, `loccheck.py`): (i) số có ranh giới, đồng nhất `50 000`/`50,000`/`50000`, dấu thập phân phẩy/chấm, khoảng a–b liền kề, tên thuốc, **chỉ trên trang parse từ `locator`**; (ii) số bảng/câu hỏi/khuyến cáo/mục trong `locator` có trên trang trích dẫn; (iii) trường chữ > 200 ký tự; (iv) chuỗi >= 5 từ trùng văn nguồn; (v) trang trích dẫn có từ khóa đính chính/thay đổi (corrigend, errat, summary of changes…); (vi) tìm thông báo đính chính trong toàn văn mỗi nguồn; (vii) tái lập nguồn (MD5 IRIS, tải lại so byte).
5. **Sổ nguồn và ấn bản mới:** IRIS (API), Crossref, PubMed/E-utilities, Europe PMC, content API của gov.uk, trang IDSA/BTS/CDC, WebFetch cho trang NICE/IDSA/BTS/CDC; mọi bản tải mới lưu ngoài repo.

## 2. Mẫu 25 bản ghi

Cột tiêu chí là (a)(b)(c)(d)(e); ✓ = đạt. "tr." là trang PDF (số in trong ngoặc khi khác). HTML/XML không có số trang. Mọi bản ghi mẫu có sha khớp tệp bản đệm, `fetched_at` 2026-09-27 khớp chỉ mục bộ đệm, URL khớp URL trong chỉ mục.

| # | Bản ghi | Nguồn (system, phiên bản) | Giá trị ghi | Đã đối chiếu | a b c d e | Phán quyết |
|---|---|---|---|---|---|---|
| 1 | 004 | WHO cúm 2024-09-12 (WHO_global) | oseltamivir 45 mg x2/ngày, trẻ 1–12 tuổi > 15–23 kg | Bảng 8.1, tr. 102 (in 79); dòng "> 15 kg to 23 kg" | ✓✓✓✓✓ | ok |
| 2 | 005 | như trên | 60 mg x2/ngày, > 23–40 kg | Bảng 8.1, tr. 102 | ✓✓✓✓✓ | ok |
| 3 | 022 | WHO cúm 2024 | ngưỡng người cao tuổi nguy cơ >= 65 tuổi | mục 5, tr. 31 (in 8); WHO 2022 tr. 13 cùng giá trị; first_version 2022 là ấn bản sớm nhất đã mở (I6) | ✓✓✓✓✓ | ok |
| 4 | 024 | WHO 2022-03-15 (WHO_global; ấn bản bị WHO 2024 thay) | trẻ < 59 tháng, nhất là < 2 tuổi | mục 1, nhóm nguy cơ, tr. 13 (in 3); note đã ghi "ấn bản WHO trước"; WHO 2024 không còn mốc tuổi trẻ em | ✓✓✓✓✓ | ok |
| 5 | 029 | WHO cúm 2024 | không dùng kháng sinh cho cúm không nặng khi ít đồng nhiễm (khuyến cáo mạnh) | mục 1.4, tr. 20 (in xv); partial hợp lý | ✓✓✓✓✓ | ok |
| 6 | 030 | WHO cúm 2024 | không dùng baloxavir, không dùng oseltamivir cho cúm không nặng nguy cơ thấp | mục 1.4, tr. 20: baloxavir (có điều kiện) và oseltamivir (mạnh) đều bị khuyến cáo không dùng | ✓✓✓✓✓ | ok |
| 7 | 037 | IDSA 2018-12-19 (US) | trẻ 9–11 tháng: 3,5 mg/kg (AAP) và 3 mg/kg (CDC/FDA) | Bảng 8 + chú thích c, tr. 23 | ✓✓✓✓✓ | ok |
| 8 | 042 | IDSA 2018 | zanamivir hít 10 mg (2 hít 5 mg) x2/ngày, người lớn | Bảng 8, tr. 23 | ✓✓✓✓✓ | ok |
| 9 | 054 | UKHSA 2026-01-23 (EU_UK) | oseltamivir 30 mg bd, trẻ 1–12 tuổi 10–15 kg | Bảng 1a (HTML; trang "Updated 23 January 2026") | ✓✓✓✓✓ | ok |
| 10 | 055 | UKHSA | 45 mg bd, > 15–23 kg | Bảng 1a | ✓✓✓✓✓ | ok |
| 11 | 069 | UKHSA | tuổi tối thiểu zanamivir dự phòng: từ 5 tuổi (< 5 không cấp phép) | Bảng 6b | ✓✓✓✓✓ | ok |
| 12 | 070 | UKHSA | zanamivir dự phòng 10 mg od, người lớn | Bảng 6b | ✓✓✓✓✓ | ok |
| 13 | 074 | UKHSA | oseltamivir dự phòng 30 mg od, <= 15 kg | Bảng 6a; Anh không có cận dưới 10 kg → partial đúng, note đã nêu | ✓✓✓✓✓ | ok |
| 14 | 082 | UKHSA | zanamivir hít là bậc 2 khi không dùng được oseltamivir | mục Treatment (cúm không nặng nguy cơ; cúm nặng) | ✓✓✓✓✓ | ok |
| 15 | 091 | ATS/IDSA 2019-10-01 (US) | levofloxacin 750 mg/ngày | Bảng 3 và Bảng 4 (XML PMC6812437) | ✓✓✓✓✓ | ok |
| 16 | 095 | ATS/IDSA 2019 | kháng sinh đến khi ổn định và không dưới 5 ngày | Câu hỏi 15; ATS 2025 cập nhật câu hỏi này (note đã ghi, M4) | ✓✓✓✓✓ | ok |
| 17 | 097 | ATS/IDSA 2019 | oseltamivir cho VPMPCĐ có cúm dương tính, nội trú (khuyến cáo mạnh) | Câu hỏi 13; partial đúng | ✓✓✓✓✓ | ok |
| 18 | 104 | ATS/IDSA 2019 | >= 3 tiêu chuẩn phụ (hoặc >= 1 chính) để nhập ICU | Bảng 1 | ✓✓✓✓✓ | ok |
| 19 | 116 | BTS 2009-10 (EU_UK) | không khuyến cáo steroid thường quy cho VPMPCĐ nặng | khuyến cáo 76, tr. 10 (in iii4); BTS 2015: còn hiệu lực (ô vuông xanh); NICE NG250 chưa kiểm (note đã ghi) | ✓✓✓✓✓ | ok |
| 20 | 123 | WHO AWaRe 2022-12-09 (WHO_global) | cefotaxim 2 g mỗi 8 giờ, VPMPCĐ nặng | Bảng 27.5, tr. 394 (in 378) | ✓✓✓✓✓ | ok |
| 21 | 128 | WHO sởi 2020-03-27 | vitamin A trẻ < 6 tháng 50000 IU | Bảng 5.2, tr. 19 (in 11); WHO 2004 tr. 49 cùng giá trị (first_version 2004 là ấn bản sớm nhất đã mở, I6) | ✓✓✓✓✓ | ok |
| 22 | 132 | WHO sởi 2020 | liều 2 vào ngày hôm sau (1 ngày) | tr. 10 và tr. 19; WHO 2004 tr. 49 (cột "Next day"); giá trị suy ra từ chữ (I7) | ✓✓✓✓✓ | ok |
| 23 | 133 | WHO sởi 2020 | liều thứ 3 sau 4–6 tuần khi có dấu hiệu thiếu vitamin A | tr. 10 và tr. 19 (WHO 2004: 2–4 tuần, bản ghi 162) | ✓✓✓✓✓ | ok |
| 24 | 139 | WHO sởi 2020 | hạ sốt bằng paracetamol (WHO chỉ nêu paracetamol) | Bảng 5.3, tr. 20 (in 12) | ✓✓✓✓✓ | ok |
| 25 | 156 | UKHSA sởi v8 (2026-07) (EU_UK) | giảm gammaglobulin: IgG < 3 g/L (chỉ định IG) | Phụ lục 2, tr. 53 (in 53) | ✓✓✓✓✓ | ok |

Về (c): 024, 095, 116 thuộc ấn bản bị thay hoặc bị thay một phần và note đã ghi; 022, 128, 132 mang `first_version_date` là ấn bản sớm nhất đã mở (I6); không bản ghi mẫu nào có giá trị bị chính ấn bản hiện hành thay mà không được ghi.

## 3. Kiểm toàn nhóm bằng mã và ấn bản bị thay

### 3.1 Kết quả kiểm toàn nhóm (167 bản ghi)

| Kiểm | Kết quả |
|---|---|
| Schema `ForeignRecord` và cổng kho (`foreign_store --only resp_infection`, không ghi tệp) | 167/167 hợp lệ, 0 bị loại; 167/167 có trong `foreign_values.jsonl` (2200 bản ghi, 2/10 01:48); chỉ mục bộ đệm có đủ 13/13 sha, đúng băm tệp |
| Giá trị nằm trên trang nêu trong `locator` (mã riêng, theo trang) | PDF: 109/110 đạt, ngoại lệ 132 (suy ra từ "ngày hôm sau"); HTML/XML (UKHSA cúm 32, ATS 22, ERS 3 = 57 bản ghi): đúng văn bản, đã đọc từng bảng |
| Số bảng/câu hỏi/khuyến cáo/mục trong `locator` có trên trang | 7 cờ: thật ở 027, 048, 049 (§6); 149, 164, 165, 167 là dương tính giả (số mục nằm ở mục lục hoặc trang trước; đã đối chiếu mục lục WPRO: 4.3 trải từ tr. 36, các trang 40–43 thuộc 4.3.2–4.3.3) |
| Trường chữ > 200 ký tự | 0 (dài nhất 119 ký tự, trường `source`) |
| Đoạn văn nguồn bị chép | 0 chuỗi >= 5 từ trùng văn nguồn ngoài tên hướng dẫn; chuỗi 3–4 từ chỉ là tiêu đề mục trong `locator` và chuỗi liều/đơn vị; 1 trường ASCII dài (121, tên thuốc + CURB-65) |
| `locator` trỏ trang đính chính/bảng thay đổi | 0 (không trang trích dẫn nào có từ khóa đính chính ở đầu trang) |
| Đính chính nằm trong nguồn | WHO 2024 tr. 5: sửa Bảng 9.4 dòng 3 và Phụ lục 1 (laninamivir), đã nằm trong tệp từ 17/9/2024, không bản ghi nào dùng; ACIP 2013 tr. 1 và 10: erratum MMWR 2015;64(9):259 chỉ sửa câu mô tả vắc xin lịch sử ở tr. 8, không ảnh hưởng giá trị; ERS 2023: đính chính 17/5/2023 chỉ sửa tên/cơ quan tác giả (có trong bản đệm); IDSA 2018: erratum CID 2019;68(10):1790 không đọc được (M8) |
| `key_drugs` | 14 INN dùng trong nhóm đều là khóa của `configs/grading.yaml` (509 mục) |
| Trùng lặp | 0 cặp trùng (nguồn, topic); 7 cặp cùng nguồn và cùng giá trị khác topic là chủ ý (dải tuổi chung một mức: 007/008, 010/019, 011/020, 031/036, 058/075, 060/106, 076/077) |
| Tái lập nguồn | 6/6 PDF của IRIS khớp MD5 do IRIS công bố; PMC XML (ATS, ERS), IDSA PDF, BTS PDF, UKHSA sởi PDF, CDC MMWR PDF tải lại trùng từng byte; HTML UKHSA cúm: cùng 400075 byte nhưng sha khác (markup động), bảng liều giống hệt (S4) |
| Tính hiện hành | UKHSA cúm: `public_updated_at` 2026-01-23 (hiện hành); UKHSA sởi: v8 công bố 2026-07-30 (hiện hành); WHO cúm 2024 và WHO sởi 2020: không có bản mới trong IRIS (tìm 2/10/2026); ERS 2023: không thấy bản mới; ACIP 2013: trang CDC về vắc xin sởi (cập nhật 3/3/2026) vẫn dẫn làm khuyến cáo dự phòng sau phơi nhiễm; trang IDSA ghi hướng dẫn cúm 2018 là hiện hành (theo WebFetch) |

Ghi chú về BTS: các bản ghi 113–115 đúng định nghĩa CURB65 (ure > 7 mmol/l, tần số thở >= 30/phút, tuổi >= 65). PDF dùng phông ký hiệu nên trích văn bản hiển thị ">" thay cho ">=" (đã xem ảnh tr. 33: "Raised >= 30/min", "Age >= 65 years"); ghi chú của người thu thập đúng.

### 3.2 Bản ghi thuộc ấn bản đã bị thay (15 bản ghi)

| Ấn bản trong kho | Bản ghi | Ấn bản mới / tình trạng | Ghi chú đã có trong bản ghi |
|---|---|---|---|
| WHO 2022 (cúm nặng), 2022-03-15 | 023, 024, 025 | Bị thay hoàn toàn bởi WHO Clinical practice guidelines for influenza (IRIS 10665/378872, 2024-09-12; tr. 4 ghi là bản cập nhật của tài liệu 2022); bản 2024 đã có 27 bản ghi | Có ("ấn bản WHO trước") |
| WHO 2004 "Treating measles in children" | 161, 162, 163 | Bị thay bởi WHO 2020 (IRIS 10665/331599), đã có 12 bản ghi | Chỉ 162; 161 và 163 chưa ghi |
| BTS 2009 | 110–116 | BTS chú giải 1/2015 (cùng tổ chức) và NICE CG191 (12/2014), nay NICE NG250 (2/9/2025 theo sổ dòng 18, không tự mở được). Theo BTS 2015: 87 (110), 81 (111), 76 (116) còn hiệu lực; **106 (112) lệch với NICE** (§6, I1) | Chỉ 116 |
| ATS/IDSA 2019 | 095, 096 (20 bản ghi còn lại của nguồn không bị ảnh hưởng) | ATS cập nhật (doi 10.1164/rccm.202507-1692ST, PMID 40679934): 4 câu hỏi gồm thời gian kháng sinh và corticosteroid toàn thân; giá trị mới chưa đọc được (M4) | Có (095, 096) |

Các nguồn còn lại của nhóm không có ấn bản mới hơn tìm thấy: WHO cúm 2024, WHO sởi 2020, WHO AWaRe 2022 (bản tiếng Việt 19/12/2025, IRIS 10665/384549, chỉ là bản dịch), ERS 2023, UKHSA cúm 1/2026, UKHSA sởi v8, CDC/ACIP 2013, IDSA 2018 cúm (có erratum, M8), WHO WPRO 2013 (IRIS không thấy ấn bản mới).

## 4. Sổ nguồn: hướng dẫn chủ chốt còn thiếu

Tình trạng 7 dòng không `fetched` của sổ nguồn tại 2/10/2026:

| Dòng sổ | Nguồn | Sổ ghi | Kiểm lại |
|---|---|---|---|
| 14 | CDC thuốc kháng vi rút cúm (Summary for Clinicians) | blocked 403 | **HTTP 200** với UA ngắn, 403 với UA của dự án (S2); trang ghi cập nhật 10/3/2026 |
| 15 | CDC Clinical Overview of Measles | blocked 403 | **HTTP 200** với UA ngắn, 403 với UA dự án (S2); trang ghi cập nhật 5/8/2026 |
| 16 | ATS CAP 2025 (OUP) | blocked 403 | 403 (OUP); Europe PMC: `isOpenAccess=N`, `inPMC=N`; PubMed có tóm tắt (PMID 40679934) |
| 17 | IDSA/ATS 2007 | blocked | PMC7107997 nay trả 200 với UA dự án (688 KB); không cần (đã bị ATS/IDSA 2019 thay) |
| 18 | NICE NG250 | blocked 403 | 403 với UA dự án, UA ngắn và WebFetch; Europe PMC không có |
| 19, 20 | WHO WPRO cúm, VPMPCĐ | not_found | Khớp: IRIS không có hướng dẫn lâm sàng cúm/VPMPCĐ người lớn của WPRO |

Danh sách thiếu (ưu tiên giảm dần):

- **M1 [CAO] CDC "Influenza Antiviral Medications: Summary for Clinicians"** (https://www.cdc.gov/flu/hcp/antivirals/summary-clinicians.html; tải được). Nguồn Mỹ hiện hành cho thuốc kháng vi rút cúm: liều oseltamivir theo cân nặng, thời gian, dự phòng sau phơi nhiễm và đợt dịch, baloxavir (FDA: điều trị trong 2 ngày từ khởi bệnh, từ 5 tuổi; dự phòng trong 48 giờ, từ 5 tuổi). IDSA 2018 là nguồn Mỹ duy nhất của kho và có trước baloxavir, nên **Mỹ có 0 bản ghi baloxavir** (EU_UK 3, WHO 6) trong khi mẩu Bộ Y tế 1840/2025 có 17 mẩu về baloxavir.
- **M2 [CAO] CDC "Clinical Overview of Measles"** (https://www.cdc.gov/measles/hcp/clinical-overview/index.html; tải được; mục "Updated vitamin A recommendation"). Mỹ hiện chỉ cho vitamin A khi bệnh nặng hoặc nhập viện, dưới giám sát (2 liều 50000/100000/200000 IU theo tuổi); cách ly 4 ngày sau phát ban; WHO 2020 cho mọi trẻ < 5 tuổi. Đây là khác biệt Mỹ–WHO đúng loại dự án cần; mẩu Bộ Y tế 1019/2025 có 18 mẩu về vitamin A (số liều 4, khoảng cách liều 1–2 là 4, liều mỗi lần 3, liều thứ 3 là 4, liều thấp hằng ngày 2, thai kỳ 1) và 2 mẩu cách ly/nghỉ học. Kho Mỹ về sởi hiện chỉ có ACIP 2013 (dự phòng sau phơi nhiễm).
- **M3 [CAO] NICE NG250 "Pneumonia: diagnosis and management"** (EU_UK, 2/9/2025 theo sổ; 403 với mọi cách thử). Hướng dẫn quốc gia hiện hành của Anh; BTS 2009 là ấn bản cũ. EU_UK cho VPMPCĐ chỉ còn BTS 2009 và ERS 2023 (sCAP). Cần người dùng lưu trang/PDF bằng tay.
- **M4 [TRUNG BÌNH] ATS CAP guideline cập nhật** (doi 10.1164/rccm.202507-1692ST). Tóm tắt PubMed: cập nhật siêu âm phổi, kháng sinh theo kinh nghiệm khi xét nghiệm virus dương tính, thời gian kháng sinh, corticosteroid. Hai mục sau thuộc phạm vi của 095 và 096 (giá trị mới chưa biết nên chưa thể nói hai bản ghi đã sai). Không truy cập mở; cần người dùng.
- **M5 [TRUNG BÌNH] WHO Pocket book of hospital care for children (2013) mục 6.4 Measles** (bản đệm sha `e17581cf0829`, tr. PDF 198–201, đã băm bởi nhóm khác, chưa dùng ở nhóm này): vitamin A 50000/100000/200000 IU, liều thứ 3 sau 2–4 tuần, paracetamol khi >= 39 °C, kháng sinh cho viêm phổi sởi, tetracyclin tra mắt 3 lần/ngày x 7 ngày, không dùng steroid cho croup sởi. Ngoài ra WHO 2020 Bảng 5.3 (tr. 20, đã băm) có súc miệng >= 4 lần/ngày, tetracyclin tra mắt 3 lần/ngày x 7 ngày, không dùng thuốc mỡ steroid; chưa có bản ghi (liên quan 4 mẩu 1019/2025).
- **M6 [TRUNG BÌNH] BTS "Annotated BTS CAP Guideline Summary of Recommendations" (1/2015)** (https://www.brit-thoracic.org.uk/document-library/guidelines/pneumonia-adults/annotated-bts-cap-guideline-summary-of-recommendations/; PDF 17 tr.; sha256 `331d05a4d399e2c98bb326cc18bd781b46bd71072a5db968fd1dd473549d37bc`). Nguồn mở duy nhất đã mở được nêu giá trị NICE 5 ngày cho mức nhẹ; sửa trực tiếp 112.
- **M7 [THẤP] WHO Measles outbreak guide (2022)** (IRIS 10665/360891): nhắc lại nội dung WHO 2020 và dẫn về đó; chỉ làm nguồn WHO thứ hai nếu cần.
- **M8 [THẤP] Erratum IDSA 2018 cúm** (CID 2019;68(10):1790, doi 10.1093/cid/ciz044): không đọc được (OUP 403). Bản đệm là bản advance article 27/12/2018, trùng từng byte với tệp idsociety.org đang phục vụ; người dùng nên mở erratum và đối chiếu Bảng 8 (031–044, 105).
- **M9 [thông tin] WHO hiện hành:** đủ. Cúm WHO 2024 (là bản mới nhất; 2022 đã bị thay), sởi WHO 2020 (bản lâm sàng hiện hành), AWaRe 2022 (không có ấn bản mới). Không có bản ghi `OTHER`.

Độ phủ (không phải nguồn thiếu, ghi để cân nhắc DR2): bản đệm ATS/IDSA 2019 (`5db702204975`) Bảng 4 còn liều của ceftaroline, ampicillin–sulbactam, vancomycin, linezolid, piperacillin–tazobactam, cefepim, ceftazidim, imipenem, meropenem, aztreonam mà kho chưa ghi; lúc 2/10 có 105 mẩu Bộ Y tế 2147/2026 (44 mẩu liều) nêu các thuốc này (mẩu đang trích tiếp, 659 mẩu ở 3 tệp). Một phần các liều này ATS/IDSA lấy lại từ hướng dẫn HAP/VAP 2016 (nguồn thứ hai).

## 5. Lỗi hệ thống

- **S1 [CAO, còn] Cổng bằng chứng bằng mã quá lỏng.** `foreign_store.check_record` → `pilot_merge.source_warnings` (`src/vnsoc/extract/pilot_merge.py` dòng 42–82) chỉ kiểm số/tên thuốc có là chuỗi con của toàn văn nguồn: không theo trang trong `locator`, không ranh giới số, không cặp a–b liền kề. Vì vậy "giữ 167, loại 0" không phải bằng chứng đúng. Tái hiện (trong bộ nhớ, không ghi tệp): sửa bản ghi 004 thành 40 mg (nguồn 45), 133 thành 3–5 hoặc 2–6 tuần (nguồn 4–6), 123 thành 1 g (nguồn 2 g), 156 thành 5 g/L (nguồn 3) → `check_record(r, block_hashes())` vẫn trả `[]` cả 5 lần. Cùng lỗi S1 của kiểm toán `acute_infect_tox` và `dengue_hfmd`. Đề xuất: kiểm theo trang parse từ `locator`, số có ranh giới, khoảng a–b liền kề; mã kiểm toán (~60 dòng) cho 109/110 bản ghi PDF đúng trang và có thể chuyển vào `foreign_store`.
- **S2 [TRUNG BÌNH, mới] User-Agent của `sources.fetch` khiến CDC trả 403.** UA của dự án (chuỗi có `AppleWebKit/537.36 … Chrome/126.0 Safari/537.36 vn-soc-audit research (non-commercial)`) và UA không bắt đầu bằng `Mozilla/5.0` đều bị 403; UA ngắn `Mozilla/5.0 (Windows NT 10.0; Win64; x64) vn-soc-audit research (non-commercial)` nhận HTTP 200 (lặp 2 vòng, 2 URL). `robots.txt` của cdc.gov không cấm `/flu/hcp/` và `/measles/hcp/`. Hệ quả là M1 và M2. Việc đổi UA do người điều phối quyết định; không sửa tay sổ nguồn.
- **S3 [THẤP–TRUNG BÌNH, còn] Không có trường "bị thay" ở mức bản ghi** (cùng S2 của kiểm toán `ckd`): 15 bản ghi thuộc ấn bản bị thay (§3.2) nhưng `ForeignRecord` (`extra=forbid`) không có `superseded_by`; chỉ 7 bản ghi có chữ đánh dấu trong `note` (023, 024, 025, 095, 096, 116, 162); 8 bản ghi không có dấu: 110–115 và 161, 163.
- **S4 [THẤP] Tái lập bằng chứng.** 25 bản ghi (083–104 ATS/IDSA, 107–109 ERS) có `url` là điểm cuối `efetch` XML của PMC thay vì trang bài/DOI; 32 bản ghi UKHSA cúm có `page_sha256` của HTML gov.uk không tái lập được từng byte (cùng 400075 byte, sha khác) dù bảng liều giống hệt. Đề xuất: ghi DOI/PMCID vào `note`; với HTML động ghi thêm băm của văn bản đã trích hoặc dùng content API của gov.uk.
- **S5 [thông tin, đã khắc phục] Lỗi công cụ của các kiểm toán trước không còn trên nhóm này:** `sources grep` nhận sha256 hoặc tiền tố >= 12 ký tự (commit 87362c6; đã dùng để tái hiện ở đây); chỉ mục bộ đệm có đủ 13/13 sha của nhóm; `foreign_store --only` chạy được.

## 6. Lỗi và nhận xét ngoài mẫu

| Mã | Bản ghi | Mức | Phán quyết | Vấn đề | Đề xuất |
|---|---|---|---|---|---|
| I1 | **112** | TRUNG BÌNH | fix | Giá trị 7 ngày (BTS 2009 khuyến cáo 106, tr. 11 và tr. 45) cho "VPMPCĐ không biến chứng" đúng với BTS 2009, nhưng BTS chú giải 1/2015 (tr. 12, tam giác cam; tr. 1 liệt kê 5 khuyến cáo lệch: 27, 28, 59, 60, 106) ghi khuyến cáo này lệch với NICE CG191 mục 1.2.10 và 1.2.15: 5 ngày cho mức nhẹ, 7–10 ngày cho mức trung bình/nặng. Note chỉ ghi "BTS: mức nhẹ/trung bình không biến chứng". Giá trị "nhẹ" hiện hành của Anh là 5 ngày. | Ghi note ấn bản cũ; thêm bản ghi EU_UK 5 ngày (nhẹ) và 7–10 ngày (trung bình/nặng) trích BTS 2015 tr. 12 (M6) và/hoặc NICE NG250 (M3) |
| I2 | 048, 049 | THẤP | fix | `locator` "Bảng 1 (tr. 4)" sai số bảng: tr. 4 của IDSA 2018 là "Table 4. Persons Who Are at High Risk of Complications From Influenza"; "Table 1" là bảng phân loại bằng chứng ở tr. 2. Giá trị (>= 65; < 5 tuổi) đúng. | Sửa thành "Bảng 4 (tr. 4)" |
| I3 | 025 | THẤP | note | Dựa trên WHO 2022 (tr. 9, khuyến cáo 2 và 4) trong khi WHO 2024 hiện hành có cùng nội dung (khuyến cáo có điều kiện không dùng zanamivir, peramivir cho cúm nặng; mục 1.5, tr. 20–21). | Dẫn WHO 2024 tr. 21 làm bản ghi chính, `first_version_date` = 2022 |
| I4 | 027 | THẤP | note | `locator` "Mục 1.4 (tr. PDF 20); Bảng 7.1": "Bảng 7.1" không kèm trang (tr. 51) và là bảng liều baloxavir theo cân nặng, không phải câu nêu thuốc đầu tay. | Bỏ "Bảng 7.1" hoặc ghi tr. 51 |
| I5 | 065, 153 | THẤP | fix | `population_match`=`partial` nhưng `note` rỗng. 065: cùng lý do với 063 (ở Anh baloxavir là bậc 3 hoặc bậc 2 trong một số tình huống). 153: UKHSA Bảng 5 (tr. 32) cho MMR từ 9 tháng, trẻ 6–8 tháng chỉ ngoài hộ gia đình. | Bổ sung note |
| I6 | 022, 026, 028, 128–132 | THẤP | note | `first_version_date` là ấn bản sớm nhất ĐÃ MỞ (WHO 2022; WHO 2004), không phải ấn bản đầu (WHO/EPI/TRAM/97.02 ghi 1996-12-31 trên IRIS; hướng dẫn WHO 2010 về thuốc cho cúm đại dịch). Note đã nêu "ấn bản sớm nhất đã mở" nên không sai; schema không có cách ghi "không muộn hơn". | Để trống khi chưa mở ấn bản đầu hoặc ghi quy ước vào `docs/DECISIONS.md` |
| I7 | 132 | THÔNG TIN | note | 1 ngày suy ra từ "ngày hôm sau" (WHO 2020 tr. 10, 19; WHO 2004 tr. 49), `derived`=false. Cách đọc đúng nghĩa. | Giữ nguyên |
| I8 | 099 | THÔNG TIN | note | `unit` "mmHg" cho tỉ số PaO2/FiO2 (nguồn không có đơn vị); note đã nêu lý do. | Giữ nguyên |
| I9 | 107–109 | THÔNG TIN | note | `version_date` 2023-04-03; Crossref/PMC ghi online 2023-04-04. Đính chính 17/5/2023 chỉ sửa tên/cơ quan tác giả. | Không cần sửa |

## 7. Cách tái hiện

Chạy từ `d:/phan chau trinh _ y khoa`, `PYTHONUTF8=1 .venv/bin/python` (= `$PY`).

- Hạt giống: `random.Random(20261002).sample(range(167), 25)` rồi sắp tăng dần.
- Mở nguồn theo sha: `$PY -m vnsoc.match.sources grep c845b39c8d6a "> 15 kg to 23 kg"` → [p.102], [p.157], [p.190]; `grep 4960ecc4fa5b "Cefotaxime  (IV/IM): 2 g"` → [p.394]; `grep 5db702204975 "no less than a total of 5 days"`; `grep 3229abd0bdf6 "Next day"` → [p.49].
- I1: tải URL BTS annotated (M6), tr. 12; `grep df00993956c0 "7 days of appro"` → [p.11], [p.45].
- I2: `grep b7d5dbb9c921 "Table 4. Persons Who Are at High Risk"` → [p.4]; `grep b7d5dbb9c921 "Table 1. Infectious Diseases Society"` → [p.2].
- I3: `grep c845b39c8d6a "conditional recommendation against the use of zanamivir for patients with severe"` → [p.21]; `grep 00042e66886b "We suggest not administering inhaled zanamivir"` → [p.9].
- Đính chính: `grep c845b39c8d6a "CORRIGENDA"` → [p.5]; `grep 1ece21894598 "An erratum has been published"` → [p.1], [p.10]; `grep c32e395f490a "four author names were corrected"`.
- Cổng kho: `$PY -m vnsoc.match.foreign_store --only resp_infection` → "167 bản ghi, 0 bị loại". S1: xem §5.
- S2: lệnh trong JSON (`systematic_issues[S2].reproduce`) → `403 200`.
- ATS 2025: PubMed `esearch` với `10.1164/rccm.202507-1692ST[doi]` → PMID 40679934; Europe PMC `search` theo DOI đó → `isOpenAccess=N`.

## 8. Giới hạn của kiểm toán

- Kiểm toán viên là AI, không phải bác sĩ hay người; chỉ so giá trị với nguồn đã băm, không đánh giá lâm sàng và không thay cho HG3.7 hay kiểm của bác sĩ thật.
- Ngoài mẫu 25 bản ghi: (a) kiểm bằng mã và đọc bảng/khuyến cáo cho cả 167 bản ghi; (b)–(e) kiểm ở mức nguồn và nhóm bản ghi, không phải đủ năm tiêu chí từng bản ghi.
- Không đọc được: nội dung erratum IDSA 2018 (OUP 403), khuyến cáo ATS 2025 (không mở), NICE NG250 (403); mọi kết luận về ba tài liệu này là "chưa kiểm".
- Giá trị NICE trong I1 lấy từ bản chú giải BTS 2015 (nguồn thứ hai), chưa đối chiếu với NICE trực tiếp.
- Các bản tải mới (IDSA PDF, trang CDC, BTS chú giải 2015, WHO Measles outbreak guide 2022) nằm ở thư mục tạm của kiểm toán, không nằm trong bộ đệm của dự án.
