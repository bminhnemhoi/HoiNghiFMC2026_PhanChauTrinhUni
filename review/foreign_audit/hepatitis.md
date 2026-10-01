# Kiểm toán độc lập kho giá trị nước ngoài — nhóm `hepatitis`

- **Ngày kiểm:** 2026-10-02 · **Kiểm toán viên:** AI độc lập (integrity-auditor), không phải bác sĩ hay người. `auditor_model` ghi `claude-sonnet-5-5` (ID phiên chạy).
- **Đối tượng:** `data/interim/foreign_parts/hepatitis.jsonl` (127 bản ghi: 84 viêm gan vi rút B, 43 viêm gan vi rút C; 1 bản ghi = 1 dòng, bản ghi `F-hepatitis-NNN` nằm ở dòng NNN; sha256 `42dd77929a83e33c…26538cd`; sửa lần cuối 2026-09-27 11:32, không đổi trong lúc kiểm) và sổ nguồn `data/interim/foreign_sources/hepatitis.jsonl` (31 dòng: 26 fetched — 23 dùng cho bản ghi, 3 không ghi bản ghi —, 3 blocked, 1 paywalled, 1 not_found; sha256 `87ec96f85ad05fee…38cf1d`).
- **Ràng buộc đã giữ:** không sửa, không commit tệp nào của dự án (kể cả `data/interim/foreign_parts/`, `src/`, `configs/`, manifest, `pilot_atoms`); không đọc `data/runs/`; không tắt kiểm TLS; không gọi `sources fetch` (lệnh ghi vào chỉ mục dùng chung `data/cache/foreign/index.json`), chỉ đọc bộ đệm bằng `cached_text`/`sources grep` (chỉ đọc) và tra cứu trực tuyến bằng mã riêng (`requests`, Crossref, Europe PMC, trang chính thức), tệp tạm ở `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/verify__hepatitis/`; chỉ ghi hai tệp `review/foreign_audit/hepatitis.md` và `.json`. Báo cáo không chép đoạn văn của hướng dẫn nước ngoài, chỉ nêu giá trị, vị trí và nhận xét.
- **Trạng thái repo lúc kiểm:** HEAD đổi từ `ad4aa4e` (đầu phiên) qua `c182dfd` sang `cd9c61d` (lúc ghi báo cáo); cây làm việc có nhiều thay đổi chưa commit của các tiến trình khác (`data/interim/atoms_parts/*`, `review/*`, `configs/foreign_groups.yaml` (từ khóa nhóm sốt rét), `src/vnsoc/match/candidates.py`, `scripts/workflows/collect_targets.py`, `src/vnsoc/review_ui.py`, `docs/LOG.md`), không liên quan nhóm hepatitis. Không có thay đổi nào dưới `data/interim/foreign_parts/` hay `data/interim/foreign_sources/`. Số mẩu Bộ Y tế nêu bên dưới (702 mẩu 1740/2026 + 2855/2024 đọc lúc kiểm) là ảnh chụp, việc trích vẫn đang chạy.
- **Đầu ra công cụ:** không dòng nào trong nội dung 23 nguồn đã băm, các bản ghi hay đầu ra mã tự xưng là nhắc hệ thống hay chỉ thị mới (đã quét mẫu: `system-reminder`, "ignore previous instructions", "new instructions"… 1 trùng khớp vô hại là tên riêng "Claude Bernard" trong lời cảm ơn WHO 2016). Chỉ có thông báo chuẩn của công cụ, đã bỏ qua: WebFetch trả 404/CAPTCHA và một thông báo chuyển hướng 302 (yêu cầu gọi lại cùng tìm kiếm với tên miền phụ của chính DuckDuckGo; đã gọi lại một lần, ra CAPTCHA, không dùng kết quả nào), và một thông báo hoàn tất lệnh nền của harness.

## 0. Kết luận

**ĐẠT (có điều kiện) về độ đúng dữ liệu của nhóm.** Mẫu ngẫu nhiên có hạt giống 25/127 bản ghi cho **24 ok · 1 fix · 0 error**. Cận trên Clopper–Pearson của tỷ lệ bản ghi *sai giá trị*: 11,3% (một phía 95%), 13,7% (hai phía); của tỷ lệ bản ghi cần *bất kỳ* sửa (fix + error = 1/25): 17,6% / 20,4%. Rà phụ cả 127 bản ghi bằng mã (§3) không thêm giá trị, đơn vị hay trang sai: 23/23 sha có tệp bộ đệm băm khớp, 80/80 bản ghi PDF có số/tên thuốc nằm đúng trang `locator` (2 báo động giả đã đọc tay), 114/114 mục số–đơn vị có số kèm đơn vị trong cửa sổ ≤ 70 ký tự (3 báo động giả đã đọc tay), 0 đoạn nguồn bị chép (chuỗi trùng dài nhất 8 từ, ở một tiêu đề `locator`), 0 trường chữ > 200 ký tự (dài nhất 160), mọi `key_drugs` có trong `configs/grading.yaml`.

**Một bản ghi cần sửa (trong mẫu):** **F-hepatitis-046** (AASLD 2018: tuổi tối thiểu dùng interferon alfa-2b ở trẻ ≥ 1 tuổi, đúng cho bản 2018) — bộ slide AASLD/IDSA 2025 đã băm (slide 5) ghi trẻ ≥ 3 tuổi cho dòng interferon nhi, sổ chưa có bản ghi 2025 cho slot này, và vòng ghép r2 đã `match` slot Bộ Y tế A-1740_2026-p022-085 (≥ 2 tuổi) với 046, nên chiều lệch (US thấp hơn hay cao hơn Bộ Y tế) có thể sai khi chỉ có bản 2018 (§4, §7).

