# Kiểm toán độc lập kho giá trị nước ngoài — nhóm `acute_infect_tox`

- **Ngày kiểm:** 2026-10-02 · **Kiểm toán viên:** AI độc lập (integrity-auditor). `auditor_model` trong file JSON ghi `claude-sonnet-5` theo yêu cầu; ID phiên chạy là `claude-sonnet-5-5`.
- **Đối tượng:** `data/interim/foreign_parts/acute_infect_tox.jsonl` (202 bản ghi; sha256 `0e78591f…8ed630`; sửa lần cuối 2026-10-01 02:24) và sổ nguồn `data/interim/foreign_sources/acute_infect_tox.jsonl` (41 dòng; sha256 `84d5a9a2…8dd5`).
- **Ràng buộc đã giữ:** không sửa, không commit file nào của người thu thập; không đọc `data/runs/`; không gọi `vnsoc.match.sources fetch` (lệnh đó ghi vào `data/cache/foreign/index.json` dùng chung, xem S2); tra cứu trực tuyến bằng mã riêng, chỉ đọc; chỉ ghi hai file `review/foreign_audit/acute_infect_tox.md` và `.json`. Báo cáo này không chép đoạn văn của hướng dẫn nước ngoài, chỉ nêu giá trị, vị trí và nhận xét.

## 0. Kết luận

**ĐẠT về độ đúng dữ liệu của nhóm.** Mẫu ngẫu nhiên có hạt giống 25/202 bản ghi cho **25 ok · 0 fix · 0 error**. Cận trên Clopper–Pearson một phía 95% của tỷ lệ bản ghi sai là 11,3% (hai phía 13,7%). Rà phụ cả 202 bản ghi bằng mã (§3) không thấy thêm giá trị, đơn vị hay trang sai. Lưu ý mức kiểm: đối chiếu đầy đủ năm tiêu chí (a)–(e) chỉ làm cho 25 bản ghi mẫu; 177 bản ghi còn lại được kiểm bằng mã theo trang và đọc đoạn ngữ cảnh quanh số, không thay thế kiểm đầy đủ.

Ngoài mẫu có 3 điểm cần sửa (§7): **F-…-124** dùng SSC 2021 đã bị SSC 2026 thay; **067** ghi sai số trang ở note; **073–076** nên đánh `population_match=partial`.

Ba **lỗi hệ thống** cần xử lý trước đóng băng kho 15/10 (§6):
- **S1:** cổng bằng chứng bằng mã lỏng đến mức giá trị sai vẫn qua (đã tái hiện).
- **S2:** chỉ mục bộ đệm mất mục, 117 bản ghi của 4 nhóm khác đang bị loại dù tệp vẫn còn (ngoài nhóm này; sửa được, không mất dữ liệu).
- **S3:** ánh xạ nhóm theo văn bản làm ≥ 125 mẩu của 5642/2015 (cúm, sốt rét, viêm màng não tăng bạch cầu ái toan) không có ứng viên đúng.

Thiếu nguồn chủ chốt: §5. Điểm nổi bật: 69% bản ghi là WHO (140/202), US 9 và EU_UK 26; 10/15 nhóm bệnh không có cả US lẫn EU_UK; sốt mò 0 bản ghi; nhiễm khuẩn huyết dùng ấn bản đã bị thay.

## 1. Phương pháp

1. **Mẫu:** `random.Random(20261002).sample(range(202), 25)`, sắp tăng dần (Python 3.12.6). Chỉ số 0-based: `[3, 21, 23, 36, 41, 53, 68, 69, 73, 81, 90, 94, 96, 103, 115, 122, 127, 132, 138, 155, 156, 166, 173, 174, 179]`, tức các bản ghi 004, 022, 024, 037, 042, 054, 069, 070, 074, 082, 091, 095, 097, 104, 116, 123, 128, 133, 139, 156, 157, 167, 174, 175, 180. Hạt giống là ngày kiểm; mẫu được rút trước khi xem nội dung các bản ghi (trước đó chỉ xem số lượng, phân bố bệnh và nguồn, và bản ghi đầu tiên).
2. **Mở bản đệm theo `page_sha256`** bằng `vnsoc.match.sources.cached_text(sha)` và `grep(text, needle)`. CLI `… sources grep <sha>` ghi trong prompt không chạy được với sha (xem S5). Với bảng mà lớp chữ lỗi (WHO 2003), render trang bằng PyMuPDF và đọc ảnh.
3. **Từng bản ghi mẫu:** (a) giá trị và đơn vị trên đúng trang `locator` (số trang PDF và số in); (b) quần thể, bối cảnh khớp `topic`; (c) ngày, phiên bản, có ấn bản mới hơn không (RCUK, IRIS, Europe PMC, gov.uk, WebFetch); (d) `system` khớp tổ chức phát hành; (e) không chép đoạn nguồn (so n-gram ≥ 5 từ với văn bản nguồn).
4. **Toàn bộ 202 bản ghi bằng mã:** schema, độ dài chữ, khớp sha–URL–ngày tải, số theo trang, chép đoạn, `first_version_date`, cờ `derived`, INN.
5. **Sổ nguồn:** đối chiếu chỉ mục bộ đệm, tra IRIS, Europe PMC, gov.uk và trang chính thức của tổ chức phát hành để xem có ấn bản mới hơn hoặc nguồn chủ chốt bị thiếu không.