**Lưu ý ngoài mẫu (§7):** F-hepatitis-068 (bản đính chính WHO 21/2/2025 ở PDF tr.6 xoá ngưỡng ở dòng tóm tắt xxxi, giá trị vẫn đúng theo chính văn và WHO 2026; nên ghi vào `note`); 17 bản ghi EASL 2017 không mang cờ "đã bị EASL 2025 thay" (cờ chỉ nằm ở sổ nguồn).

**Thiếu nguồn chủ chốt (§5):** M1 EASL 2025 HBV (thay EASL 2017 của 17 bản ghi EU_UK; bị chặn 403/MyEASL); M2 AASLD/IDSA 2025 toàn văn (trả phí; 12 bản ghi dựa bộ slide); M3 trang AASLD-IDSA HCV về thất bại/điều trị lại, suy thận, thai kỳ (tải được, chưa vào sổ; sổ ghi `blocked` do slug cũ); M4 WHO HepB vaccine position paper 7/2017; M5 NICE CG165 (bị chặn 403, đã có trong sổ) và APASL (chưa có trong sổ, chưa xác minh).

**Lỗi hệ thống (§6):** **S1 [CAO, còn]** cổng bằng chứng bằng mã quá lỏng (giá trị sai 19/77/3000 U/L cho ngưỡng ALT nam vẫn qua); **S2 [TRUNG BÌNH, còn]** `cmp` (≥, >, ≤) không có cổng kiểm vì trích PDF làm mất ký tự ≥; S3 phủ lệch hệ (55/78 chủ đề chỉ một hệ); S4–S5 mức thấp.

Điều kiện để chuyển từ ĐẠT có điều kiện sang ĐẠT đầy đủ: thêm bản ghi 2025 cho slot của 046 (và gắn vào cặp A-1740_2026-p022-085); người dùng (HG) cung cấp PDF EASL 2025 và AASLD/IDSA 2025 hoặc chấp nhận ghi rõ "EASL 2017"/"slide AASLD 2025" trong bài; thu thập M3–M4 nếu muốn phủ các slot tương ứng trước đóng băng kho 15/10.

## 1. Cách chọn mẫu (tái hiện được)

Hạt giống cố định 20261002, số mẫu `min(25, 127) = 25`, chọn theo thứ tự dòng của `hepatitis.jsonl`, sắp tăng dần:

```
cd "/d/phan chau trinh _ y khoa" && PYTHONUTF8=1 .venv/Scripts/python -c "import json,random;r=[json.loads(l) for l in open('data/interim/foreign_parts/hepatitis.jsonl',encoding='utf-8') if l.strip()];i=sorted(random.Random(20261002).sample(range(len(r)),min(25,len(r))));print(len(r),i,[r[k]['record_id'] for k in i])"
```

Python 3.12.6. Chỉ số 0-based `[1, 11, 18, 20, 34, 40, 45, 47, 51, 61, 63, 69, 77, 78, 83, 86, 87, 89, 94, 97, 105, 110, 111, 116, 117]` ⇒ `F-hepatitis-` 002, 012, 019, 021, 035, 041, 046, 048, 052, 062, 064, 070, 078, 079, 084, 087, 088, 090, 095, 098, 106, 111, 112, 117, 118 (đã chạy lại hai lần, cùng kết quả; mã trong `sample.py` ở thư mục tạm).

Tiêu chí mỗi bản ghi (đúng đề bài): (a) giá trị và đơn vị đúng; (b) quần thể/bối cảnh đúng như `topic`; (c) phiên bản/năm đúng và xem có ấn bản mới hơn thay thế không; (d) `system` đúng; (e) không có đoạn văn nguồn bị chép. Cách làm: mở bản đệm theo `page_sha256` (`vnsoc.match.sources.cached_text`, cùng đường mã với `sources grep <sha> "<chuỗi>"`), tới đúng trang `locator`, đọc ngữ cảnh quanh số; với nguồn HTML/XML (không có số trang) đọc đoạn/mục được nêu.

## 2. Kết quả 25 bản ghi mẫu

Chú thích: `tr.` là số trang PDF (đếm từ 1, như `[p.N]` của công cụ); "slide N" là trang của bộ slide AASLD. Phán quyết `ok*` = ok kèm cờ ấn bản.

| # | Bản ghi (dòng) | Hệ · nguồn | Giá trị ghi | PQ | Đã đối chiếu | Ghi chú |
|---|---|---|---|---|---|---|
| 1 | 002 (2) | WHO_global · WHO HBV 2024 | ULN ALT nữ 19 U/L | ok | tr.24 (định nghĩa), tr.35 (khuyến cáo + chú thích d); WHO 2015 tr.17 cùng giá trị | `first_version_date` 2015-03 đúng (WHO 2015 là hướng dẫn WHO đầu tiên về VGB mạn, bản đệm e8ef75c1e10b); WHO 2026 tr.10, 20 lặp lại |
| 2 | 012 (12) | WHO_global · WHO HBV 2024 | APRI > 1 (xơ gan F4, người lớn) | ok | tr.34, tr.35 | WHO 2015 dùng APRI > 2 (bản ghi 013); WHO 2026 tr.20, 60 lặp lại |
| 3 | 019 (19) | US · AASLD 2018 (bản PMC5975958) | HBV DNA > 2,000 IU/mL (HBeAg âm; kèm ALT ≥ 2×ULN hoặc mô học đáng kể) | ok | Recommendation 1, ghi chú kỹ thuật ("above 2,000"; "ALT ≥ 2×ULN") | `partial` đúng; bản 2025 là F-021 |
| 4 | 021 (21) | US · AASLD/IDSA 2025 (slide) | ≥ 2,000 IU/mL (kèm ALT ≥ 2×ULN) | ok | slide 4 (Phases of CHB), slide 25 (Figure 3) | nguồn ghi rõ "toàn văn trả phí, chưa đọc" (trung thực) |
| 5 | 035 (35) | WHO_global · WHO HBV 2024 | TDF 300 mg mỗi 48 h khi CrCl 30–49 | ok | Bảng 17.1 tr.206 (in tr.158) | khớp cột CrCl 30–49 |
| 6 | 041 (41) | WHO_global · WHO HBV 2024 | TDF trẻ ≥ 2 tuổi 8 mg/kg/ngày, tối đa 300 mg | ok | Bảng 8.2 tr.128 | trích chữ làm mất ký tự ≥ (xem S2); chú thích b của bảng (EMA/FDA ≥ 2 tuổi) xác nhận |
| 7 | **046 (46)** | US · AASLD 2018 | IFN-α-2b trẻ ≥ 1 tuổi | **fix** | Bảng 1 và văn bản mục trẻ em (AASLD 2018): ≥ 1 tuổi — đúng cho 2018. **AASLD/IDSA 2025 slide 5: trẻ ≥ 3 tuổi** (peg-IFN α-2a 180 mcg/1,73 m² BSA mỗi tuần) | ấn bản 2025 đổi giá trị; chưa có bản ghi 2025; cặp r2 đã match A-1740_2026-p022-085 (Bộ Y tế ≥ 2 tuổi) với 046 — xem §7 |
| 8 | 048 (48) | US · AASLD 2018 | củng cố ≥ 12 tháng sau chuyển đổi huyết thanh HBeAg | ok | khuyến cáo HBeAg seroconversion, ghi chú kỹ thuật | bản 2025 là F-050 |
| 9 | 052 (52) | US · AASLD/IDSA 2025 (slide) | HBV DNA không phát hiện ≥ 2 năm trước ngừng NA | ok | slide 33 | `partial` đúng (tiêu chí cho người muốn ngừng, "quyết định chung") |
| 10 | 062 (62) | US · AASLD 2018 | duy trì dự phòng ≥ 12 tháng sau anti-CD20 | ok | mục HBV reactivation (≥ 6 tháng chung, ≥ 12 tháng với anti-CD20) | bộ slide 2025 không có mục tái hoạt: không có bản thay thế trong sổ |
| 11 | 064 (64) | EU_UK · EASL 2017 | ≥ 18 tháng (phác đồ rituximab) | ok* | tr.20 (HBsAg dương: 12 tháng, 18 tháng với rituximab), tr.21 (anti-HBc dương nguy cơ cao: 18 tháng) | **EASL 2025 đã thay EASL 2017, chưa đọc được (chặn 403/MyEASL)** — xem M1; bản ghi không mang cờ, chỉ sổ nguồn có |
| 12 | 070 (70) | US · AASLD 2018 | HBV DNA > 200,000 IU/mL (dự phòng cho thai phụ HBsAg dương) | ok | khuyến cáo 8a (bản PMC) | bản 2025 là F-071 |
| 13 | 078 (78) | WHO_global · WHO HBV 2024 | liều sơ sinh trong ≤ 24 giờ (kèm HBIG nếu có) | ok | tr.7 (nội dung của bản đính chính 21/2/2025, chú thích c) và tr.48 (thuật toán PMTCT); tr.37/112 (khuyến cáo SAGE 2017) | lưu ý nhỏ: `locator` trỏ trang đính chính tr.7; nên thêm tr.48 |
| 14 | 079 (79) | WHO_WPRO · khung 3 bệnh WPRO/SEARO 2018 | liều sơ sinh ≤ 24 giờ | ok | tr.15, tr.19 (hình lịch: "vaccine birth dose within 24 h") | tên miền iris.who.int, bản của Văn phòng WPRO (Manila) |
| 15 | 084 (84) | US · CDC 2023 (MMWR RR 72(1)) | anti-HBs ≥ 10 mIU/mL, 1–2 tháng sau liệu trình | ok | tr.3–4 | chuyển đơn vị mIU/mL ↔ IU/L đã có trong `normalize_vi.py` (grader 1.3.2) |
| 16 | 087 (87) | EU_UK · EASL HCV 2020 | VGC mới mắc: DAA 8 tuần | ok | tr.37 (khuyến cáo B1: SOF/VEL hoặc G/P 8 tuần) | tiêu đề tự nêu "Final update of the series"; tra Crossref từ 2021 chỉ thấy đính chính J Hepatol 2023;78:452 (PMID 36464532, chưa đọc được nội dung) và bình luận, không có bản HCV mới của EASL |
| 17 | 088 (88) | WHO_global · WHO hợp nhất 2026 | SOF/DCV; SOF/VEL; G/P | ok | tr.23 (tóm tắt khuyến cáo), tr.63 (Box 5.1) | WHO hiện hành; khớp WHO 2018 (F-089) |
| 18 | 090 (90) | US · AASLD-IDSA HCV (đơn giản hoá, không xơ gan) | G/P; SOF/VEL | ok | trang cập nhật 19/12/2023 (ngày trực tuyến 2/10/2026 không đổi) | người lớn chưa điều trị, không xơ gan |
| 19 | 095 (95) | US · AASLD-IDSA HCV (cùng trang) | SOF/VEL 12 tuần | ok | cùng trang | |
| 20 | 098 (98) | WHO_global · WHO hợp nhất 2026 | SOF/DCV 12 tuần | ok | Box 5.1 tr.63 (chú thích 1: không xơ gan) | xơ gan còn bù/đã điều trị: 24 tuần (F-100) |
| 21 | 106 (106) | US · AASLD-IDSA HCV (xơ gan mất bù) | SOF/VEL + RBV theo cân nặng 12 tuần | ok | trang cập nhật 12/7/2024, bảng "ribavirin eligible", mức I, A | |
| 22 | 111 (111) | US · AASLD-IDSA HCV trẻ em | DAA cho trẻ ≥ 3 tuổi | ok | trang cập nhật 24/10/2022, khuyến cáo trẻ ≥ 3 tuổi; Bảng 1–2 ghi "children aged ≥ 3 years" | |
| 23 | 112 (112) | US · CDC 2023 (MMWR RR 72(4)) | DAA ≥ 3 tuổi (FDA) | ok | tr.3, tr.9 | |
| 24 | 117 (117) | US · CDC 2020 (MMWR RR 69(2)) | sàng lọc mọi thai phụ, mỗi lần mang thai | ok | tr.3, tr.12 (câu khuyến cáo), tr.13 (Box 1), tr.7 (CDC 2012 chỉ xét nghiệm khi có yếu tố nguy cơ) | ngoại lệ tỷ lệ HCV RNA < 0,1% đúng |
| 25 | 118 (118) | EU_UK · EASL HCV 2020 | siêu âm HCC mỗi 6 tháng sau SVR (F3/F4) | ok | tr.38 (và tr.7) | |