## 2. Mẫu 25 bản ghi

Ký hiệu ✓ = đạt. Cột tiêu chí là (a)(b)(c)(d)(e). "PDF tr." là chỉ số trang trong tệp PDF; số in ghi trong ngoặc. Mọi bản ghi mẫu có `fetched_at`, URL và sha khớp chỉ mục bộ đệm.

| # | Bản ghi | Nguồn (system, phiên bản) | Giá trị ghi | Đã đối chiếu | a b c d e | Phán quyết |
|---|---|---|---|---|---|---|
| 1 | 004 | RCUK 2021 (EU_UK) | nhũ nhi < 6 tháng: 100–150 µg IM | PDF tr.29 bảng liều; tr.9 nêu đây là liều mới của bản 2021; bản 2008 tr.22 là 150 µg đúng như note; trang RCUK (2/10/2026) ghi bản gần nhất 5/2021 | ✓✓✓✓✓ | ok |
| 2 | 022 | WAO 2020 (OTHER) | nhũ nhi < 10 kg: 0,01 mg/kg | Bảng 6 trong PMC7607509 (XML, không có trang); không có bản WAO mới hơn trong Europe PMC 2021–2026 | ✓✓✓✓✓ | ok |
| 3 | 024 | AAAAI/ACAAI 2023 (US) | người lớn: 0,5 mg (0,01 mg/kg, tối đa 0,5 mg) | PDF tr.4, 19, 31; bản in-press, đã đăng online 2023-12-18 (Europe PMC) | ✓✓✓✓✓ | ok (góp ý 1) |
| 4 | 037 | WHO Model Formulary 2008 (WHO_global, 2009) | trẻ 6–12 tuổi: hydrocortison TM chậm 100 mg | PDF tr.60 (in 50) bước 2 xử trí phản vệ | ✓✓✓✓✓ | ok |
| 5 | 042 | WHO Pocket Book 2013 (WHO_global) | 20 ml/kg dịch nhanh (phản vệ nặng, trẻ em) | PDF tr.133 (in 109) §4.6.4; `partial` hợp lý (nguồn nói phản vệ chung, không riêng ong đốt) | ✓✓✓✓✓ | ok |
| 6 | 054 | WHO Technical Note tetanus 2010-01 (WHO_global) | Mg máu ≤ 4 mmol/L | PDF tr.5: 4 mmol/L là cận trên khoảng điều trị (mất phản xạ gân bánh chè); MoH là 2–4 mmol/L | ✓✓✓✓✓ | ok (góp ý 2) |
| 7 | 069 | WHO typhoid 2003-05 (WHO_global) | chưa biến chứng, chủng nhạy: 5–7 ngày | PDF tr.29 (in 20) Bảng 1, đọc từ ảnh trang (lớp chữ bảng lỗi); chú thích 3 ngày khi có dịch đúng như note; ngày in 5/2003 | ✓✓✓✓✓ | ok (góp ý 3) |
| 8 | 070 | WHO typhoid 2003-05 | thể nặng: fluoroquinolon 10–14 ngày | PDF tr.32 (in 23) Bảng 2 (ảnh); tr.31 nêu tối thiểu 10 ngày | ✓✓✓✓✓ | ok (góp ý 3) |
| 9 | 074 | WHO typhoid 2003-05 | dexamethason liều đầu truyền 30 phút | PDF tr.31 (in 22) §3.3; 3 mg/kg rồi 1 mg/kg mỗi 6 giờ thêm 7 lần | ✓✓✓✓✓ | ok (góp ý 4) |
| 10 | 082 | WHO Pocket Book 2013 | trẻ em: fluoroquinolon đầu tay 7–10 ngày | PDF tr.205 (in 181) §6.6 (mục lục tr.9 xác nhận số mục) | ✓✓✓✓✓ | ok |
| 11 | 091 | WHO meningitis 2025-04-04 (WHO_global) | phế cầu: 10–14 ngày | PDF tr.69 (in 43) Bảng 3.2; ngày khớp IRIS (PDF chỉ in © 2025) | ✓✓✓✓✓ | ok |
| 12 | 095 | WHO meningitis 2025-04-04 | theo kinh nghiệm: ceftriaxone, cefotaxime | PDF tr.18 (xvi); ceftriaxone ưu tiên khi có dịch đúng như note | ✓✓✓✓✓ | ok |
| 13 | 097 | WHO practical manual 2026-05-25 | ceftriaxone 2 g (trẻ em 50 mg/kg) mỗi 12 giờ | PDF tr.42 (in 31) Hình 12; ngày khớp IRIS | ✓✓✓✓✓ | ok |
| 14 | 104 | WHO AWaRe book 2022-12-09 | phế cầu xác định: 10–14 ngày | PDF tr.363 (in 347) chương 26; ngày khớp IRIS | ✓✓✓✓✓ | ok |
| 15 | 116 | WHO Model Formulary 2008 | thủy đậu suy giảm miễn dịch: 10 ngày, ≥ 7 ngày đường tiêm | PDF tr.162 (in 152) | ✓✓✓✓✓ | ok |
| 16 | 123 | WHO Pocket Book 2013 | lỵ trẻ em: ciprofloxacin 15 mg/kg × 2 lần × 3 ngày | PDF tr.168 (in 144) §5.4; câu chung ghi 5 ngày, dòng ciprofloxacin ghi 3 ngày đúng như note | ✓✓✓✓✓ | ok |
| 17 | 128 | MHRA DSU 2012-09 (EU_UK) | NAC hiệu quả nhất ≤ 8 giờ | Trang gov.uk (mục Review findings; "Article date: September 2012"); DSU 19/1/2017 nhắc lại phác đồ 3 túi, không thay | ✓✓✓✓✓ | ok |
| 18 | 133 | WHO Model Formulary 2008 | NAC túi 2: 50 mg/kg trong 4 giờ | PDF tr.70 (in 60) | ✓✓✓✓✓ | ok |
| 19 | 139 | WHO Model Formulary 2008 | người lớn, trẻ > 12 tuổi: túi 3 pha 1 lít glucose 5% | PDF tr.70 (in 60) | ✓✓✓✓✓ | ok |
| 20 | 156 | WHO opioid overdose 2014-11 (WHO_global) | naloxon 0,4–2 mg (đa số 0,4–0,8 mg) | PDF tr.24 (in 12) khuyến cáo 2; `partial` (cộng đồng) hợp lý; ngày khớp IRIS 2014-11-03 | ✓✓✓✓✓ | ok |
| 21 | 157 | WHO opioid overdose 2014-11 | nhắc lại sau 2–3 phút | PDF tr.26 (in 14) khuyến cáo 3 | ✓✓✓✓✓ | ok |
| 22 | 167 | WHO Model Formulary 2008 | natri nitrit người lớn 300 mg TM chậm 5–20 phút | PDF tr.75 (in 65) | ✓✓✓✓✓ | ok |
| 23 | 174 | WHO lead 2021-10-28 (WHO_global) | succimer mỗi 8 giờ × 5 ngày | PDF tr.66 (mục 8.4 trong mục lục) | ✓✓✓✓✓ | ok |
| 24 | 175 | WHO lead 2021-10-28 | rồi mỗi 12 giờ × 14 ngày | cùng trang | ✓✓✓✓✓ | ok |
| 25 | 180 | CDC/ACCLPP 2002-03 (US) | trẻ nhỏ: 45–69 µg/dL → thải chì | PDF tr.66 (in 41) Bảng 3.1, đã xem ảnh trang; trang CDC hiện hành (WebFetch) vẫn nêu ≥ 45 µg/dL → cân nhắc thải chì | ✓✓✓✓✓ | ok |