**Tổng hợp mẫu:** 25 mẫu · 24 ok (trong đó 064 kèm cờ ấn bản) · 1 fix (046) · 0 error. Cả 25 giá trị và đơn vị đúng; cả 14 toán tử `cmp` trong mẫu (012 `>`, 019 `>`, 021 `>=`, 046 `>=`, 048 `>=`, 052 `>=`, 062 `>=`, 064 `>=`, 070 `>`, 078 `<=`, 079 `<=`, 084 `>=`, 111 `>=`, 112 `>=`) đã được đọc tay đúng với câu nguồn ("above/at least/within/aged ≥"). `population_match` đúng cho cả ba bản ghi `partial` trong mẫu (019, 021, 052). Hệ (`system`) đúng cả 25. Không bản ghi nào chép đoạn văn nguồn.

## 3. Rà phụ cả 127 bản ghi bằng mã (không thay cho đọc ngữ cảnh)

Mã nằm ở thư mục tạm (`cache_check.py`, `pagecheck.py`, `nearcheck.py`, `nearcheck_html.py`, `copycheck.py`); tất cả chỉ đọc.

| Kiểm | Kết quả |
|---|---|
| Lược đồ + kho (`python -m vnsoc.match.foreign_store --only hepatitis`, không ghi tệp) | "141 bản ghi, 0 bị loại" (127 + 14 `pilot__hepatitis`) |
| `record_id` | 127 duy nhất, liên tục 001–127; bản trong `foreign_values.jsonl` (2.538 dòng) trùng từng chữ với bản ở `foreign_parts` |
| Bộ đệm | 23/23 `page_sha256` có mục chỉ mục, tệp tồn tại, băm lại SHA-256 khớp, không là trang chặn (`block_hashes`), URL ↔ mục chỉ mục khớp, `fetched_at` khớp (26–27/9/2026) |
| Bộ đệm so với nguồn trực tuyến | 8/8 PDF WHO IRIS (2024, 2015, 2018, 2022, 2016, WPRO 2018, 2026, PMTCT 2020) có kích thước và MD5 trùng tệp hiện hành trên IRIS; 6/6 trang hcvguidelines.org có "Last update on" trực tuyến (2/10/2026) trùng ngày trong bản đệm (19/12/2023, 12/7/2024, 24/10/2022) |
| Nguồn có trang (92 bản ghi PDF: 80 ghi `tr.N`, 12 ghi `slide N`) | 80/80: số hoặc tên thuốc nằm trên các trang `locator` (2 báo động giả: F-030 vì bản ghi dùng chữ tắt ETV/TDF/TAF, câu nằm ở tr.7; F-055 vì nguồn viết "three months" bằng chữ, tr.25); 12/12 slide đọc tay đúng (021, 052 trong mẫu; 005, 006, 020, 025, 043, 045, 050, 053, 071, 074 ngoài mẫu) |
| Số + đơn vị trong cửa sổ ≤ 60–70 ký tự | 82/82 mục số trên trang PDF/slide (2 báo động giả, F-043, F-045: slide viết "age 6/age 2" thay "year"); 32/32 mục số ở nguồn HTML/XML (1 báo động giả, F-065: nguồn viết "international normalized ratio" thay "INR") |
| Chép đoạn văn nguồn | chuỗi từ liền dài nhất trùng nguồn là 8 từ, ở `locator` F-060 (tiêu đề mục); không có `topic`, `note` hay `values[].text` nào chép câu nguồn; 0 trường > 200 ký tự (dài nhất 160) |
| `key_drugs` | 7 khóa (tenofovir-disoproxil, entecavir, tenofovir-alafenamide, peginterferon-alfa, sofosbuvir+velpatasvir, glecaprevir+pibrentasvir, sofosbuvir+daclatasvir): mọi thành phần có trong `configs/grading.yaml`, chữ thường |
| `first_version_date` (001, 002, 011, 027, 047 = 2015-03) | 002 (tr.17), 027 (tr.23), 047 (tr.23 "ít nhất một năm điều trị thêm") đối chiếu đúng; 011 dựa tr.59 (ngưỡng trung bình 12,5 kPa "có thể dùng", mức hướng dẫn chứ không phải khuyến cáo chính thức); 001 cùng câu với 002 (tr.17) |
| Chéo sổ nguồn ↔ bản ghi | 23 URL của bản ghi đều có trong sổ, cùng sha, `version_date`, `system`, status `fetched`; không có hàng `fetched` nào thiếu bản đệm |
| Bộ đệm có bị phát hành? | `data/cache/` nằm trong `.gitignore`, `git ls-files data/cache` = 0 tệp |

Đọc thêm ngữ cảnh một số bản ghi ngoài mẫu (không tính vào 25): 001, 005, 006, 011, 020, 025, 027, 030, 043, 045, 047, 050, 053, 055, 065, 066, 067, 068, 071, 074, 077, 080, 083 — chỉ F-068 cần lưu ý (§7).

## 4. Ấn bản: có bản mới hơn thay thế không (tiêu chí c)

Tra Crossref/Europe PMC/trang chính thức ngày 2/10/2026.

| Nguồn trong sổ | Bản hiện hành | Số bản ghi | Tình trạng |
|---|---|---|---|
| EASL 2017 HBV (J Hepatol 2017;67:370–398) | **EASL 2025 HBV** (J Hepatol 2025;83:502–583, DOI 10.1016/j.jhep.2025.03.018, PMID 40348683) | 17: 007, 008, 014, 015, 022, 026, 030, 038, 049, 051, 056, 058, 063, 064, 072, 075, 076 | bị thay; **chưa đọc được** (journal-of-hepatology.eu và sciencedirect.com trả 403 Cloudflare; easl.eu/publication/cpg-hbv/ đòi tài khoản myEASL; Europe PMC: Subscription required). Một tóm tắt hội nghị J Hepatol 2026;84:S45–S46 (DOI 10.1016/s0168-8278(26)00378-8) nói "chỉ định điều trị mới của EASL cho VGB HBeAg âm giảm nhóm vùng xám" ⇒ ngưỡng điều trị có thể khác 2017. Bản ghi không mang cờ; sổ nguồn có ghi "thay bởi EASL 2025" |
| AASLD 2018 HBV (bản thảo tác giả PMC5975958, DOI 10.1002/hep.29800) | **AASLD/IDSA 2025** điều trị VGB (Hepatology 2025;83:974–997, DOI 10.1097/HEP.0000000000001549) | 19: 003, 004, 018, 019, 024, 029, 037, 039, 044, 046, 048, 057, 060, 061, 062, 065, 066, 067, 070 | bản 2025 thay phần điều trị; sổ đã có bản ghi 2025 đối ứng cho 003→005, 004→006, 018→020, 019→021, 024→025, 044→045, 048→050, 070→071. **Thiếu đối ứng 2025 cho 046** (fix). Chưa có đối ứng/không thuộc phạm vi bộ slide: 029, 037, 039, 057, 060, 061, 062, 065, 066, 067 |
| WHO 2015 HBV | WHO 2024 (29/3/2024; bản đệm đã gồm đính chính 21/2/2025) và WHO hợp nhất 2/2026 | 2: 013, 017 | đã có bản ghi 2024 đối ứng (012, 016); `first_version_date` dùng đúng |
| WHO PMTCT 2020 | WHO 2024 (giữ ngưỡng, đổi thời điểm bắt đầu) | 2: 069, 073 | đối ứng 068 ✓ |
| WHO HCV 2016, 2018 | WHO 2022, WHO hợp nhất 2026 | 5: 089, 102, 122, 123, 126 | WHO 2026 đã có 8 bản ghi; WHO hiện hành đủ |
| EASL HCV 2020 | tiêu đề "Final update of the series"; Crossref từ 2021 chỉ có đính chính 2023 (PMID 36464532) | 11 | hiện hành; nội dung đính chính chưa đọc được |
| AASLD-IDSA HCV (trang sống) | trực tuyến 2/10/2026 trùng ngày bản đệm cả 6 trang | 16 | hiện hành |
| CDC/ACIP 2018, CDC 2013 (HCP), CDC 2020, 2023 | không thấy bản mới thay các slot đã ghi | 9 | hiện hành cho các slot ghi (trẻ sinh từ mẹ HBsAg dương, anti-HBs, sàng lọc) |
| WHO WPRO/SEARO 2018 | khung 2018–2030 | 1 | hiện hành |