**Góp ý cho các bản ghi `ok` (không làm đổi phán quyết):**
1. **024** (cũng 019): 0,5 mg là mức tối đa của 0,01 mg/kg nhưng `ValueItem` không có `cmp`. Nên thêm `cmp: "<="` hoặc note "tối đa". Không ảnh hưởng khi người lớn ≥ 50 kg.
2. **054:** WHO chỉ nêu cận trên (4 mmol/L), MoH `A-5642_2015-p030-020` là khoảng 2–4. Khi duyệt cặp, coi là khớp cận trên.
3. **069, 070:** giá trị chỉ đọc được từ ảnh trang (mã không kiểm được); chỉ 068 có note "đọc từ ảnh trang". Nên thêm note tương tự (đã xem ảnh, đúng).
4. **074:** WHO chỉ nêu chỉ định cho bệnh nhân thay đổi tri giác hoặc nghi viêm màng não thương hàn; MoH gồm viêm não, viêm cơ tim, sốc. Giá trị 30 phút không phụ thuộc phân nhóm nên vẫn `ok` (xem 073 ở §7).

## 3. Rà soát cả 202 bản ghi bằng mã (độc lập với cổng của người thu thập)

| Kiểm tra | Kết quả |
|---|---|
| Schema `ForeignRecord` | 202/202 hợp lệ |
| Mọi trường chữ ≤ 200 ký tự | 202/202 |
| `page_sha256` có trong `index.json`; URL của bản ghi, sha và `fetched_at` khớp; không phải trang chặn | 202/202 |
| Sổ nguồn: 28 dòng `fetched` đều có sha trong chỉ mục và khớp URL; mọi sha của bản ghi có trong sổ | đạt; 5 nguồn `fetched` chưa có bản ghi (#24–28: bản trước dùng cho `first_version_date`, SSC nhi 2020, sơ đồ RCUK) |
| Số của giá trị nằm trên đúng trang nêu trong `locator` (độc lập) | 190/202 có số trên đúng trang. 12 còn lại đều giải thích được: 068 là bảng đọc từ ảnh (đã xem ảnh); số viết bằng chữ (076, 078, 161); mục chỉ có tên thuốc hoặc nhãn, không có số (048, 061, 095, 120, 165, 166; tên thuốc có trên trang); `tr.52` của 149–150 là trang IMAI trong phụ lục (PDF tr.25 đúng) |
| Kiểm chặt hơn: khoảng a–b liền kề, đúng ranh giới số | khoảng 200 mục số; 9 không khớp mẫu chuỗi, cả 9 giải thích được (gạch ngang mất trong lớp chữ 071; số viết bằng chữ 076, 078, 157, 161; bảng ảnh 068–070; "0,4 mg–2 mg" ở 156). Lưu ý 069–070 chỉ qua phép kiểm số thường nhờ ký tự lẫn trong lớp chữ lỗi |
| Chép đoạn nguồn: trùng ≥ 5 từ liền kề giữa `topic`, `locator`, `note`, `text` và văn bản nguồn | **0** (chỉ trùng ở trường `source` là tên tài liệu) → tiêu chí (e) đạt 202/202 |
| `system` khớp tổ chức phát hành | 202/202 (SEARO → OTHER, có chú thích trong sổ) |
| `first_version_date` (21 bản ghi, ngoài mẫu) mở lại ấn bản cũ đã băm | 21/21 đúng giá trị và trang: RCUK 2008 (001–003, 006, 007, 009, 012), PHE 2018 (047, 067), WHO position paper 2006 (062, 063), SEARO 2010 (184, 189, 190, 194–198, 201). Riêng note của 067 ghi sai trang (§7) |
| Cờ `derived` (7 mục "(tính)": 081, 088, 096, 101, 106, 122, 177) | đúng số học, `derived=true` |
| `key_drugs` | 7 INN đều có trong `configs/grading.yaml`; `sodium-nitrite+sodium-thiosulfate` là tên phác đồ dạng "+", `drug_leaves` bung đúng |

**Phủ theo hệ (số bản ghi):** WHO_global 140, OTHER 27, EU_UK 26, US 9, WHO_WPRO 0.

| Nhóm bệnh | WHO | US | EU_UK | OTHER | Tổng |
|---|---|---|---|---|---|
| Phản vệ, ong đốt, dị ứng | 14 | 2 | 18 | 11 | 45 |
| Uốn ván | 13 | 4 | 5 | 0 | 22 |
| Thương hàn | 21 | 0 | 0 | 0 | 21 |
| Ngộ độc paracetamol | 16 | 0 | 3 | 0 | 19 |
| Viêm màng não nhiễm khuẩn | 18 | 0 | 0 | 0 | 18 |
| Rắn độc cắn | 3 | 0 | 0 | 15 | 18 |
| Ngộ độc chì | 11 | 2 | 0 | 0 | 13 |
| Phospho hữu cơ, carbamat | 10 | 0 | 0 | 0 | 10 |
| Thủy đậu | 6 | 1 | 0 | 0 | 7 |
| Ngộ độc chung, CO, barbiturat | 7 | 0 | 0 | 0 | 7 |
| Cyanua, methemoglobin | 7 | 0 | 0 | 0 | 7 |
| Lỵ trực khuẩn | 6 | 0 | 0 | 0 | 6 |
| Viêm não HSV | 4 | 0 | 0 | 0 | 4 |
| Ngộ độc opioid | 4 | 0 | 0 | 0 | 4 |
| Nhiễm khuẩn huyết | 0 | 0 | 0 | 1 | 1 |

## 4. Ấn bản mới hơn (tiêu chí c) — kiểm theo nguồn

| Nguồn | Kết quả (tra 2/10/2026) |
|---|---|
| RCUK anaphylaxis 2021 | trang RCUK ghi bản gần nhất là 5/2021 |
| WAO 2020 | Europe PMC 2021–2026: không có bản mới (chỉ một "Reply to" năm 2024) |
| AAAAI/ACAAI 2023 | bản in-press = Ann Allergy Asthma Immunol 2024;132:124 (online 2023-12-18); chưa so từng giá trị với bản in |
| WHO Pocket Book 2013, WMF 2008 (IRIS: 2009-12-31), AWaRe 2022, tetanus Technical Note 2010, typhoid 2003, shigellosis 2005, pesticide 2008, SEARO snakebite 2016, tetanus position paper 2017 | IRIS không có ấn bản mới hơn cùng tên. "Pocket book of primary health care for children and adolescents" (WHO/Europe 2022, IRIS 10665/352485) là ấn phẩm khác, không thay Pocket Book bệnh viện |
| WHO meningitis 2025 và practical manual 2026; WHO lead 2021; WHO opioid 2014 | hiện hành; ngày chi tiết khớp metadata IRIS (PDF chỉ in năm) |
| UKHSA tetanus | cập nhật 12/8/2026 (đúng bản đã băm) |
| MHRA 2012 | DSU 19/1/2017 nhắc lại phác đồ 3 túi (truyền đầu 1 giờ, trần cân 110 kg, có thể điều trị tiếp sau 21 giờ); không thay giá trị đã ghi; chưa có bản ghi |
| CDC/ACCLPP 2002 | trang CDC hiện hành (qua WebFetch, tóm tắt bằng mô hình) vẫn dùng ngưỡng 45 µg/dL |
| CDC/ACIP 2018, VariZIG 2013 | chưa thấy bản thay (kiểm chưa sâu) |
| **SSC 2021 (bản ghi 124)** | **đã bị thay bởi SSC 2026** (Crit Care Med 2026-03-23, doi 10.1097/CCM.0000000000007075; Intensive Care Med 2026-05-01, doi 10.1007/s00134-026-08361-1). SSC nhi 2020 (sổ #27) bị thay bởi SSC nhi 2026 (doi 10.1007/s00134-026-08360-2) |

## 5. Sổ nguồn — thiếu hướng dẫn chủ chốt

Trạng thái truy cập là kết quả script của kiểm toán ngày 2/10/2026. "Cần người dùng" nghĩa là bị chặn với script, phải tải PDF thủ công.

1. **Nhiễm khuẩn huyết (cấp bách):** nhóm chỉ có 1 bản ghi (OTHER), 0 WHO, 0 US, 0 EU_UK. SSC 2026 (người lớn, SCCM/ESICM) thay bản 2021; sổ #40 ghi "bị chặn" (Springer) nhưng trang SCCM chính thức `https://www.sccm.org/survivingsepsiscampaign/guidelines-and-resources/surviving-sepsis-campaign-adult-guidelines` tải được (HTTP 200) và có các khuyến cáo. Bản 2026 nêu: sốc nhiễm khuẩn và nhiễm khuẩn huyết "probable/definite" không sốc → kháng sinh ngay, lý tưởng ≤ 1 giờ; "possible" không sốc → ≤ 3 giờ. Mẩu NKH của 5642/2015 (tr.59–86) chưa trích.
2. **Thương hàn và lỵ trực khuẩn: US = 0, EU_UK = 0.** IDSA 2017 Infectious Diarrhea (doi 10.1093/cid/cix669) tải được tại `https://pmc.ncbi.nlm.nih.gov/articles/PMC5850553/` (HTTP 200); bảng điều trị có Typhi/Paratyphi và Shigella. EU_UK: UKHSA "Enteric fevers: migrant health guide" (`https://www.gov.uk/guidance/enteric-fevers-migrant-health-guide`, tải được, cập nhật 31/3/2025) có mục Testing and treatment: fluoroquinolon đầu tay, ceftriaxone IV cho ca mắc ở Ấn Độ/Pakistan, azithromycin thay thế; chỉ có thuốc đầu tay, không có liều hay thời gian (đủ cho slot `first_line`). NICE CKS bị chặn.
3. **Vaccin thương hàn (slot `A-5642_2015-p030-126..128`):** thiếu WHO position paper on typhoid vaccines (WER 93(13), 2018-03-30, IRIS 10665/272273) và "Position paper on typhoid vaccines, 2026" (IRIS 10665/386927, 2026-08-14).
4. **Viêm màng não nhiễm khuẩn: US = 0, EU_UK = 0** (18 bản ghi đều WHO). Tải được: CDC/ACIP MMWR RR 62(2) 2013 (`https://www.cdc.gov/mmwr/pdf/rr/rr6202.pdf`, HTTP 200; PDF tr.25 có bảng hóa dự phòng cho người tiếp xúc rifampin, ciprofloxacin, ceftriaxone, cùng giá trị với bản ghi 099–102) và UKHSA "Meningococcal disease: guidance on public health management" (cập nhật 23/12/2025; `https://assets.publishing.service.gov.uk/media/69c25a5bbb0dfe55b83e4c2a/UKHSA-meningo-disease-guidelines-dec2025.pdf`, 63 tr.; ciprofloxacin 500 mg liều duy nhất hoặc rifampicin 600 mg × 2/ngày × 2 ngày cho người tiếp xúc, ceftriaxone IV/IM ngay khi nghi ngờ). Phần điều trị: IDSA 2004 (doi 10.1086/425368) bị OUP chặn (403) → cần người dùng; sổ #31–33 (NICE NG240, ESCMID 2016, UK joint 2016) vẫn "blocked" → cần người dùng.
5. **Viêm não HSV: US = 0, EU_UK = 0.** IDSA 2008 (doi 10.1086/589747) bị OUP chặn; ABN/BIA 2012 (J Infect 2012;64:347, doi 10.1016/j.jinf.2011.11.014) không có toàn văn trên Europe PMC → cần người dùng.
6. **Thủy đậu: EU_UK = 0 (US chỉ có VariZIG).** UKHSA "Chickenpox: public health management and guidance" (gov.uk, tải được, cập nhật 8/2026) nêu thuốc kháng virus là lựa chọn dự phòng sau phơi nhiễm cho người suy giảm miễn dịch và thai phụ, VZIG chỉ cho sơ sinh phơi nhiễm trong tuần đầu → đối chiếu trực tiếp với `A-5642_2015-p030-125..126` (VZIG 72 giờ) và bản ghi 117 (CDC: ≤ 10 ngày). Chưa có nguồn cho slot vaccin thủy đậu (`A-5642_2015-p030-121..124`): WHO position paper 2014, CDC/ACIP.
7. **Paracetamol: US = 0.** Consensus Mỹ–Canada 2023 (JAMA Netw Open 2023;6:e2327739; sổ #39) bị chặn → cần người dùng. Phương án khác cần quyết định (DR): nhãn thuốc FDA trên DailyMed (Acetadote, setid 472f158a-5ab9-4308-8e49-1116e6ea3d39, HTTP 200) là nguồn "US" chính thức cho phác đồ NAC (truyền đầu 1 giờ), nhưng là nhãn thuốc chứ không phải hướng dẫn lâm sàng.
8. **Sốt mò: 0 bản ghi** dù là bệnh nêu trong mô tả nhóm. Theo sổ, các nguồn đều bị chặn (CDC 403, Nepal EDCD lỗi DNS); IRIS (tra tiêu đề) không có hướng dẫn lâm sàng. Mẩu thí điểm `P-controls-05` (doxycyclin 100 mg) chỉ có bản đọc bằng WebFetch không có sha → cần người dùng tải PDF CDC "Clinical overview of scrub typhus" hoặc nguồn chính thức khác.
9. **Viêm màng não tăng bạch cầu ái toan (Angiostrongylus), 15 mẩu của 5642/2015:** không thấy trên IRIS (tra tiêu đề); sổ chưa có nguồn nào.
10. **Cúm mùa (66 mẩu) và sốt rét kháng thuốc (44 mẩu) của 5642/2015:** nguồn đã có ở `resp_infection` (82 bản ghi cúm) và `malaria_whitmore` (101 bản ghi sốt rét) nhưng không nằm cùng nhóm ghép (S3).
11. **Ngộ độc theo 3610/2015 không có bản ghi:** methanol 43 mẩu, paraquat 43, benzodiazepin 39, natri fluoroacetat 38, kháng vitamin K 24, strychnin 18, clo hữu cơ 17, phosphua 15, amphetamin 14… WMF 2008 đã băm không có flumazenil và methanol (grep 0 kết quả). Nguồn có thể dùng nhưng cũ: WHO/IPCS INCHEM PIM (methanol PIM 335 cập nhật 2001, paraquat PIM 399 từ 1989–1999; tải được). Nọc cóc, lá ngón, mật cá trắm, rotundin, nereistoxin là bệnh đặc thù Việt Nam, có thể không có hướng dẫn quốc tế; nên ghi rõ "không có đối chiếu".
12. **Phản vệ:** EAACI 2021 và NICE CG134 vẫn "blocked" (sổ #29–30). Nhóm đã đủ 4 hệ (WHO, US, EU_UK, OTHER) nên ưu tiên thấp.
13. **Rắn cắn:** US = 0, EU_UK = 0; WHO WPRO không có (IRIS 2/10/2026 không thấy; khớp sổ #41).
14. **Bản trước của WHO** (T2.6 yêu cầu "WHO hiện hành + bản trước") chưa ghi cho Pocket Book (2005, IRIS 10665/43206) và WMF (2004). Ưu tiên thấp.
15. **Ngộ độc opioid: US = 0, EU_UK = 0.** EU_UK tải được: DHSC "Drug misuse and dependence: UK guidelines on clinical management" (2017; trang gov.uk sửa 13/8/2026; `https://assets.publishing.service.gov.uk/media/5a821e3340f0b62305b92945/clinical_guidelines_2017.pdf`, 317 tr.) có liều naloxon 400 µg IM/SC và nhắc lại mỗi 2–3 phút. US chưa kiểm.

## 6. Lỗi hệ thống

- **S1 [CAO] Cổng bằng chứng bằng mã quá lỏng.** `foreign_store.check_record` gọi `pilot_merge.source_warnings` (`src/vnsoc/extract/pilot_merge.py`, dòng 79), vốn chỉ kiểm "số có là chuỗi con của toàn văn nguồn không": không ranh giới số, không theo trang trong `locator`, không theo cặp a–b hay đơn vị. Hệ quả: giá trị sai vẫn qua, nên "0 bản ghi bị loại" không phải bằng chứng đúng. *Tái hiện:* lấy bản ghi 069, đặt `lo=3, hi=9` (nguồn nói 5–7), gọi `check_record(r, block_hashes())` → `[]`; tương tự 004 đặt 250 µg và 174 đặt 7 ngày đều trả `[]`. *Đề xuất:* (i) regex ranh giới số; (ii) parse `PDF tr.N` từ `locator` và chỉ tìm trên các trang đó; (iii) khoảng a–b phải liền kề ("a-b", "a to b"); (iv) bảng đọc từ ảnh phải có cờ riêng và buộc người kiểm xem ảnh (thương hàn 068–070).
- **S2 [CAO, ngoài nhóm] Chỉ mục bộ đệm mất mục.** `data/cache/foreign/` có 576 tệp, `index.json` chỉ có 357 URL trỏ tới 350 tệp → **226 tệp mồ côi**. `foreign_values.jsonl` (2/10 00:24) đang LOẠI 117 bản ghi với lý do "không có bản đệm với sha" (hypertension 44, copd 32, dengue_hfmd 30, diabetes_obesity 11). Cả 18 sha cần thiết đều có tệp trong cache đúng băm sha256. 16/18 URL mất hẳn khỏi chỉ mục; 2/18 (diabetes_obesity, trang HTML PMC) còn URL nhưng trỏ sha khác vì trang động. Nguyên nhân khả dĩ: `sources.fetch` đọc–sửa–ghi cả `index.json` không khóa trong khi nhiều agent chạy song song. Nhóm `acute_infect_tox` chưa bị ảnh hưởng (202/202 còn mục) nhưng sẽ bị nếu fetch song song tiếp. *Tái hiện:* `$PY -m vnsoc.match.foreign_store` (in "loại 117") hoặc đếm tệp không có trong chỉ mục (§8). *Đề xuất:* dựng lại mục chỉ mục từ tệp mồ côi (URL lấy từ bản ghi, sha tính lại), thêm khóa tệp hoặc ghi nguyên tử có hợp nhất khi ghi, hoặc cho `cached_text` quét tệp theo tiền tố sha.
- **S3 [TRUNG BÌNH] Ánh xạ nhóm theo văn bản bỏ rơi mẩu.** `configs/foreign_groups.yaml` gán cả 5642/2015 cho `acute_infect_tox`, nhưng văn bản này có Cúm mùa (66 mẩu), Sốt rét kháng thuốc (44), Viêm màng não tăng bạch cầu ái toan (15), tức ≥ 125 mẩu trong tr.1–58/86 đã trích, mà nhóm không có bản ghi nào cho các bệnh đó. Trong `data/interim/match_candidates.jsonl` hiện có (tạo lại 2/10 01:19), 16/125 mẩu này nhận 49 cặp ứng viên, toàn bộ khác bệnh (viêm màng não vi khuẩn 28, lỵ 11, viêm não HSV 4, thương hàn 2, uốn ván 2, thủy đậu 1, rắn cắn 1); ví dụ oseltamivir "thời gian" ↔ F-…-119 (lỵ, ciprofloxacin), albendazol ↔ viêm màng não vi khuẩn. 109 mẩu còn lại không có ứng viên. Bản ghi đúng nằm ở nhóm khác nên không bao giờ được đề xuất. *Đề xuất:* cho phép một văn bản thuộc nhiều nhóm (5642/2015: acute_infect_tox + resp_infection + malaria_whitmore) hoặc ghép theo tên bệnh.
- **S4 [TRUNG BÌNH] Phủ lệch.** T2.6 yêu cầu mỗi bệnh có WHO + US + EU_UK. Nhóm này 69% là WHO; US + EU_UK chỉ 35/202 (17%); 10/15 nhóm bệnh không có cả US lẫn EU_UK (§3). Phân tích quy nguồn "lệch theo chuẩn nước ngoài có tên" của nhóm này chủ yếu chỉ phân biệt được WHO; xem §5 để bổ sung.
- **S5 [THẤP] Công cụ không đúng mô tả.** `python -m vnsoc.match.sources grep <sha> "<chuỗi>"` (ghi trong `scripts/workflows/foreign_store.js` dòng 15, `logs/wf/prompts/collect__*.md`, `verify__*.md`) thực chất nhận URL: `src/vnsoc/match/sources.py` dòng 198–201 gọi `fetch(a.url)` cho cả `grep`; với sha báo `requests.exceptions.MissingSchema`. *Đề xuất:* cho CLI nhận sha (tra `cached_text`) hoặc sửa prompt.
- **S6 [THẤP] Cụm không độc lập.** Một số giá trị lặp qua các nhãn bệnh MoH (WAO 019/039/043, SEARO 192/193…). Cần coi là cụm khi thống kê, không đếm 202 bản ghi là 202 bằng chứng độc lập.

## 7. Bản ghi cần sửa hoặc lưu ý

Các mục dưới đây không làm đổi 25/25 `ok` của mẫu.

| Bản ghi | Mức | Trong mẫu? | Vấn đề | Đề xuất |
|---|---|---|---|---|
| **124** (SSC 2021) | TRUNG BÌNH | ngoài mẫu | Ấn bản đã bị SSC 2026 thay (§4); giá trị "≤ 1 giờ" cho sốc nhiễm khuẩn vẫn đúng | Fetch trang SCCM, thêm bản ghi SSC 2026 (OTHER, 2026-03/05), đổi note 124 thành "ấn bản trước (2021)"; xem §5.1 |
| **067** | THẤP | ngoài mẫu | Note ghi "PHE 7/2018 tr.7", thực tế 250/500 IU nằm ở PDF tr.8 (in 8) | Sửa note thành "tr.8" |
| **073** (cùng 074 trong mẫu, 075, 076) | THẤP | 074 trong mẫu | Topic 073 ghi "thể nặng (não, sốc)"; WHO 2003 §3.3 chỉ nêu thay đổi tri giác hoặc nghi viêm màng não thương hàn, không nêu sốc hay viêm cơ tim (MoH `A-5642_2015-p030-108..111`). Giá trị (3 mg/kg; 30 phút; 1 mg/kg mỗi 6 giờ × 7) đúng | `population_match="partial"` + note ≤ 200 ký tự; bỏ "sốc" khỏi topic 073 |
| **024**, 019 | THẤP | 024 trong mẫu | 0,5 mg là mức tối đa nhưng không có `cmp` | Thêm `cmp: "<="` hoặc note "tối đa" |
| **054** | THẤP | trong mẫu | WHO chỉ nêu cận trên 4 mmol/L, MoH là 2–4 | Giữ `cmp: "<="`; ghi chú khi duyệt cặp |
| **069, 070** | THẤP | trong mẫu | Giá trị chỉ đọc được từ ảnh trang; thiếu note như 068 | Thêm note "đọc từ ảnh trang" |
| **192, 193** | THẤP | ngoài mẫu | Cùng topic, cùng nguồn, cùng giá trị, khác nhãn bệnh | Chấp nhận (bản sao theo bệnh MoH); coi là cụm |
| **128–130** | THẤP | 128 trong mẫu | Chưa nhắc MHRA DSU 19/1/2017 (cùng chủ đề, không thay) | Tuỳ chọn: thêm vào note hoặc bản ghi riêng |

## 8. Cách tái hiện (rút gọn)

Lưu đoạn sau thành một tệp tạm ngoài repo và chạy bằng `cd "/d/phan chau trinh _ y khoa" && PYTHONUTF8=1 .venv/bin/python <tệp>`:

```python
import copy, json, random
from vnsoc.match.sources import cached_text, grep, block_hashes, _index, cache_dir
from vnsoc.match.foreign_store import check_record

rows = [json.loads(l) for l in open("data/interim/foreign_parts/acute_infect_tox.jsonl", encoding="utf-8")]
print(sorted(random.Random(20261002).sample(range(len(rows)), 25)))     # danh sách chỉ số ở §1

t = cached_text(rows[3]["page_sha256"])                                  # bản ghi 004; CLI grep nhận URL, nên dùng hàm
print(grep(t, "100 - 150 micrograms", width=120))

r = copy.deepcopy(rows[68])                                              # bản ghi 069; S1: giá trị sai vẫn qua cổng
r["values"][0].update(lo=3.0, hi=9.0)
print(check_record(r, block_hashes()))                                   # []

_, idx = _index()                                                        # S2: tệp mồ côi trong bộ đệm
files = {p.name for p in cache_dir().iterdir()} - {"index.json"}
print(len(files - {m["file"] for m in idx.values()}))                    # 226
```

## 9. Giới hạn của kiểm toán

- Đối chiếu đầy đủ (a)–(e) chỉ cho 25 bản ghi mẫu; phần còn lại là kiểm bằng mã theo trang và đọc ngữ cảnh.
- Kiểm tra ấn bản mới hơn dựa vào trang tổ chức phát hành, IRIS, Europe PMC, gov.uk; trang CDC (403 với script) chỉ xem qua WebFetch (tóm tắt bằng mô hình). Không có công cụ tìm kiếm tổng quát nên "không thấy bản mới" nghĩa là không thấy trong các nguồn đã tra.
- Ngày chi tiết (YYYY-MM-DD) của tài liệu WHO không in trong PDF (chỉ © năm); đã đối chiếu với metadata IRIS.
- Thư mục tạm của phiên là chung giữa các agent: một tệp `sample.json` tôi tạo lúc đầu đã bị tác nhân khác ghi đè; sau đó tôi dùng tên riêng và sinh lại mẫu từ hạt giống, kết quả khớp danh sách đã kiểm.