Trong 25 mẫu, bản có ấn bản mới hơn: 019, 048, 070 (đã có đối ứng 2025 trong sổ ⇒ ok), 046 (có bản 2025 khác giá trị, chưa có bản ghi ⇒ fix), 064 (EASL 2025 chưa đọc ⇒ ok*).

## 5. Sổ nguồn và nguồn chủ chốt còn thiếu

**Sổ nguồn** (`foreign_sources/hepatitis.jsonl`, 31 dòng): nhất quán với bản ghi (§3). Các hàng không thành bản ghi đều có lý do ghi sẵn: WPRO action plan 2016 (không có giá trị lâm sàng), AASLD-IDSA "Acute infection" (không nêu số tuần), "Incomplete adherence" (ngưỡng nằm trong hình), WPRO "hướng dẫn điều trị riêng" (`not_found`), AASLD/IDSA 2025 toàn văn (`paywalled`), EASL 2025 HBV (`blocked`), NICE CG165 (`blocked`), AASLD-IDSA "Retreatment" (`blocked`).

Phủ theo hệ (§6 S3): 78 chủ đề; 9 có đủ WHO + US + EU_UK, 14 có hai hệ, **55 chỉ một hệ** (WHO 21, US 27, EU_UK 7). Theo bệnh: VGB 84 bản ghi (WHO 29, US 37, EU_UK 17, WPRO 1), VGC 43 (WHO 13, US 19, EU_UK 11).

| Mã | Ưu tiên | Nguồn thiếu | Bằng chứng và hành động |
|---|---|---|---|
| **M1** | CAO | **EASL 2025 CPG VGB** (J Hepatol 2025;83:502–583; DOI 10.1016/j.jhep.2025.03.018; PMID 40348683) | Là bản hiện hành của EASL; 17 bản ghi EU_UK VGB dựa EASL 2017. Tải tự động bị chặn (403 Cloudflare ở journal-of-hepatology.eu/sciencedirect.com; easl.eu đòi myEASL; Europe PMC không có toàn văn mở). Cần người dùng (HG) tải PDF qua tài khoản myEASL/trường, hoặc ghi rõ trong bài "EU_UK = EASL 2017 (đã bị thay)". Khuyến nghị thêm vào `note` của 17 bản ghi: "EASL 2025 thay thế; chưa đọc" |
| **M2** | CAO | **AASLD/IDSA 2025 toàn văn** (Hepatology 2025;83:974–997; DOI 10.1097/HEP.0000000000001549; PMID 41186418) | Chỉ có bộ slide giáo dục 46 slide (12 bản ghi, đã ghi trung thực "toàn văn trả phí, chưa đọc"). Europe PMC: `isOpenAccess=N`. Cần người dùng cung cấp PDF để đối chiếu 12 bản ghi và các slot slide không nêu (liều, theo dõi) |
| **M3** | TRUNG BÌNH | **AASLD-IDSA HCV: thất bại/điều trị lại, suy thận, thai kỳ, nhiễm cấp** | Trang đang truy cập được (HTTP 200, 2/10/2026) nhưng chưa vào sổ: `/guidance/glecaprevir-pibrentasvir-treatment-failures/` (12/7/2024), `/guidance/sofosbuvir-based-and-elbasvir-grazoprevir-treatment-failures/` (12/7/2024), `/guidance/multiple-daa-treatment-failures-all-genotypes-including-sofosbuvir-velpatasvir-voxilaprevir-or-sofosbuvir-plus-glecaprevir-pibrentasvir/` (12/7/2024), `/guidance/retreatment-in-persons-with-decompensated-cirrhosis/` (12/7/2024), `/guidance/patients-with-renal-impairment/` (24/10/2022), `/guidance/hcv-in-pregnancy/` (19/12/2023), `/guidance/management-of-acute-hcv-infection/`. Hàng sổ "Retreatment … `blocked`" dùng slug cũ `/guidance/retreatment-of-persons-in-whom-prior-therapy-failed` (trả trang trung gian); slug hiện hành trả nội dung thật (G/P failures: 7,5 nghìn ký tự, có "weeks", "voxilaprevir", "ribavirin"). Mẩu Bộ Y tế 2855/2024 (ước lượng bằng regex trên 330 mẩu HCV): ~29 mẩu thất bại/điều trị lại, ~18 mẩu thận/lọc máu, ~7 mẩu viêm gan C cấp; sổ VGC chỉ có 1 bản ghi điều trị lại (125, EASL) và 1 bản ghi liên quan thận (124, ngưỡng eGFR khi phối TDF). Ngoài ra giá trị "SOF/VEL + RBV 24 tuần cho xơ gan mất bù đã thất bại SOF/NS5A" đã có trong trang xơ gan mất bù đã băm (dbf9736b3885) nhưng chưa thành bản ghi, khớp slot A-2855_2024-236…239 (có thể đang nằm trong "đề xuất bỏ sót" của vòng ghép r2, chưa gộp vào kho lúc kiểm) |
| **M4** | TRUNG BÌNH | **WHO Hepatitis B vaccines: position paper, 7/2017** (WER 2017;92(27)) | Trang who.int vẫn liệt kê là bản hiện hành (thay bản 2009). Mẩu Bộ Y tế 1740/2026 có 15 mẩu vắc xin/HBIG (liều sơ sinh ≤ 24 giờ, lịch 3 mũi, anti-HBs, HBIG 0,06 mL/kg); sổ chỉ có CDC/ACIP và các câu SAGE 2017 trong WHO 2024. Truy cập được, chưa vào sổ |
| M5 | THẤP | NICE CG165 (HBV mạn); APASL HBV | NICE đã có trong sổ (`blocked`, 403; tôi cũng nhận 403, chưa xác minh được tình trạng hiện hành). APASL (hệ `OTHER`) chưa có trong sổ, chưa xác minh bản hiện hành, không khẳng định thiếu |

WHO hiện hành **không thiếu**: WHO 2024 (VGB), WHO hợp nhất 2/2026, WHO 2022/2018/2016 (VGC), WHO PMTCT 2020 đều đã có.

## 6. Lỗi hệ thống

- **S1 [CAO, còn] Cổng bằng chứng bằng mã quá lỏng.** `foreign_store.check_record` → `pilot_merge.source_warnings` chỉ kiểm "chuỗi số có xuất hiện đâu đó trong toàn văn nguồn (PDF 275 trang)": không theo trang `locator`, không cặp số–đơn vị. Do đó `foreign_rejects = 0` không phải bằng chứng đúng. Âm tính giả đã thử trong bộ nhớ (không ghi tệp), bản ghi F-hepatitis-001 (ngưỡng ALT nam 30 U/L, WHO 2024): đặt 30 → qua (đúng); đặt **19, 77, 3000** → vẫn "PASS"; gắn giá trị 35 U/L của AASLD vào mã băm PDF WHO 2024 → vẫn PASS. Tái hiện: §8, đoạn S1. Đề xuất: kiểm số + đơn vị trong cửa sổ ≤ 60 ký tự trên chính các trang của `locator` (mã `nearcheck.py`: 114 mục, 0 sai thật) và ranh giới số.
- **S2 [TRUNG BÌNH, còn] Toán tử `cmp` không có cổng kiểm.** Trích chữ PDF của WHO 2024 làm mất ký tự ≥ (tr.37, tr.111 "HBV DNA 200 000 IU/mL"; tr.128 "age 2 years"), trong khi bản đính chính tr.6 giữ "≥200 000"; 58 mục `cmp` toàn nhóm (27 `>=`, 23 `>`, 4 `<`, 4 `<=`) chỉ kiểm tay được. 14 mục trong mẫu đã kiểm tay đúng (cộng vài mục đọc ngoài mẫu: 047, 065, 067, 068…); phần lớn 44 mục còn lại chưa đọc từng mục. Đề xuất: đọc cmp từ câu nguồn bằng mã (quy tắc "at least/above/within/older") hoặc ghi cmp thành trường được đối chiếu có người duyệt.
- **S3 [TRUNG BÌNH, còn] Phủ lệch hệ.** 55/78 chủ đề chỉ có một hệ nguồn (WHO 21, US 27, EU_UK 7); chỉ 9 chủ đề có đủ ba hệ. T2.6 mong WHO + US + EU_UK cho mỗi bệnh; với M1–M3 thì EU_UK VGB bị khoá ở bản 2017.
- **S4 [THẤP, còn] Cờ ấn bản chỉ ở sổ nguồn.** Các bản ghi EASL 2017 (17) và AASLD 2018 (19) không mang cờ "đã bị thay"; `knowable_foreign`/`foreign_timing` chỉ dùng `version_date` nên không biết bản đó không còn hiện hành.
- **S5 [THẤP, còn] Locator không đồng nhất và nguồn không có trang.** `tr.N` lẫn `slide N`; 35/127 bản ghi (19 XML PMC, 16 HTML hcvguidelines) không có số trang nên cổng theo trang không áp dụng được; nguồn AASLD 2018 là bản thảo tác giả PMC (`NIHPA`), chưa phải bản in cuối (nên ghi DOI 10.1002/hep.29800 vào `source`).

## 7. Bản ghi cần sửa hoặc lưu ý

**7.1 Trong mẫu — fix**

- **F-hepatitis-046 (dòng 46, `data/interim/foreign_parts/hepatitis.jsonl`) — mức TRUNG BÌNH.** Bản ghi: US · AASLD 2018 · "tuổi tối thiểu dùng interferon alfa-2b ở trẻ em" = ≥ 1 tuổi. Giá trị đúng cho bản 2018 (Bảng 1 và đoạn văn về trẻ em đều ghi ≥ 1 tuổi). Nhưng bộ slide AASLD/IDSA 2025 đã băm của chính nhóm (sha 763a79fe35c5…, slide 5, "Adapted from Table 1 … AASLD 2018") sửa hàng interferon nhi thành "children ≥ age 3: 180 mcg/1,73 m² × BSA mỗi tuần" (liều peg-IFN α-2a; nhãn slide vẫn ghi IFN-α-2b). Sổ không có bản ghi nào trích slide 5. Hệ quả hạ nguồn: `foreign_store` đang giữ 046; `data/interim/match_parts/foreign__r2_hepatitis__02.jsonl` đã có quyết định `match` giữa A-1740_2026-p022-085 ("Tuổi tối thiểu dùng IFN-α-2b" = trẻ ≥ 2 tuổi) và F-hepatitis-046. Với 2018 (≥ 1) giá trị US thấp hơn Bộ Y tế; với 2025 (≥ 3) lại cao hơn Bộ Y tế ⇒ chiều lệch và phần "bản Bộ Y tế cũ/nước ngoài mới" bị đảo nếu chỉ có bản 2018.
  - Tái hiện: `PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep 763a79fe35c5 "Children ≥ age 3" --width 80` → `[p.5]` (slide 5); `… sources grep ec4f5cf1be9e "children 1 year of age" --width 25` → bản 2018.
  - Đề xuất (cho người thu thập, không sửa ở đây): thêm một bản ghi US, `version_date` 2025-11, `url` bộ slide AASLD, `locator` "Slide 5 (Available treatment options: Peg-IFN)", `values` ≥ 3 năm (`cmp ">="`, `unit "year"`), `population_match` `partial` (liều peg-IFN α-2a), `note` ≤ 200 ký tự ("Slide ghi nhãn IFN-α-2b nhưng liều peg-IFN α-2a; bản 2018 F-046 là ≥ 1 tuổi; toàn văn chưa đọc"); và thêm vào `note` của 046 "AASLD 2018; bản 2025 xem bản ghi mới". Sau đó đưa bản ghi mới cho cặp A-1740_2026-p022-085 xét ở vòng sau (không sửa quyết định `match` cũ).

**7.2 Ngoài mẫu — lưu ý (không tính vào 25)**

- **F-hepatitis-068 (dòng 68), mức THẤP — `note` trống.** Giá trị "≥ 200 000 IU/mL (hoặc HBeAg dương)" đúng theo chính văn WHO 2024 (tr.37, tr.111) và theo WHO hợp nhất 2026 (tr.13, tr.39 "2020 (updated 2024)"). Nhưng `locator` có dẫn "đính chính PDF tr.6": bản đính chính 21/2/2025 (tr.5–8) yêu cầu xoá vế điều kiện (HBV DNA ≥ 200 000 IU/mL hoặc HBeAg dương) ở dòng tóm tắt xxxi (dòng 26), trong khi các trang chính văn của chính tệp PDF vẫn giữ vế đó. Đề xuất `note`: "Đính chính 21/2/2025 (tr.6) bỏ ngưỡng ở dòng tóm tắt; chính văn tr.37/111 và WHO 2026 tr.13/39 vẫn giữ ngưỡng"; có thể thêm WHO 2026 làm nguồn thứ hai.
- 17 bản ghi EASL 2017 (danh sách ở §4): thêm vào `note` "EASL 2025 thay thế; chưa đọc được (chặn)". Không phải lỗi giá trị.
- F-hepatitis-011: `first_version_date` 2015-03 dựa câu "ngưỡng trung bình 12,5 kPa có thể dùng chẩn đoán xơ gan" ở WHO 2015 tr.59 (mức hướng dẫn, không phải khuyến cáo chính thức); chấp nhận được, nên ghi rõ trong `note` (hiện đã ghi tr.59).

**7.3 Trong mẫu — lưu ý nhỏ (vẫn ok)**

- 064: giá trị đúng cho EASL 2017; cờ ấn bản (M1).
- 078: `locator` "tr.7" là trang đính chính; nên thêm "tr.48 (thuật toán PMTCT)".
- 117: Box 1 nằm ở PDF tr.13 (câu khuyến cáo ở tr.12 và tr.13); `locator` tr.12 vẫn đúng.

## 8. Tái hiện và tệp tạm

Thư mục tạm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/verify__hepatitis/` (`sample.py`, `sample.json`, `ctx.py`, `cache_check.py`, `pagecheck.py`, `nearcheck.py`, `nearcheck_html.py`, `copycheck.py`, `web.py`, `web2.py`, `hep_atoms.json`). Lệnh chính (Git Bash, thư mục dự án):

```
# kho + lược đồ + bằng chứng (chỉ đọc)
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only hepatitis
# tìm giá trị trong bản đệm theo mã băm (ví dụ F-hepatitis-002, WHO 2024)
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep e44231194db4 "19 U/L" --width 80
# S1: âm tính giả của cổng bằng chứng (bộ nhớ, không ghi tệp)
PYTHONUTF8=1 .venv/Scripts/python - <<'PY'
import json, copy, pathlib, sys
sys.path.insert(0, "src")
from vnsoc.match.foreign_store import check_record
from vnsoc.match.sources import block_hashes
recs = {json.loads(l)["record_id"]: json.loads(l) for l in pathlib.Path("data/interim/foreign_parts/hepatitis.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
for lo in (30.0, 19.0, 77.0, 3000.0):
    r = copy.deepcopy(recs["F-hepatitis-001"]); r["values"][0]["lo"] = r["values"][0]["hi"] = lo
    print(lo, check_record(r, block_hashes()) or "PASS")
PY
```

Tra cứu trực tuyến (mã riêng, không ghi vào bộ đệm dự án): Crossref (`api.crossref.org/works?query.bibliographic=…&filter=from-pub-date:…`) cho EASL 2025, AASLD/IDSA 2025, đính chính EASL HCV; Europe PMC REST (`resultType=core`) cho khả năng truy cập toàn văn; IRIS API (`/server/api/core/bitstreams/<uuid>`) cho kích thước và MD5; trang hcvguidelines.org và who.int cho ngày cập nhật; easl.eu, journal-of-hepatology.eu, sciencedirect.com, nice.org.uk để xác nhận chặn.

Kết thúc kiểm tra: `sha256sum data/interim/foreign_parts/hepatitis.jsonl` vẫn `42dd77929a83e33c…26538cd`; `git status --short | grep foreign_parts` rỗng.
