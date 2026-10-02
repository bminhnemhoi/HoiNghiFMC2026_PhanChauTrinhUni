# Kiểm toán kho giá trị nước ngoài — nhóm diabetes_obesity (2/10/2026)

**Phán quyết chung: FAIL (KHÔNG ĐẠT, sửa được)**

0 error; giá trị và đơn vị đúng 135/135 (đối chiếu số-đơn vị-trang). FAIL vì: (1) 25/135 bản ghi (18,5%; mẫu 3/25 = 12%) cần sửa, trong đó 3 bản ghi sai chiều so sánh ở biên (F-121, F-136, F-138) và 2 bản ghi EASO 2015 có khung EASO 2024 mới hơn đổi ngưỡng dùng thuốc (F-128, F-129); (2) sổ nguồn của nhóm không tồn tại; (3) thiếu nguồn chủ chốt cho các slot lõi: NICE NG28, NG3, NG246 (nice.org.uk trả 403), ADA 2026 §6/10/11/15/16, WPRO 2000 cho 7 mẩu BMI và vòng bụng châu Á, IDF 2025; (4) cổng bằng chứng của dự án vẫn lỏng. Tất cả sửa được; áp 25 sửa + dựng sổ nguồn + thêm M1-M5 thì nhóm đạt.

- Trạng thái báo cáo: **hoàn tất** (phiên 2; phiên 1 dừng giữa chừng vì giới hạn phiên và để lại báo cáo dở)
- Người kiểm: integrity-auditor (agent AI độc lập; không phải bác sĩ, không phải người), mô hình Sonnet 5.5
- Tệp được kiểm (CHỈ ĐỌC, không sửa): `data/interim/foreign_parts/diabetes_obesity.jsonl` — 135 bản ghi, sha256 `f368589c19a52c330047b11dd5bb0c2177717f15315e7d1d67279284b03083f0`
- Hạt giống cố định: **20261002**; cỡ mẫu min(25, 135) = **25**
- Tệp pilot__diabetes_obesity.jsonl (14 bản ghi) không thuộc đối tượng kiểm; chỉ dùng để đối chiếu sổ nguồn (M5).

## Phiên trước và phiên này

- Phiên trước đã chọn mẫu 25, kiểm 25/25 (22 ok, 3 fix) và kiểm thêm 110 bản ghi còn lại (lưu ở thư mục tạm), nhưng chưa ghi các phần kiểm toàn tệp, ấn bản, nguồn thiếu, lỗi hệ thống và phán quyết.
- Phiên này: chạy lại đúng lệnh chọn mẫu (cùng 25 mã); **kiểm lại độc lập 25/25 bản ghi mẫu** từ bản đệm (chuỗi trích, số-đơn vị, trang) và giữ các phán quyết có bằng chứng rõ; **kiểm lại cả 110 bản ghi ngoài mẫu** bằng mã (số-đơn vị theo trang locator, khoảng liền kề, chuỗi trích) và đọc tay đoạn/bảng chứa giá trị của từng bản ghi ở mọi nguồn (ADA, WHO/IDF 2006, IADPSG, TRS 894, EASO, USPSTF, KDIGO, SmPC, HEARTS-D, WHO 2013/2025/2020/2012, SIGN, WHO 2011, ASMBS); đổi F-128 và F-129 từ ok sang fix do bằng chứng ấn bản mới (EASO 2024); kiểm toàn tệp, ấn bản/tính hiện hành, sổ nguồn và nguồn chủ chốt thiếu bằng tải lại trong bộ nhớ, Crossref, Europe PMC API và tìm kiếm web.

## Lệnh chọn mẫu (tái hiện được)

```
cd "/d/phan chau trinh _ y khoa" && PYTHONUTF8=1 .venv/Scripts/python "C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/verify__diabetes_obesity/sample.py" "C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/verify__diabetes_obesity/sample.json"
```
Mã `sample.py` (đã chạy lại 2/10/2026, kết quả giống hệt):
```python
# Chọn mẫu: hạt giống cố định 20261002, min(25, tổng) bản ghi, thứ tự dòng trong tệp.
import json, random, sys
SEED = 20261002
f = "data/interim/foreign_parts/diabetes_obesity.jsonl"
recs = [json.loads(x) for x in open(f, encoding="utf-8") if x.strip()]
n = min(25, len(recs))
idx = sorted(random.Random(SEED).sample(range(len(recs)), n))
print("tổng", len(recs), "mẫu", n, "seed", SEED)
print("chỉ số dòng (0-based):", idx)
print("record_id:", [recs[i]["record_id"] for i in idx])
json.dump({"seed": SEED, "total": len(recs), "n": n, "line_index0": idx,
           "record_ids": [recs[i]["record_id"] for i in idx]},
          open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
```
Chỉ số dòng (0-based) được chọn: [1, 23, 26, 34, 36, 41, 57, 61, 77, 78, 81, 87, 90, 92, 94, 97, 103, 105, 110, 112, 114, 115, 126, 127, 132]

Mã bản ghi: 002, 033, 036, 044, 046, 052, 076, 080, 102, 106, 109, 115, 118, 120, 122, 125, 131, 133, 138, 140, 142, 143, 154, 155, 160

## Tóm tắt

| phạm vi | số bản ghi | ok | fix | error |
|---|---|---|---|---|
| Mẫu chính (hạt 20261002) | 25 | 22 | 3 | 0 |
| Kiểm mở rộng (110 bản ghi còn lại) | 110 | 88 | 22 | 0 |
| Toàn tệp | 135 | 110 | 25 | 0 |

- Mẫu: 0 error → cận trên Clopper–Pearson tỷ lệ error 13,7% (hai phía), 11,3% (một phía); fix 3/25 = 12% (CI 95% 2,5–31,2%).
- Toàn tệp: fix 25/135 = 18,5%. Số và đơn vị đúng 135/135.
- Quy tắc đạt của kiểm toán viên: PASS khi: 0 error; số bản ghi cần sửa <= 10%; không lỗi hệ thống làm sai giá trị; sổ nguồn có mặt và không thiếu nguồn chủ chốt cho các slot lõi (cùng ngưỡng đã dùng ở các nhóm malaria_whitmore, hepatitis).
- Điều kiện để đạt:
  - Áp 25 sửa ở mục 'Bản ghi cần sửa' (cmp của F-121/136/138; locator USPSTF 2018; version_date HEARTS-D; note F-156; ấn bản EASO F-128/129).
  - Dựng data/interim/foreign_sources/diabetes_obesity.jsonl (S1), ghi NICE là blocked.
  - Thêm bản ghi từ M5 (WPRO 2000: BMI châu Á, vòng bụng 90/80), M4 (ADA §6, §10, §11, §15, §16), M6 (IDF 2025), M9 (EASO 2024); người dùng mở tay NICE NG28/NG3/NG246 (M1-M3).
  - Kiểm lại KDIGO 2026, WHO tiêu chí thai kỳ 2026, ADA living updates và WHO béo phì trẻ em (7/10/2026) trước ngày đóng băng kho 15/10/2026.

## Lỗi hệ thống

- **S1 [CAO] Sổ nguồn của nhóm không tồn tại** — data/interim/foreign_sources/diabetes_obesity.jsonl không có (11 nhóm còn lại đều có; git ls-files cũng không liệt kê). Quy trình thu thập yêu cầu ghi sổ nguồn có trạng thái fetched/blocked/paywalled/not_found; thiếu sổ thì nguồn bị chặn (NICE trả 403) và khoảng trống nguồn không được ghi nhận, nên 'thiếu nguồn chủ chốt' không tự phát hiện được. Kiểm toán viên đã dựng danh mục 30 nguồn của nhóm từ chính các bản ghi (bảng 'Sổ nguồn dựng lại').
  - Bản ghi: toàn nhóm
  - Đề xuất: Dựng sổ nguồn từ 30 nguồn ở bảng 'Sổ nguồn dựng lại' (+ các nguồn của tệp pilot__diabetes_obesity.jsonl: slide ADA 2026 sha 034f66ea, ADA/EASD 2018 sha 4ad79df8, WHO Fact sheet Hypertension sha 2779af89, WPRO 2000 sha b1188634) và ghi NICE NG28/NG3/NG246 là blocked (403).
- **S2 [CAO] Cổng bằng chứng bằng mã quá lỏng (còn)** — foreign_store.check_record -> pilot_merge.source_warnings chỉ kiểm chuỗi số có xuất hiện ở đâu đó trong toàn văn nguồn: không theo trang trong locator, không cặp số-đơn vị, không ranh giới số. Tái hiện trong bộ nhớ (không ghi tệp) trên dữ liệu nhóm này: F-002 đổi 11,1 thành 7,8 mmol/L (có ở chỗ khác trong WHO/IDF 2006) và F-140 đổi 27 thành 18 kg/m2 (Saxenda SmPC) vẫn cho check_record == []; chỉ số không có trong nguồn (13,7) mới bị loại. Vì vậy 'foreign_store --only: 149 bản ghi, 0 bị loại' không phải bằng chứng đúng. Nhóm này đã được kiểm bằng kiểm riêng của kiểm toán viên (số-đơn vị gần nhau, theo trang locator, khoảng liền kề): không còn giá trị sai, 7/141 mục báo nhầm đều đã đọc tay.
  - Bản ghi: toàn nhóm
  - Đề xuất: Nâng cổng: regex ranh giới số; parse 'tr. PDF N' trong locator và chỉ tìm trên các trang đó; khoảng a-b phải liền kề; bắt buộc có đơn vị gần số.
- **S3 [TRUNG BÌNH] Đọc nhầm ký hiệu >= gạch chân của XML Europe PMC thành '>'** — ASMBS/IFSO 2022 (Europe PMC XML) viết >= bằng `<underline>&gt;</underline>`. Collector ghi cmp '>' và text 'BMI >27,5' (F-138), '>25' (F-121), '>35' (F-136). Số và đơn vị đúng nhưng tại biên 25, 27,5, 35 '>' và '>=' cho kết quả khác. Bằng chứng: cùng tài liệu có 'BMI >=35 kg/m2' viết rõ và dùng cùng ký hiệu cho tiêu chí NIH 1991 (>=40 hoặc >=35 kèm bệnh).
  - Bản ghi: 3 bản ghi: 121, 136, 138
  - Đề xuất: Đổi cmp thành '>=' và text thành '>=' tương ứng cho cả ba bản ghi; nếu muốn giữ '>' phải có bản gốc SOARD ghi '>' (không có trong bản đệm).
- **S4 [TRUNG BÌNH] Ấn bản có khung mới hơn không có dấu (EASO 2015) và ForeignRecord không có trường superseded_by** — EASO 2015 (9 bản ghi) đã có các khung EASO mới hơn (2024 chẩn đoán/phân giai đoạn: dùng tỷ số vòng bụng/chiều cao; 2025 và cập nhật 5/2026: khung dược lý); EASO vẫn liệt kê hướng dẫn 2015 trên trang Guidelines nên không phải 'bị rút', nhưng lập trường mới nhất đã khác: ít nhất F-128 và F-129 đổi giá trị theo tuyên bố 18 của khung 2024. Không bản ghi nào mang dấu 'ấn bản cũ'. Cùng kiểu lỗi đã gặp ở nhóm tb, hiv_pmtct, malaria_whitmore.
  - Bản ghi: 9 bản ghi: 122, 123, 125, 126, 127, 128, 129, 130, 131
  - Đề xuất: Ghi 'ấn bản 2015; có khung EASO 2024/2025/2026 mới hơn' trong note; thêm bản ghi EASO 2024 cho slot ngưỡng thuốc; đối chiếu mục tiêu giảm cân và thời điểm đáp ứng (F-126, 127, 130, 131) với khung mới.
- **S5 [TRUNG BÌNH] Locator USPSTF 2018 ghi tiêu đề không tồn tại** — Bốn bản ghi USPSTF 2018 ghi 'Practice Considerations'; trang 2018 đã băm (c3f82109) không có tiêu đề này (0 lần), tiêu đề thật là 'Clinical Considerations > Patient Population Under Consideration' ('Practice Considerations' là tên mục của các trang USPSTF 2021 và 2024). Giá trị đều đúng.
  - Bản ghi: 4 bản ghi: 117, 118, 119, 120
  - Đề xuất: Sửa locator thành 'Clinical Considerations - Patient Population Under Consideration' cho cả bốn bản ghi.
- **S6 [THẤP-TRUNG BÌNH] version_date của HEARTS-D không có trong nguồn** — 15 bản ghi WHO HEARTS-D 2020 ghi version_date '2020-04-08'. PDF đã băm chỉ ghi '© World Health Organization 2020' (metadata tạo 21/4/2020); trang who.int/publications/i/item/who-ucn-ncd-20.1 (băm cf0b2827, tải 2/10/2026) ghi '22 April 2020'. IRIS không có trong bản đệm để đối chiếu ngày 8/4. Giá trị, đơn vị, trang đều đúng.
  - Bản ghi: 15 bản ghi: 004, 005, 021, 022, 027, 041, 042, 049, 050, 051, 057, 058, 064, 068, 069
  - Đề xuất: Sửa version_date thành '2020' (có trong PDF) hoặc '2020-04-22' (trang who.int).
- **S7 [THẤP] version_date '2026-01-01' của ADA là ngày quy ước, và ADA 2026 là chuẩn 'sống'** — 36 bản ghi ADA 2026 ghi '2026-01-01' (số báo tháng 1/2026). Siêu dữ liệu PMC ghi online 8/12/2025 (citation_publication_date '2025 Dec 8'). ADA 2026 cập nhật trực tuyến trong năm (living standards): trang professional.diabetes.org/standards-of-care/living-standards-update (2/10/2026) không liệt kê cập nhật nào và PMC12690183 không có thông báo sửa; diabetesjournals.org trả 403 nên chưa đối chiếu trực tiếp.
  - Bản ghi: 36 bản ghi ADA (F-006..009, 012..014, 016, 018, 031..040, 043, 044, 048, 052..054, 070..072, 084..086, 093, 132..135)
  - Đề xuất: Ghi note 'online 2025-12-08; chuẩn sống' hoặc đặt version_date '2025-12-08'; kiểm lại 'Living Standards Updates' trước ngày đóng băng 15/10.
- **S8 [THẤP] Nhãn cat dựa vào từ vựng mẩu, không nhất quán trong cùng mục nguồn** — Xenical SmPC mục 4.3: F-153/154 dùng 'contraindicated', F-155 (cùng mục, cho con bú) dùng 'not_indicated'; F-156 (mang thai) dùng 'not_indicated' dù SmPC 4.6 chỉ ghi thận trọng. Ánh xạ theo cat_options của mẩu Bộ Y tế làm trạng thái khớp/xung đột phụ thuộc phán đoán.
  - Bản ghi: 4 bản ghi: 153, 154, 155, 156
  - Đề xuất: Giữ nhãn gốc của nguồn (contraindicated/caution) trong label và ghi nhãn ánh xạ trong text; hoặc thống nhất một quy tắc ánh xạ ghi trong DECISIONS.

## Nguồn chủ chốt còn thiếu

- **M1 [CAO] (EU_UK) NICE NG28 'Type 2 diabetes in adults: management' (cập nhật thuốc 2/2026)**
  - Định danh: https://www.nice.org.uk/guidance/ng28
  - Truy cập: nice.org.uk trả 403 cho công cụ dự án và cho WebFetch (thử 2/10/2026): cần người dùng mở tay, ghi ngày cập nhật và giá trị
  - Vì sao: Đối chiếu EU_UK hiện hành cho ĐTĐ típ 2 (kho chỉ có SIGN 116, bản 2017 tự ghi 'có thể lỗi thời'). Theo tài liệu thứ cấp (DiabetesontheNet, factsheet 2/2026): khởi trị bằng metformin MR + SGLT2i, bộ ba có semaglutide khi có ASCVD, metformin giảm liều khi eGFR <45 và không khởi trị khi <30, cân nhắc insulin khi HbA1c >=75 mmol/mol; chưa đọc nguyên văn NICE. Slot ảnh hưởng: thuốc đầu tay (mẩu 5481/2020 A-5481_2020-p001-106 'Metformin là lựa chọn đầu tiên'), ngưỡng insulin, metformin theo eGFR.
- **M2 [CAO] (EU_UK) NICE NG3 'Diabetes in pregnancy: management from preconception to the postnatal period' (rà soát 30/4/2025 và có bản cập nhật dự thảo, theo kết quả tìm kiếm)**
  - Định danh: https://www.nice.org.uk/guidance/ng3
  - Truy cập: 403 như M1
  - Vì sao: Tiêu chuẩn Anh chẩn đoán ĐTĐ thai kỳ khác IADPSG/WHO 2013 của Bộ Y tế: đường huyết lúc đói >=5,6 hoặc 2 giờ >=7,8 mmol/L (khuyến cáo 1.2.8 theo kết quả tìm kiếm trích trang NICE; chưa đọc trực tiếp); metformin đề nghị khi chế độ ăn/vận động chưa đạt mục tiêu sau 1-2 tuần. Kho EU_UK hiện chỉ có SIGN 116 (dùng tiêu chí quốc tế 5,1/10,0/8,5). Ảnh hưởng 1470/2024 (233 mẩu GDM) - chẩn đoán, thuốc đầu tay, mục tiêu.
- **M3 [CAO] (EU_UK) NICE NG246 'Overweight and obesity management' (14/1/2025; thay CG189 theo kết quả tìm kiếm)**
  - Định danh: https://www.nice.org.uk/guidance/ng246
  - Truy cập: 403 như M1
  - Vì sao: Nguồn Anh hiện hành cho béo phì: dùng ngưỡng BMI thấp hơn 2,5 kg/m2 cho người gốc Nam Á, Trung Quốc, châu Á khác...: thừa cân 23-27,4, béo phì >=27,5 (theo kết quả tìm kiếm trích trang NICE; chưa đọc trực tiếp); tiêu chí dùng thuốc GLP-1/tirzepatide. Liên quan 2892/2022: 5 mẩu 'BMI người lớn châu Á' (A-2892_2022-001..005) và chỉ định thuốc.
- **M4 [CAO] (US) ADA Standards of Care in Diabetes-2026: các chương còn thiếu §6, §10, §11, §15, §16 (và §7, §5, §4, §14)**
  - Định danh: PMC12690178 (§6 Glycemic Goals, Hypoglycemia, and Hyperglycemic Crises); PMC12690187 (§10 CVD and Risk Management); PMC12690176 (§11 CKD); PMC12690181 (§15 Pregnancy); PMC12690180 (§16 Hospital); PMC12690173 (§7 Technology); PMC12690188 (§5); PMC12690184 (§4); PMC12690182 (§14)
  - Truy cập: cùng máy chủ PMC với 6 chương đã tải được bằng công cụ dự án (chưa thử tải 9 chương này); danh sách mã PMC lấy từ Europe PMC API 2/10/2026
  - Vì sao: Kho Mỹ chỉ có §2, 3, 8, 9, 12, 13. Mẩu 5481/2020 tương ứng các chương thiếu (đếm theo từ khóa trường condition, xấp xỉ): nhiễm toan ketone/tăng áp lực thẩm thấu/toan lactic 106; nội trú, chu phẫu, glucocorticoid, nguy kịch 81; hạ đường huyết 30; mục tiêu điều trị 36; tim mạch-huyết áp-lipid 70; thận 38; CGM/bơm/tự theo dõi 56. §15 phủ 1470/2024 (233 mẩu ĐTĐ thai kỳ). Kho nhóm hiện có 0 bản ghi cho nhiễm toan ketone, nội trú/chu phẫu, CGM/bơm; 1 cho hạ đường huyết (F-027, ngưỡng định nghĩa).
- **M5 [CAO] (WHO_WPRO) WHO WPRO/IASO/IOTF 'The Asia-Pacific perspective: redefining obesity and its treatment' (2000)**
  - Định danh: https://iris.who.int/handle/10665/206936 (bitstream 53228dc6-9520-421b-b5a2-f826967090cb; sha256 b1188634...d211d92; PDF quét 56 trang)
  - Truy cập: tải được; PDF không có lớp chữ; kiểm toán viên OCR trong thư mục tạm (Tesseract) để đọc, cần kiểm ảnh trang
  - Vì sao: Khớp từng giá trị với 7 mẩu 2892/2022 (Bộ Y tế ghi 'tiêu chuẩn WHO cho người châu Á'): BMI châu Á (bình thường 18,5-22,9; thừa cân >=23 gồm 'nguy cơ' 23-24,9; béo phì I 25-29,9; II >=30: Bảng 2.2, tr. PDF 19) và vòng bụng nam >=90 cm, nữ >=80 cm (Bảng 2.3, tr. PDF 21; vị trí đo giữa bờ dưới xương sườn cuối và mào chậu). Chỉ có một bản ghi ở tệp pilot__diabetes_obesity.jsonl (F-pilot-controls-09-2: BMI >=23); tệp nhóm không có, nên các mẩu này chỉ gặp TRS 894 toàn cầu (18,5-24,99; 25; 30) và EASO/IDF vòng bụng Europid (94/80). Thêm WHO expert consultation 2004 (Lancet 2004;363:157-163, doi 10.1016/s0140-6736(03)15268-3; điểm hành động BMI 23 và 27,5 theo kết quả tìm kiếm).
- **M6 [TRUNG BÌNH] (OTHER) IDF Global Clinical Practice Recommendations for Managing Type 2 Diabetes 2025 (Diabetes Res Clin Pract 2025;222:112152; doi 10.1016/j.diabres.2025.112152)**
  - Định danh: https://idf.org/media/uploads/2025/05/IDF_Rec_2025.pdf (112 trang, sha256 767fc7e54bc2f8bb...2daec13)
  - Truy cập: tải được (HTTP 200); kiểm toán viên đọc trong bộ nhớ, chưa vào bản đệm
  - Vì sao: Nguồn quốc tế hiện hành (4/2025) cho ĐTĐ típ 2, phân 'optimal care' và 'basic care'. Giá trị đã đọc: HbA1c mục tiêu chung 7,0% (53 mmol/mol) (tr. PDF 35); metformin vẫn là đơn trị liệu đầu tay (tr. PDF 52, 55). Phủ mục tiêu HbA1c, thuốc đầu tay, tăng liều.
- **M7 [TRUNG BÌNH] (WHO_global) WHO Model List of Essential Medicines (cập nhật 5/9/2025, Ủy ban chuyên gia lần thứ 25): thêm semaglutide, dulaglutide, liraglutide, tirzepatide**
  - Định danh: https://www.who.int/news/item/05-09-2025-who-updates-list-of-essential-medicines-to-include-key-cancer--diabetes-treatments
  - Truy cập: trang tin tải được; danh mục đầy đủ chưa mở
  - Vì sao: Tin WHO 5/9/2025: GLP-1 RA được thêm cho ĐTĐ típ 2 kèm bệnh tim mạch hoặc thận mạn và béo phì (BMI >=30). Mẩu 5481/2020 có nhóm 'bậc điều trị theo danh mục thuốc thiết yếu' (A-5481_2020-p053-242). Kho WHO nhóm chưa có Model List.
- **M8 [TRUNG BÌNH] (EU_UK) EMA EPAR Product Information (SmPC) của thuốc ĐTĐ típ 2: metformin, empagliflozin, dapagliflozin, sitagliptin, saxagliptin, linagliptin (+ sulfonylurea nếu có)**
  - Định danh: https://www.ema.europa.eu/en/medicines/human/EPAR/[tên thuốc]
  - Truy cập: cùng máy chủ EMA với 3 SmPC đã tải được (chưa thử từng thuốc)
  - Vì sao: Mẩu 5481/2020 có 161 mẩu loại 'dose' (liều, chỉnh liều theo thận/gan/tuổi: sitagliptin, saxagliptin, linagliptin, empagliflozin, dapagliflozin, glibenclamide, gliclazide, glipizide, metformin...). Kho chỉ có SmPC liraglutide (Victoza, Saxenda) và orlistat (Xenical) cùng liều insulin/metformin của HEARTS-D.
- **M9 [TRUNG BÌNH] (EU_UK) Khung EASO 2024/2025/2026 (mới hơn hướng dẫn EASO 2015)**
  - Định danh: doi 10.1038/s41591-024-03095-3 (Nat Med 2024;30:2395-2399); doi 10.1038/s41591-025-03765-w (Nat Med 2025;31:3229-3232); doi 10.1038/s41591-026-04397-4 (Nat Med 2026;32:1962-1966, 13/5/2026)
  - Truy cập: tải được (nature.com, HTTP 200); chưa vào bản đệm
  - Vì sao: Bổ sung/cập nhật nguồn EU cho 9 bản ghi EASO 2015 (S4). Tuyên bố 18 của khung 2024: thuốc cân nhắc ở BMI >=25 kèm WHtR >0,5 và biến chứng; chẩn đoán dùng WHtR thay vòng bụng.
- **M10 [THẤP-TRUNG BÌNH] (WHO_global) WHO 2023: 'Total fat intake for the prevention of unhealthy weight gain in adults and children'; 'Carbohydrate intake for adults and children'; 'Saturated fatty acid and trans-fatty acid intake for adults and children' (17/7/2023)**
  - Định danh: https://www.who.int/news/item/17-07-2023-who-updates-guidelines-on-fats-and-carbohydrates (IRIS bitstream 2aed5a4a-b7a2-4a56-b1ab-1662bb662389 cho SFA/TFA)
  - Truy cập: trang tin và bitstream IRIS có trong kết quả tìm kiếm WHO (2/10/2026); chưa tải
  - Vì sao: Kho dùng fact sheet Healthy diet (F-075..080) làm nguồn cho chất béo, glucid, chất xơ, rau quả; hướng dẫn gốc 2023 là nguồn chính. Giá trị trùng nhau (<=30%, <=10% bão hòa, 400 g, 25 g).
- **M11 [THẤP (có hạn)] (WHO_global) WHO guidelines on the integrated management of obesity in children and adolescents (hai hướng dẫn; ra mắt 7/10/2026)**
  - Định danh: https://www.who.int/news-room/events/detail/2026/10/07/default-calendar/launch-of-who-guidelines--integrated-management-of-obesity-in-children-and-adolescents
  - Truy cập: sự kiện ra mắt ngày 7/10/2026 (trước ngày đóng băng kho 15/10/2026); chưa có văn bản
  - Vì sao: Mẩu 2892/2022 có 4 mẩu 'BMI theo tuổi ở trẻ em' (bách phân vị 5/85/95) và điều trị béo phì trẻ em; kho chỉ có USPSTF 2024 (>=95th). Hướng dẫn GLP-1 của WHO (12/2025) ghi hướng dẫn trẻ em đang soạn. Nên lấy sau ngày 7/10.

Khoảng trống slot (nguồn đã có trong kho nhưng slot của Bộ Y tế chưa có bản ghi):

- 5481/2020 (780 mẩu): nhóm nhiễm toan ketone/tăng áp lực thẩm thấu/toan lactic (106 mẩu), nội trú/chu phẫu/glucocorticoid/nguy kịch (81), CGM/bơm/tự theo dõi (56): kho nhóm có 0 bản ghi; hạ đường huyết 30 mẩu: 1 bản ghi (F-027, ngưỡng định nghĩa); tim mạch-huyết áp-lipid 70 mẩu: 5 bản ghi (F-039, 040, 058, 060, 064); thận 38 mẩu: 5 bản ghi về ngưỡng eGFR của metformin/SGLT2i (F-042..046).
- 5481/2020: 161 mẩu loại dose; kho có liều khởi đầu metformin 500 mg (F-057), insulin NPH/nền (F-048..051), liraglutide (F-055, F-056); không có sitagliptin, saxagliptin, linagliptin, empagliflozin, dapagliflozin, sulfonylurea.
- 1470/2024 (233 mẩu ĐTĐ thai kỳ): kho có tiêu chuẩn chẩn đoán (WHO 2013, ADA Table 2.8, IADPSG, SIGN, USPSTF), thuốc đầu tay (WHO 2025, SIGN), vận động (WHO 2025); thiếu mục tiêu glucose thai kỳ, insulin theo tam cá nguyệt, sau sinh, chấm dứt thai kỳ (ADA §15, NICE NG3).
- 2892/2022 (105 mẩu béo phì): thiếu BMI châu Á và vòng bụng châu Á (7 mẩu; WPRO 2000), BMI theo tuổi trẻ em (4 mẩu), chống chỉ định liraglutide (8 mẩu: kho có F-146 mang thai), orlistat theo dõi khi dùng kèm thuốc khác (chỉ F-157), phẫu thuật/bóng dạ dày (ASMBS có 4 bản ghi).

## Ấn bản bị thay, có bản mới hơn và tính hiện hành

Bản ghi thuộc ấn bản có khung mới hơn hoặc đang được cập nhật (superseded_edition_records):

| họ nguồn | n | tình trạng | ảnh hưởng | việc cần làm |
|---|---|---|---|---|
| EASO 2015 - European Guidelines for Obesity Management in Adults (Obes Facts 2015;8:402-424) | 9 | ĐÃ có khung EASO mới hơn (EASO vẫn liệt kê hướng dẫn 2015 trên trang Guidelines, không ghi là bị thay): EASO 2024 (doi 10.1038/s41591-024-03095-3, 5/7/2024), 2025 (doi 10.1038/s41591-025-03765-w), cập nhật 5/2026 (doi 10.1038/s41591-026-04397-4) | F-128, F-129 đổi giá trị (tuyên bố 18: BMI >=25 + WHtR >0,5 + biến chứng) -> fix; F-122, F-123 chuyển tiêu chí sang WHtR; F-126, 127, 130, 131 chưa đối chiếu (không rõ có đổi); F-125 (vị trí đo) không bị ảnh hưởng đã biết | ghi dấu ấn bản cũ; thêm bản ghi EASO 2024-2026 (M9) |
| SIGN 116 - Management of diabetes (3/2010, cập nhật 11/2017) | 5 | Trang SIGN (băm 51933e31, tải 2/10/2026) ghi 'Some recommendations may be out of date'; phần dược lý ĐTĐ típ 2 đã do SIGN 154 (2017) thay; GDM vẫn ở SIGN 116 | giá trị đúng cho SIGN 116; UK (Anh) hiện hành là NICE NG28/NG3 (khác: chẩn đoán GDM 5,6/7,8; metformin đầu tay) | ghi note 'SIGN 116 (có banner lỗi thời)'; thêm NICE (M1, M2) |
| KDIGO 2022 - Diabetes Management in CKD (Kidney Int 2022;102(5S)) | 2 | ĐANG cập nhật: bản 2026 (chương 1, 2, 4) đã hết hạn lấy ý kiến 13/4/2026, nhóm soạn đang chỉnh; 2022 vẫn là bản công bố (kdigo.org, 2/10/2026) | chưa đổi; chương 4 (thuốc) nằm trong phạm vi cập nhật nên giá trị metformin/SGLT2i có thể đổi | kiểm lại trước 15/10 và khi bản cuối công bố |
| WHO 2013 - Diagnostic criteria for hyperglycaemia first detected in pregnancy | 3 | ĐANG cập nhật: tin WHO 25/9/2026 (băm eb32f1f0): bản cập nhật sẽ ra trong 2026, gồm tiêu chí 2013 | chưa đổi | kiểm lại trước 15/10; ghi note đã có (F-081) |
| USPSTF 2018 - Weight loss to prevent obesity-related morbidity (adults): behavioral interventions | 4 | ĐANG cập nhật: trang ghi 'Update in Progress' (chủ đề Healthy Diet, Physical Activity, and/or Weight Loss to Prevent CVD in Adults: Behavioral Counseling Interventions) | chưa đổi (định nghĩa BMI 25/30/35/40 không phụ thuộc khuyến cáo) | theo dõi |
| ADA Standards of Care in Diabetes-2026 (chuẩn sống) | 36 | Hiện hành theo bằng chứng có (online 8/12/2025); ADA cập nhật trực tuyến trong năm; không thấy cập nhật (trang living-update không liệt kê; PMC12690183 không có thông báo); diabetesjournals.org 403 | chưa thấy đổi | kiểm 'Living Standards Updates' trước 15/10 |

Chi tiết bản ghi:

- EASO 2015: 122, 123, 125, 126, 127, 128, 129, 130, 131
- SIGN 116: 060, 090, 091, 092, 102
- KDIGO 2022: 045, 046
- WHO 2013: 081, 082, 083
- USPSTF 2018: 117, 118, 119, 120
- ADA Standards of Care in Diabetes-2026 (chuẩn sống): 006, 007, 008, 009, 012, 013, 014, 016, 018, 031, 032, 033, 034, 035, 036, 037, 038, 039, 040, 043, 044, 048, 052, 053, 054, 070, 071, 072, 084, 085, 086, 093, 132, 133, 134, 135

Kiểm tính hiện hành (2/10/2026):

- ADA 2026: online 8/12/2025 (PMC), chuẩn sống; chưa thấy cập nhật; hiện hành.
- WHO fact sheets Healthy diet (26/1/2026) và Obesity and overweight (8/12/2025): tải lại 2/10/2026, văn bản trùng bản đệm; hiện hành.
- WHO 2025 chăm sóc phụ nữ ĐTĐ khi mang thai (14/11/2025) và WHO 2025 GLP-1 (1/12/2025): hiện hành; PDF tải lại đúng sha256.
- WHO/IDF 2006, WHO 2011 HbA1c, WHO 2011 vòng bụng, WHO 2012 natri, WHO 2020 vận động, TRS 894, HEARTS-D 2020: không thấy ấn bản WHO thay trong lần tìm này (PDF tải lại đúng sha256); WHO sắp ra hướng dẫn béo phì trẻ em 7/10/2026 (M11) và cập nhật tiêu chí GDM 2026 (đang soạn).
- EMA SmPC Saxenda (31/7/2025), Victoza (20/2/2025), Xenical (10/5/2023): trang EPAR tải lại 2/10/2026 cùng ngày cập nhật; PDF tải lại đúng sha256; hiện hành.
- USPSTF 2021 (prediabetes/ĐTĐ típ 2 và GDM) và 2024 (trẻ em): trang tải lại trùng văn bản (trang trẻ em khác vài ký tự, cùng độ dài); không thấy 'Update in Progress'; USPSTF 2018 người lớn: có 'Update in Progress'.
- IADPSG 2010: không có ấn bản thay; WHO 2013 và ADA 2026 dùng cùng ngưỡng.
- ASMBS/IFSO 2022: hiện hành (Europe PMC XML tải lại trùng).
- KDIGO 2022: hiện hành; bản 2026 đang chỉnh sau lấy ý kiến.
- EASO 2015: có khung EASO 2024/2025/2026 mới hơn; trang EASO Guidelines (2/10/2026) vẫn liệt kê hướng dẫn 2015, không ghi bị thay (S4, M9).
- SIGN 116: có banner 'có thể lỗi thời'; NICE NG28 cập nhật 2/2026 và NG246 (14/1/2025) là nguồn Anh hiện hành (M1, M3).

### Sổ nguồn dựng lại từ các bản ghi (30 nguồn; sổ gốc không tồn tại — S1)

| system | nguồn | n | version_date | băm | tình trạng |
|---|---|---|---|---|---|
| EU_UK | EASO 2015 — European Guidelines for Obesity Management in Adults (Yumuk et al., Obes Facts; do… | 9 | 2015 | 7b5afe64 | Có khung EASO 2024/2025/2026 mới hơn (EASO vẫn liệt kê bản 2015) (S4, M9); XML tải lại trùng |
| EU_UK | EMA — Saxenda (liraglutide 3 mg) SmPC, EPAR product information | 8 | 2025-07-31 | 357d6ea1 | Hiện hành (EPAR 'Product Information' cập nhật 31/7/2025; PDF tải lại đúng sha256) |
| EU_UK | EMA — Victoza (liraglutide) SmPC, EPAR product information | 2 | 2025-02-20 | e9b0ef93 | Hiện hành (EPAR cập nhật 20/2/2025; PDF tải lại đúng sha256) |
| EU_UK | EMA — Xenical (orlistat 120 mg) SmPC, EPAR product information | 11 | 2023-05-10 | 632b9f6a | Hiện hành (EPAR cập nhật 10/5/2023; PDF tải lại đúng sha256) |
| EU_UK | SIGN 116 — Management of diabetes (Scotland; 3/2010, cập nhật 11/2017) | 5 | 2017-11 | 24965cdb | SIGN ghi 'Some recommendations may be out of date'; dược lý ĐTĐ típ 2 đã do SIGN 154 thay; PDF tải lại đúng sha256 |
| OTHER | ASMBS/IFSO 2022 — Indications for Metabolic and Bariatric Surgery (Obes Surg; doi 10.1007/s116… | 4 | 2022 | 6d495c7b | Hiện hành; cmp sai (S3) (XML tải lại trùng) |
| OTHER | IADPSG 2010 — Recommendations on diagnosis and classification of hyperglycemia in pregnancy (D… | 6 | 2010 | 12ea70fe | Không có ấn bản IADPSG thay (XML tải lại trùng) |
| OTHER | KDIGO 2022 — Clinical Practice Guideline for Diabetes Management in CKD (Kidney Int 2022;102(5… | 2 | 2022 | d2889a8b | Hiện hành; bản 2026 đang chỉnh sau lấy ý kiến (đến 13/4/2026); PDF tải lại đúng sha256 |
| US | ADA Standards of Care in Diabetes—2026, §12 Retinopathy, Neuropathy, and Foot Care | 1 | 2026-01-01 | 9071019d | ADA 2026: như §2 (S7) |
| US | ADA Standards of Care in Diabetes—2026, §13 Older Adults (Diabetes Care 49 Suppl 1) | 10 | 2026-01-01 | 5006eede | ADA 2026: như §2 (S7) |
| US | ADA Standards of Care in Diabetes—2026, §2 Diagnosis and Classification (Diabetes Care 49 Supp… | 13 | 2026-01-01 | 926cbab7 | ADA 2026 (online 8/12/2025; chuẩn sống; chưa thấy cập nhật) - S7 |
| US | ADA Standards of Care in Diabetes—2026, §3 Prevention or Delay of Diabetes (Diabetes Care 49 S… | 1 | 2026-01-01 | bce26ad0 | ADA 2026: như §2 (S7) |
| US | ADA Standards of Care in Diabetes—2026, §8 Obesity and Weight Management (Diabetes Care 49 Sup… | 5 | 2026-01-01 | d57fdef2 | ADA 2026: như §2 (S7) |
| US | ADA Standards of Care in Diabetes—2026, §9 Pharmacologic Approaches (Diabetes Care 49 Suppl 1) | 6 | 2026-01-01 | 10179103 | ADA 2026: như §2 (S7) |
| US | USPSTF 2018 — Weight Loss to Prevent Obesity-Related Morbidity and Mortality in Adults: Behavi… | 4 | 2018 | c3f82109 | Còn hiệu lực nhưng trang ghi 'Update in Progress'; locator sai (S5) |
| US | USPSTF 2021 — Gestational Diabetes: Screening (final recommendation) | 1 | 2021-08-10 | 0a0dacc9 | Hiện hành (trang tải lại trùng văn bản) |
| US | USPSTF 2021 — Prediabetes and Type 2 Diabetes: Screening (final recommendation) | 2 | 2021-08-24 | c53c89e6 | Hiện hành (trang tải lại trùng văn bản) |
| US | USPSTF 2024 — High Body Mass Index in Children and Adolescents: Interventions | 1 | 2024 | 9bd22ed7 | Hiện hành (trang tải lại trùng, khác vài ký tự cùng độ dài) |
| WHO_global | WHO 2011 — Use of glycated haemoglobin (HbA1c) in the diagnosis of diabetes mellitus | 1 | 2011 | 5a7d5574 | Hiện hành; PDF tải lại đúng sha256 |
| WHO_global | WHO 2011 — Waist circumference and waist-hip ratio: report of a WHO expert consultation (Genev… | 1 | 2011 | e56fc280 | Hiện hành; PDF tải lại đúng sha256 |
| WHO_global | WHO 2012 — Guideline: sodium intake for adults and children | 1 | 2012 | 1f42c807 | Hiện hành; PDF tải lại đúng sha256 |
| WHO_global | WHO 2013 — Diagnostic criteria and classification of hyperglycaemia first detected in pregnancy | 3 | 2013 | 70afa6fb | Hiện hành nhưng WHO báo cập nhật trong 2026 (tin 25/9/2026); PDF tải lại đúng sha256 |
| WHO_global | WHO 2020 — Guidelines on physical activity and sedentary behaviour | 2 | 2020 | 50b66c44 | Hiện hành; PDF tải lại đúng sha256 |
| WHO_global | WHO 2025 — Guideline on the use of GLP-1 therapies for the treatment of obesity in adults (MAG… | 2 | 2025-12-01 | de35a13b | Hiện hành (1/12/2025); PDF tải lại đúng sha256 |
| WHO_global | WHO 2025 — Recommendations on care for women with diabetes during pregnancy | 2 | 2025-11-14 | fb0dcf41 | Hiện hành (14/11/2025); PDF tải lại đúng sha256 |
| WHO_global | WHO Fact sheet — Healthy diet | 6 | 2026-01-26 | ebdeb979 | Hiện hành (26/1/2026; tải lại trùng văn bản); fact sheet, nguồn gốc là hướng dẫn WHO 2023 (M10) |
| WHO_global | WHO Fact sheet — Obesity and overweight | 2 | 2025-12-08 | dc1d9d01 | Hiện hành (8/12/2025; tải lại trùng văn bản) |
| WHO_global | WHO HEARTS-D 2020 — Diagnosis and management of type 2 diabetes (WHO/UCN/NCD/20.1) | 15 | 2020-04-08 | 71b216b1 | Hiện hành; PDF tải lại đúng sha256; version_date sai (S6) |
| WHO_global | WHO TRS 894 — Obesity: preventing and managing the global epidemic (WHO consultation, 2000) | 5 | 2000 | 265f1fe7 | Hiện hành cho phân loại toàn cầu; phân loại châu Á ở WPRO 2000 (M5); PDF tải lại đúng sha256 |
| WHO_global | WHO/IDF 2006 — Definition and diagnosis of diabetes mellitus and intermediate hyperglycaemia | 4 | 2006 | ae658daa | Hiện hành (WHO chưa thay; HEARTS-D 2020 và ADA 2026 khớp); PDF tải lại đúng sha256 |

## Bản ghi cần sửa

25 bản ghi (3 trong mẫu chính, 22 ngoài mẫu); error: 0.

| bản ghi | trường | vấn đề | đề xuất |
|---|---|---|---|
| 004, 005, 021, 022, 027, 041, 042, 049, 050, 051, 057, 058, 064, 068, 069 | version_date | version_date '2020-04-08' không có trong PDF ('© World Health Organization 2020') và trái trang who.int ('22 April 2020'); sửa thành '2020' hoặc '2020-04-22'. Giá trị, đơn vị, trang đúng. | Sửa version_date thành '2020' (có trong PDF) hoặc '2020-04-22' (trang who.int); áp cho cả 15 bản ghi HEARTS-D (004, 005, 021, 022, 027, 041, 042, 049, 050, 051, 057, 058, 064, 068, 069). |
| 117, 118 (mẫu), 119, 120 (mẫu) | locator | Locator ghi 'Practice Considerations' nhưng trang USPSTF 2018 (băm c3f82109) không có tiêu đề này; sửa thành 'Clinical Considerations - Patient Population Under Consideration'. Giá trị đúng. | Sửa locator thành 'Clinical Considerations - Patient Population Under Consideration' (cả 4 bản ghi USPSTF 2018: 117, 118, 119, 120). |
| 121, 136, 138 (mẫu) | values[0].cmp, values[0].text | cmp '>' (và text '>...') đọc nhầm ký hiệu >= gạch chân (`<underline>&gt;</underline>`) của Europe PMC XML; đổi thành '>=' (BMI >=27,5 / >=25 / >=35). Số và đơn vị đúng. | Đổi cmp thành '>=' và text thành '>=' tương ứng; sửa đồng thời F-121 (>=25), F-136 (>=35), F-138 (>=27,5). |
| 128 | note (ấn bản) | Có khung EASO 2024 mới hơn đổi lập trường về ngưỡng dùng thuốc (EASO vẫn liệt kê hướng dẫn 2015 trên trang Guidelines, chưa ghi là bị thay): tuyên bố 18 (Nat Med 2024;30:2395-2399, doi 10.1038/s41591-024-03095-3, đăng 5/7/2024) đề nghị cân nhắc thuốc ở BMI >=25 kèm tỷ số vòng bụng/chiều cao >0,5 và biến chứng, không phụ thuộc ngưỡng BMI hiện hành; ngưỡng BMI >=30 của F-128 không còn là lập trường mới nhất của EASO. Giá trị đúng cho ấn bản 2015. | Ghi note 'ấn bản EASO 2015; khung EASO 2024 mới hơn đổi ngưỡng dùng thuốc: xem bản ghi mới' và thêm bản ghi EASO 2024 (statement 18; BMI >=25 + WHtR >0,5 + biến chứng; đọc từ bản đệm Nature Medicine, chưa có trong kho). |
| 129 | note (ấn bản) | Như F-128: ngưỡng BMI >=27 kèm bệnh đồng mắc của EASO 2015 bị tuyên bố 18 của khung EASO 2024 (BMI >=25 + WHtR >0,5 + biến chứng) thay. | Như F-128 (ghi ấn bản cũ + thêm bản ghi EASO 2024). |
| 156 | note, locator, population_match, values[0].label | Nhãn not_indicated và chữ 'không khuyến cáo' dựa vào tờ hướng dẫn bệnh nhân (tr. PDF 23); SmPC 4.6 chỉ ghi 'Caution should be exercised when prescribing to pregnant women'. Sửa note, tách hai vị trí trong locator, đặt population_match='partial'. | Sửa note: 'SmPC 4.6: thận trọng; tờ hướng dẫn (tr. PDF 23): không khuyến cáo; không xếp chống chỉ định'; locator tách rõ hai vị trí; đặt population_match='partial'. |

## Kiểm cơ học toàn tệp

- 135/135 qua schema ForeignRecord (pydantic, extra=forbid); record_id không trùng; 27 khoảng trống trong dãy 001-162 (bản ghi đã bỏ); F-153 và F-154 trùng nội dung (source, locator, values) nhưng khác topic - hợp lệ.
- 30/30 page_sha256 (30 nguồn) có trong chỉ mục bản đệm; băm lại tệp đệm khớp; url và fetched_at khớp chỉ mục; không băm nào thuộc nhóm trang chặn (block_hashes).
- Tải lại trong bộ nhớ 2/10/2026 (không ghi bản đệm): 15/15 URL dạng PDF cho đúng sha256 đã ghi (gồm 3 PDF EMA SmPC); trang HTML: 3 XML Europe PMC, 3/4 trang USPSTF (trang thứ tư khác vài ký tự, cùng độ dài) và 2 fact sheet WHO trùng văn bản; 6 chương ADA trên PMC trả trang chống bot khi tải bằng requests nên không so được (xem S7).
- Độ dài trường chữ <= 200 (lớn nhất: source 130, note 106, topic 92, locator 90, text 58); dãy từ trùng nguồn dài nhất 9 từ (tiêu đề bảng trong locator F-016), không chép đoạn văn.
- Khóa thuốc (metformin, insulin, glibenclamide, liraglutide, semaglutide) đều có trong configs/grading.yaml; thiếu tirzepatide (đã ghi ở F-162).
- Số-đơn vị gần nhau trên nguồn đã băm, theo trang locator khi là PDF (mã riêng, không phải cổng dự án): 141 mục số, 7 dòng báo (F-089 hai mục, F-110, F-111, F-112, F-113, F-148) - đã đọc tay: đều báo nhầm (bảng BMI hai chữ số thập phân trong PDF quét, ô bảng IADPSG tách đơn vị, câu viết chữ 'one hour').
- Khoảng (lo khác hi): 39/39 mục có hai số liền kề (<= 90 ký tự) trong nguồn, và trên đúng trang locator khi là PDF.
- Quy đổi mg/dL <-> mmol/L trong cùng bản ghi: hệ số 17-19 ở mọi cặp; số trong text khớp lo/hi ở mọi mục.
- Chuỗi trích dạng 'dấu nháy đơn' trong bằng chứng của phiên trước: 109 chuỗi, 31 không tìm thấy nguyên văn - đã xem toàn bộ danh sách và kiểm trực tiếp các chuỗi có nghĩa (KDIGO, USPSTF, EASO, ASMBS XML thô): do ký hiệu (>= thay ≥), thẻ XML, câu tiếng Việt hoặc ghép nhiều đoạn; nguồn đúng.
- foreign_store --only diabetes_obesity (chỉ đọc): 149 bản ghi (135 + 14 pilot), 0 bị loại - nhưng cổng lỏng (S2).
- system theo nguồn nhất quán: US 44 (ADA 36, USPSTF 8), WHO_global 44, EU_UK 35 (EMA 21, EASO 9, SIGN 5), OTHER 12 (IADPSG 6, ASMBS/IFSO 4, KDIGO 2), WHO_WPRO 0.
- Quét 30 bản đệm tìm câu chỉ thị cho AI: 3 khớp từ khóa, đều vô hại (xem cuối báo cáo).
- Tệp nhóm không bị sửa: sha256 trước và sau kiểm đều f368589c19a52c33...; không ghi tệp nào ngoài hai tệp báo cáo (bản đệm dự án, chỉ mục, tệp pilot, src, configs đều không đổi).

## Phán quyết từng bản ghi — mẫu chính (25)

Tiêu chí: (a) giá trị + đơn vị; (b) quần thể/bối cảnh đúng topic; (c) phiên bản/năm, ấn bản mới hơn; (d) system; (e) không chép đoạn văn. `ok` = đủ (a)–(e); `fix` = giá trị đúng nhưng một trường công bố (locator/ngày/ghi chú/system/topic/cmp/ấn bản) sai hoặc gây hiểu lầm; `error` = giá trị/đơn vị/quần thể không được nguồn ủng hộ.

| record | dòng | phán quyết | a | b | c | d | e |
|---|---|---|---|---|---|---|---|
| 002 | 2 | **ok** | ok | ok | ok | ok | ok |
| 033 | 24 | **ok** | ok | ok | ok | ok | ok |
| 036 | 27 | **ok** | ok | ok | ok | ok | ok |
| 044 | 35 | **ok** | ok | ok | ok | ok | ok |
| 046 | 37 | **ok** | ok | ok | ok | ok | ok |
| 052 | 42 | **ok** | ok | ok | ok | ok | ok |
| 076 | 58 | **ok** | ok | ok | ok | ok | ok |
| 080 | 62 | **ok** | ok | ok | ok | ok | ok |
| 102 | 78 | **ok** | ok | ok | ok | ok | ok |
| 106 | 79 | **ok** | ok | ok | ok | ok | ok |
| 109 | 82 | **ok** | ok | ok | ok | ok | ok |
| 115 | 88 | **ok** | ok | ok | ok | ok | ok |
| 118 | 91 | **fix** | ok | ok | ok | ok | ok |
| 120 | 93 | **fix** | ok | ok | ok | ok | ok |
| 122 | 95 | **ok** | ok | ok | ok | ok | ok |
| 125 | 98 | **ok** | ok | ok | ok | ok | ok |
| 131 | 104 | **ok** | ok | ok | ok | ok | ok |
| 133 | 106 | **ok** | ok | ok | ok | ok | ok |
| 138 | 111 | **fix** | fix | ok | ok | ok | ok |
| 140 | 113 | **ok** | ok | ok | ok | ok | ok |
| 142 | 115 | **ok** | ok | ok | ok | ok | ok |
| 143 | 116 | **ok** | ok | ok | ok | ok | ok |
| 154 | 127 | **ok** | ok | ok | ok | ok | ok |
| 155 | 128 | **ok** | ok | ok | ok | ok | ok |
| 160 | 133 | **ok** | ok | ok | ok | ok | ok |

### F-diabetes_obesity-002 (dòng 2) — OK
- Bằng chứng (phiên 1): Bản đệm ae658daa: tr. PDF 7 (Recommendation 1) và tr. PDF 9 (bảng tóm tắt) có '2-h plasma glucose ≥11.1 mmol/l (200 mg/dl)'; chú thích bảng nêu glucose tĩnh mạch 2 giờ sau 75 g.
- Kiểm lại: tr. PDF 7 (Recommendation 1) và tr. PDF 9 (bảng): '>= 11.1mmol/l (200mg/dl)' glucose huyết tương 2 giờ; không có từ nào về thai kỳ (phạm vi 'không mang thai' là suy luận).
- Lưu ý nhỏ: 'không mang thai' là suy luận phạm vi (báo cáo 2006 không nêu thai kỳ; thai kỳ do WHO 2013 phủ) - chấp nhận được.

### F-diabetes_obesity-033 (dòng 24) — OK
- Bằng chứng (phiên 1): Bản đệm 5006eede (PMC12690186, §13): Table 13.2, hàng 'Healthy', cột 'Fasting or preprandial glucose' = 80-130 mg/dL (4.4-7.2 mmol/L).
- Kiểm lại: ADA §13 Table 13.2 (đọc cả bảng): hàng Healthy, cột glucose lúc đói/trước ăn = 80-130 mg/dL.

### F-diabetes_obesity-036 (dòng 27) — OK
- Bằng chứng (phiên 1): Bản đệm 5006eede: Table 13.2, hàng 'Complex/intermediate', cột 'Bedtime glucose' = 100-180 mg/dL (5.6-10.0 mmol/L); (đường huyết lúc đói của nhóm này là 90-150).
- Kiểm lại: Table 13.2, hàng Complex/intermediate, cột glucose lúc đi ngủ = 100-180 mg/dL.

### F-diabetes_obesity-044 (dòng 35) — OK
- Bằng chứng (phiên 1): Bản đệm 10179103 (PMC12690185, §9), tiểu mục 'Glucose-Lowering Therapy for People With Chronic Kidney Disease': metformin không khởi trị khi eGFR <45; giảm liều khi eGFR <45; ngừng khi <30 (Table 9.2: chống chỉ định eGFR <30).
- Kiểm lại: ADA §9, mục CKD: không khởi trị metformin khi eGFR <45, giảm liều khi <45, ngừng khi <30 (câu có ở hai chỗ).
- Lưu ý nhỏ: locator mơ hồ (không nêu tiêu đề tiểu mục); đề xuất ghi 'tiểu mục Glucose-Lowering Therapy for People With CKD'. Giá trị <45 đúng; mốc ngừng <30 không có trong bản ghi (là khe khác).

### F-diabetes_obesity-046 (dòng 37) — OK
- Bằng chứng (phiên 1): Bản đệm d2889a8b (KDIGO 2022): tr. PDF 21 (khung điều trị: 'SGLT2i Initiate eGFR ≥20') và tr. PDF 23 ('Eligible patients: eGFR ≥20 ml/min/1.73 m2'); lặp ở tr. 32, 48.
- Kiểm lại: KDIGO tr. PDF 21 ('SGLT2i (Initiate eGFR >=20') và tr. PDF 23 ('Eligible patients: eGFR >=20 ml/min/1.73 m2').
- Lưu ý nhỏ: Như F-045: bản 2026 đang chỉnh, chưa công bố.

### F-diabetes_obesity-052 (dòng 42) — OK
- Bằng chứng (phiên 1): Bản đệm 10179103 (§9): Recommendation 9.20 (mức bằng chứng E): cân nhắc khởi trị insulin khi A1C >10% (>86 mmol/mol) hoặc glucose >=300 mg/dL.
- Kiểm lại: ADA Rec 9.20: 'A1C >10% [>86 mmol/mol] or blood glucose >=300 mg/dL'.

### F-diabetes_obesity-076 (dòng 58) — OK
- Bằng chứng (phiên 1): Bản đệm ebdeb979 (WHO Healthy diet, ghi ngày 26 January 2026), mục Fats: người lớn tối thiểu 15% năng lượng từ chất béo, hạn chế <=30%.
- Kiểm lại: WHO Healthy diet (trang ghi 26/1/2026; tải lại 2/10/2026 cùng ngày): mục Fats nêu tối thiểu 15% và <=30% năng lượng.
- Lưu ý nhỏ: Nguồn là bản tin (fact sheet); hướng dẫn gốc WHO 2023 về tổng chất béo là nguồn chính hơn - xem mục thiếu nguồn.

### F-diabetes_obesity-080 (dòng 62) — OK
- Bằng chứng (phiên 1): Bản đệm ebdeb979, mục Carbohydrates (tiêu đề đứng trước câu): người >10 tuổi >=400 g rau quả/ngày (2-5 tuổi >=250 g; 6-9 tuổi >=350 g).
- Kiểm lại: cùng trang, mục Carbohydrates: người >10 tuổi >=400 g rau quả/ngày (2-5 tuổi 250 g; 6-9 tuổi 350 g).

### F-diabetes_obesity-102 (dòng 78) — OK
- Bằng chứng (phiên 1): Bản đệm 24965cdb (SIGN 116, 'Updated November 2017' tr. 1): tr. PDF 15 (Key recommendations, mức B) và tr. PDF 58 (§7.8.3): metformin hoặc glibenclamide 'may be considered' như thuốc hạ glucose ban đầu ở ĐTĐ thai kỳ.
- Kiểm lại: SIGN 116 tr. PDF 15 và 58: 'Metformin or glibenclamide may be considered' (mức B).
- Lưu ý nhỏ: Tương ứng UK hiện hành cho ĐTĐ thai kỳ là NICE NG3 (metformin đầu tay) - không có trong sổ, xem mục thiếu nguồn.
- Lưu ý nhỏ: NICE NG3 (UK hiện hành) đặt metformin làm thuốc đề nghị khi mục tiêu chưa đạt sau 1-2 tuần: theo kết quả tìm kiếm trích trang NICE, chưa đọc trực tiếp (M2).

### F-diabetes_obesity-106 (dòng 79) — OK
- Bằng chứng (phiên 1): Bản đệm fb0dcf41 (WHO 2025, 76 trang PDF): tr. PDF 28 (in 12), phần Remarks của Recommendation 1: '150 minutes per week of moderate-intensity aerobic activity' theo khuyến cáo WHO cho thai phụ nói chung.
- Kiểm lại: WHO 2025 tr. PDF 28 (Remarks): '150 minutes per week of moderate-intensity aerobic activity' theo khuyến cáo WHO cho thai phụ nói chung; ngày 14/11/2025 khớp trang who.int (băm 4bd3af8b).

### F-diabetes_obesity-109 (dòng 82) — OK
- Bằng chứng (phiên 1): Bản đệm 12ea70fe (PMC2827530, Diabetes Care 2010): Table 1, phần 'To diagnose overt diabetes in pregnancy': Random plasma glucose >=11.1 mmol/l (200 mg/dl) + xác nhận bằng FPG/A1C; Table 2: lần khám thai đầu.
- Kiểm lại: IADPSG Table 1 (đọc cả bảng): 'Random plasma glucose >=11.1 mmol/l (200 mg/dl) + confirmation'.

### F-diabetes_obesity-115 (dòng 88) — OK
- Bằng chứng (phiên 1): Bản đệm dc1d9d01 (WHO Obesity and overweight, 8 December 2025): Overview > Definition > Adults: thừa cân BMI >=25; béo phì BMI >=30.
- Kiểm lại: WHO Obesity and overweight (8/12/2025, tải lại cùng ngày): 'overweight is a BMI greater than or equal to 25; obesity ... 30'.

### F-diabetes_obesity-118 (dòng 91) — FIX
- Bằng chứng (phiên 1): Bản đệm c3f82109 (USPSTF 2018): 'obesity is a BMI of 30 or higher' và 'Adults with a BMI >=30' - giá trị đúng.
- Kiểm lại: USPSTF 2018: trang không có 'Practice Considerations' (0 lần); tiêu đề là 'Clinical Considerations > Patient Population Under Consideration'; câu 'obesity is a BMI of 30 or higher' đúng.
- VẤN ĐỀ: locator ghi 'Practice Considerations' nhưng tiêu đề này không có trong trang đã băm (không có kết quả cho 'Practice Considerations'); tiêu đề thật là 'Clinical Considerations > Patient Population Under Consideration'.
- Lưu ý nhỏ: Như F-117: USPSTF 2018 đang được cập nhật.
- Đề xuất sửa: Sửa locator thành 'Clinical Considerations - Patient Population Under Consideration'.

### F-diabetes_obesity-120 (dòng 93) — FIX
- Bằng chứng (phiên 1): Bản đệm c3f82109: 'class 2 (BMI of 35.0 to 39.9), or class 3 (BMI of >=40)' - khoảng 35,0-39,9 đúng.
- Kiểm lại: cùng trang: 'class 2 (BMI of 35.0 to 39.9), or class 3 (BMI of >=40)'; locator sai như F-118.
- VẤN ĐỀ: Cùng lỗi locator như F-118: 'Practice Considerations' không tồn tại trong trang.
- Lưu ý nhỏ: Như F-117.
- Đề xuất sửa: Sửa locator thành 'Clinical Considerations - Patient Population Under Consideration'.

### F-diabetes_obesity-122 (dòng 95) — OK
- Bằng chứng (phiên 1): Bản đệm 7b5afe64 (EASO 2015, PMC5644856): 'central obesity in Europids as a WC of >=94 cm in men and >=80 cm in non-pregnant women (IDF)'; 'Lower cut-off points ... different ethnic groups'.
- Kiểm lại: EASO 2015 (Europe PMC XML): 'WC of >=94 cm in men and >=80 cm in non-pregnant women' (IDF, Europid).
- Lưu ý nhỏ: Ấn bản EASO 2015 đã có khung EASO 2024 (dùng tỷ số vòng bụng/chiều cao thay vòng bụng trong chẩn đoán); ngưỡng IDF >=94/>=80 cm vẫn đúng như IDF nhưng không còn là tiêu chí của EASO hiện hành.

### F-diabetes_obesity-125 (dòng 98) — OK
- Bằng chứng (phiên 1): Bản đệm 7b5afe64 (EASO 2015, PMC5644856): 'WC is measured in the horizontal plane midway in the distance of the superior iliac crest and the lower margin of the last rib'. Nhãn midpoint_rib_iliac khớp từ vựng cat_options của mẩu A-2892_2022-008.
- Kiểm lại: cùng nguồn: 'WC is measured in the horizontal plane midway ... iliac crest ... last rib'.
- Lưu ý nhỏ: Đây là mô tả kỹ thuật đo (không phải khuyến cáo có mức bằng chứng); chấp nhận được cho khe 'vị trí đặt thước'.

### F-diabetes_obesity-131 (dòng 104) — OK
- Bằng chứng (phiên 1): Bản đệm 7b5afe64, mục 'Pharmacological Treatment': đánh giá hiệu quả sau 3 tháng đầu; tiếp tục nếu giảm >5% (không ĐTĐ) và >3% (ĐTĐ), mức grade A. Ghi chú bản ghi 'Người ĐTĐ: >3%' đúng.
- Kiểm lại: EASO mục Pharmacological Treatment: sau 3 tháng đầu; tiếp tục nếu >5% (không ĐTĐ) và >3% (ĐTĐ), grade A.
- Lưu ý nhỏ: Ngưỡng cho người ĐTĐ (>3%) chỉ nằm trong note, không có bản ghi riêng; nếu khe MoH dành cho ĐTĐ típ 2 thì nên tách thêm một bản ghi (3%).
- Lưu ý nhỏ: Như F-130 (ấn bản EASO 2015).

### F-diabetes_obesity-133 (dòng 106) — OK
- Bằng chứng (phiên 1): Bản đệm d57fdef2 (PMC12690172, §8), mục 'Approved Obesity Pharmacotherapy': thuốc FDA duyệt cho BMI >=30 hoặc >=27 kèm >=1 bệnh đồng mắc liên quan béo phì.
- Kiểm lại: ADA §8: thuốc FDA duyệt cho BMI >=30 hoặc >=27 kèm >=1 bệnh đồng mắc.
- Lưu ý nhỏ: Ngưỡng 27 là chỉ định ghi nhãn FDA do ADA nhắc lại, không phải khuyến cáo riêng của ADA; population_match=partial là hợp lý.

### F-diabetes_obesity-138 (dòng 111) — FIX
- Bằng chứng (phiên 1): Bản đệm 6d495c7b (Europe PMC XML của PMC9834364): câu khuyến cáo ghi '>' kèm thẻ `<underline>`, tức ký hiệu >= của tạp chí: 'BMI `<underline>&gt;</underline>`27.5 kg/m2 should be offered MBS'; cùng tài liệu nhiều chỗ khác ghi rõ 'BMI ≥35 kg/m2'. Số 27,5 và đơn vị đúng.
- Kiểm lại trên XML thô: 'BMI `<underline>&gt;</underline>`27.5 kg/m2 should be offered MBS'; ở cùng tài liệu, cùng ký hiệu gạch chân dùng cho tiêu chí NIH 1991 (BMI >40 hoặc >35 kèm bệnh) vốn là >=; câu thường ghi 'BMI >=35 kg/m2'. Vậy cmp đúng là '>='.
- VẤN ĐỀ: cmp='>' và text 'BMI >27,5' đọc nhầm ký hiệu gạch chân (>= theo tạp chí). Tại biên 27,5 'lớn hơn' và 'lớn hơn hoặc bằng' cho kết quả khác. Cùng lỗi ở F-121 (25) và F-136 (35) ngoài mẫu.
- Đề xuất sửa: Đổi cmp thành '>=' và text thành 'BMI ≥27,5 nên được đề nghị phẫu thuật'; áp cùng sửa cho F-121 (≥25) và F-136 (≥35). Nếu muốn giữ '>' phải có bản gốc SOARD ghi '>' (không có trong bản đệm).

### F-diabetes_obesity-140 (dòng 113) — OK
- Bằng chứng (phiên 1): Bản đệm 357d6ea1 (Saxenda SmPC), tr. PDF 2, mục 4.1: BMI >=27 đến <30 kg/m2 kèm >=1 bệnh đồng mắc liên quan cân nặng (người lớn). Ngày 31/07/2025 = 'Last updated' của 'EPAR - Product Information' trên trang EPAR (bản đệm ba0873ec); PDF không tự ghi ngày sửa đổi.
- Kiểm lại: Saxenda SmPC tr. PDF 2 mục 4.1: '>= 27 kg/m2 to <30 kg/m2 ... at least one weight-related comorbidity'; trang EPAR (băm ba0873ec): 'Saxenda : EPAR - Product Information ... Last updated: 31/07/2025' (tải lại 2/10/2026 vẫn vậy; PDF tải lại ra đúng sha256).
- Lưu ý nhỏ: page_sha256 chỉ băm PDF; ngày phiên bản lấy từ trang EPAR (băm khác) - nên ghi trong note.

### F-diabetes_obesity-142 (dòng 115) — OK
- Bằng chứng (phiên 1): Bản đệm 357d6ea1, mục 4.2 (tr. PDF 4), Table 3: liều duy trì 3,0 mg/ngày; 'Daily doses higher than 3.0 mg are not recommended'.
- Kiểm lại: mục 4.2 (tr. PDF 4): 'Daily doses higher than 3.0 mg are not recommended'; Table 3: duy trì 3,0 mg.

### F-diabetes_obesity-143 (dòng 116) — OK
- Bằng chứng (phiên 1): Bản đệm 357d6ea1, mục 4.2 (tr. PDF 4): tăng liều từng bước 0,6 mg, cách nhau ít nhất một tuần (Table 3: 0,6/1,2/1,8/2,4 mg, mỗi bước 1 tuần, duy trì 3,0 mg).
- Kiểm lại: mục 4.2: tăng 0,6 mg mỗi bước, cách ít nhất một tuần; Table 3: 0,6/1,2/1,8/2,4 mg, duy trì 3,0 mg.

### F-diabetes_obesity-154 (dòng 127) — OK
- Bằng chứng (phiên 1): Bản đệm 632b9f6a (Xenical SmPC), mục 4.3 (tr. PDF 2): chống chỉ định gồm chronic malabsorption syndrome, cholestasis, breast-feeding. Ngày 10/05/2023 = 'Last updated' của Product Information trên trang EPAR (bản đệm 6fe9d56d).
- Kiểm lại: Xenical SmPC mục 4.3 (tr. PDF 2): chống chỉ định gồm 'Chronic malabsorption syndrome', 'Cholestasis', 'Breast-feeding'; EPAR 'Product Information' cập nhật 10/05/2023 (băm 6fe9d56d).

### F-diabetes_obesity-155 (dòng 128) — OK
- Bằng chứng (phiên 1): Bản đệm 632b9f6a, mục 4.3 (tr. PDF 2): 'Breast-feeding' là chống chỉ định. Nhãn not_indicated được chọn khớp từ vựng cat_options {not_indicated, indicated} của mẩu A-2892_2022-044..046 (Bộ Y tế: không khuyến cáo dùng thuốc béo phì ở thai phụ/cho con bú); đã đối chiếu mẩu.
- Kiểm lại: mục 4.3 và 4.6: 'orlistat is contra-indicated during breast-feeding'.
- Lưu ý nhỏ: SmPC dùng 'contraindicated' (mạnh hơn 'không khuyến cáo'); ánh xạ cùng một nhãn là phán đoán, nên giữ ghi chú. Mẩu A-2892_2022-044 mô tả quần thể 'đang mang thai' còn nguồn nước ngoài chống chỉ định khi cho con bú.
- Lưu ý nhỏ: Nhãn 'not_indicated' dùng cho điều SmPC gọi là chống chỉ định (F-153/154 cùng mục 4.3 dùng 'contraindicated'): ánh xạ theo từ vựng cat_options của mẩu, dễ làm trạng thái khớp/xung đột lệch.

### F-diabetes_obesity-160 (dòng 133) — OK
- Bằng chứng (phiên 1): Bản đệm 9bd22ed7 (USPSTF, Final Recommendation Statement June 18, 2024): trẻ và thiếu niên >=6 tuổi có 'high BMI (>=95th percentile for age and sex)' -> can thiệp hành vi chuyên sâu (grade B).
- Kiểm lại: USPSTF 2024 (ngày 18/6/2024 trên trang): 'high body mass index (BMI) (>=95th percentile for age and sex)', trẻ >=6 tuổi, grade B.
- Lưu ý nhỏ: version_date chỉ ghi năm '2024'; trang ghi ngày 18/06/2024 (chính xác hơn).

## Kiểm mở rộng — 110 bản ghi ngoài mẫu

Phiên 1 đọc từng bản ghi; phiên 2 kiểm lại bằng mã trên toàn bộ và đọc tay như đã nêu ở đầu báo cáo. Đây là kiểm bổ sung, không thay cho mẫu ngẫu nhiên.

| record | dòng | nguồn | phán quyết | ghi chú ngắn |
|---|---|---|---|---|
| 001 | 1 | WHO/IDF 2006 | **ok** | Bản đệm ae658daa (WHO/IDF 2006) tr. PDF 7 và 9: FPG >=7,0 mmol/l (126 mg/dl). |
| 003 | 3 | WHO 2011 | **ok** | Bản đệm 5a7d5574 (WHO 2011 HbA1c), tr. PDF 3: 'An HbA1c of 6.5% is recommended as the cut point for diagnosing diabetes'. |
| 004 | 4 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 005 | 5 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 006 | 6 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 (ADA §2) Table 2.1: FPG >=126 mg/dL (>=7,0 mmol/L); nhịn đói = không nạp năng lượng >=8 giờ. |
| 007 | 7 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 Table 2.1: 2-h PG >=200 mg/dL (75 g OGTT). |
| 008 | 8 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 (ADA §2): Table 2.1 'Criteria for the diagnosis of diabetes in nonpregnant individuals': A1C >=6.5% (>=48 mmol/mol). |
| 009 | 9 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 Table 2.1: 'Fasting is defined as no caloric intake for at least 8 h'. |
| 010 | 10 | WHO/IDF 2006 | **ok** | Bản đệm ae658daa tr. PDF 9: IFG = FPG 6,1-6,9 mmol/l (110-125 mg/dl) và 2 giờ <7,8. |
| 011 | 11 | WHO/IDF 2006 | **ok** | Bản đệm ae658daa tr. PDF 9: IGT = FPG <7,0 và glucose 2 giờ >=7,8 và <11,1 mmol/l (140-200 mg/dl). |
| 012 | 12 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 Table 2.2: IFG = FPG 100 mg/dL (5,6) đến 125 mg/dL (6,9). |
| 013 | 13 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 Table 2.2: IGT = 2-h PG 140 mg/dL (7,8) đến 199 mg/dL (11,0). |
| 014 | 14 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 Recommendation 2.12b: với những người khác, bắt đầu sàng lọc từ 35 tuổi (mức B). |
| 015 | 15 | USPSTF 2021 | **ok** | Bản đệm c53c89e6 (USPSTF 2021 tiền ĐTĐ/ĐTĐ típ 2): người lớn 35-70 tuổi thừa cân/béo phì (BMI >=25 và >=30), không mang thai, chăm sóc ban đầu. |
| 016 | 16 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 Table 2.5 mục 1: thừa cân/béo phì (BMI >=25 hoặc >=23 ở người gốc Á) kèm >=1 yếu tố nguy cơ. |
| 017 | 17 | USPSTF 2021 | **ok** | Bản đệm c53c89e6 (USPSTF 2021 tiền ĐTĐ/ĐTĐ típ 2): 'Screening every 3 years may be a reasonable approach'; khoảng tối ưu chưa chắc chắn. Tiêu đề 'Pra… |
| 018 | 18 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 Recommendation 2.12c: lặp lại sàng lọc với khoảng cách tối thiểu 3 năm là hợp lý (mức C). |
| 021 | 19 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 022 | 20 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 027 | 21 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 031 | 22 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 5006eede Table 13.2, hàng Healthy: A1C <7.0-7.5%. |
| 032 | 23 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 5006eede Table 13.2, hàng Complex/intermediate: A1C <8.0%. |
| 034 | 25 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 5006eede Table 13.2, hàng Healthy: bedtime glucose 80-180 mg/dL. |
| 035 | 26 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 5006eede Table 13.2, hàng Complex/intermediate: fasting/preprandial 90-150 mg/dL. |
| 037 | 28 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 5006eede Table 13.2, hàng Very complex/poor health: fasting/preprandial 100-180 mg/dL; 'Avoid reliance on A1C'. |
| 038 | 29 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 5006eede Table 13.2, hàng Very complex/poor health: bedtime 110-200 mg/dL. |
| 039 | 30 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 5006eede Table 13.2, hàng Healthy: huyết áp <130/80 mmHg. |
| 040 | 31 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 5006eede Table 13.2, hàng Very complex/poor health: huyết áp <140/90 mmHg. |
| 041 | 32 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 042 | 33 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 043 | 34 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 10179103 (ADA §9) Table 9.2: metformin 'Contraindicated with eGFR <30'; phần CKD: ngừng khi eGFR <30. |
| 045 | 36 | KDIGO 2022 | **ok** | Bản đệm d2889a8b (KDIGO 2022) tr. PDF 27: Recommendation 4.1.1 (metformin khi eGFR >=30; chữ trong PDF hiện thành dấu khác cho >=) và Figure 27: 'eGF… |
| 048 | 38 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 10179103, mục Basal Insulin: liều khởi đầu ước tính 0,1-0,2 đơn vị/kg/ngày. |
| 049 | 39 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 050 | 40 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 051 | 41 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 053 | 43 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 10179103 Recommendation 9.20: cân nhắc insulin khi glucose >=300 mg/dL (>=16,7 mmol/L). |
| 054 | 44 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 10179103 Recommendation 9.14: đánh giá lại kế hoạch thuốc định kỳ (ví dụ mỗi 3-6 tháng); mức E. |
| 055 | 45 | EMA | **ok** | Bản đệm e9b0ef93 (Victoza SmPC) tr. PDF 2, mục 4.2: liều khởi đầu 0,6 mg liraglutide mỗi ngày. |
| 056 | 46 | EMA | **ok** | Bản đệm e9b0ef93 (Victoza SmPC) tr. PDF 2, mục 4.2: 'Daily doses higher than 1.8 mg are not recommended'; tăng lên 1,8 mg sau >=1 tuần ở 1,2 mg. Ngày… |
| 057 | 47 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 058 | 48 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 060 | 49 | SIGN 116 | **ok** | Bản đệm 24965cdb: Key recommendations 2.5 (tr. PDF 15) tâm trương <=80 mmHg (A), tâm thu <130 mmHg (D); mục 2.7 (tr. PDF 16): <130/80 để phòng bệnh m… |
| 064 | 50 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 068 | 51 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 069 | 52 | WHO HEARTS-D 2020 | **fix** | version_date '2020-04-08' không có trong PDF đã băm (chỉ '© World Health Organization 2020'; metadata PDF tạo 21/04/2020) và trang who.int/publicatio… |
| 070 | 53 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm d57fdef2 (ADA §8) Recommendation 8.8a: thâm hụt 500-750 kcal/ngày (tư vấn >=16 buổi/6 tháng). |
| 071 | 54 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm bce26ad0 (ADA §3): Recommendation 3.3: giảm cân ít nhất 5-7% cân nặng ban đầu (kèm >=150 phút/tuần hoạt động vừa); mức bằng chứng A. |
| 072 | 55 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 9071019d (ADA §12): Recommendation 12.5: nếu không có bệnh võng mạc ở >=1 lần khám hằng năm và chỉ số đường huyết trong mục tiêu thì 'screeni… |
| 074 | 56 | WHO 2012 | **ok** | Bản đệm 1f42c807 (WHO 2012 natri), tr. PDF 10: khuyến cáo mạnh giảm natri xuống <2 g/ngày (muối 5 g/ngày) ở người lớn. |
| 075 | 57 | WHO Fact sheet | **ok** | Bản đệm ebdeb979 (WHO Healthy diet, 26 January 2026) mục Fats: chất béo bão hòa không quá 10% năng lượng. |
| 077 | 59 | WHO Fact sheet | **ok** | Bản đệm ebdeb979 mục Protein: 10-15% năng lượng thường đủ cho người lớn. |
| 078 | 60 | WHO Fact sheet | **ok** | Bản đệm ebdeb979 mục Carbohydrates: khoảng 45-75% năng lượng. |
| 079 | 61 | WHO Fact sheet | **ok** | Bản đệm ebdeb979 mục Carbohydrates: người >10 tuổi >=25 g chất xơ/ngày. |
| 081 | 63 | WHO 2013 | **ok** | Bản đệm 70afa6fb (WHO 2013) Recommendation 3, tr. PDF 5 và 37: FPG 5,1-6,9 mmol/l (92-125 mg/dl). |
| 082 | 64 | WHO 2013 | **ok** | Bản đệm 70afa6fb (WHO 2013), Recommendation 3, tr. PDF 5 và 37: ĐTĐ thai kỳ khi glucose 1 giờ >=10,0 mmol/l (180 mg/dl) sau 75 g. |
| 083 | 65 | WHO 2013 | **ok** | Bản đệm 70afa6fb Recommendation 3, tr. PDF 5 và 37: glucose 2 giờ 8,5-11,0 mmol/l (153-199 mg/dl). |
| 084 | 66 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 Table 2.8 (One-step): chẩn đoán khi bất kỳ giá trị đạt hoặc vượt: đói 92 mg/dL (5,1). |
| 085 | 67 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 Table 2.8 (One-step): 1 giờ 180 mg/dL (10,0). |
| 086 | 68 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 Table 2.8 (One-step): 2 giờ 153 mg/dL (8,5). |
| 087 | 69 | IADPSG 2010 | **ok** | Bản đệm 12ea70fe (IADPSG 2010) Table 1: FPG 5,1 mmol/l (92 mg/dl) chẩn đoán ĐTĐ thai kỳ. |
| 088 | 70 | IADPSG 2010 | **ok** | Bản đệm 12ea70fe Table 1: glucose 1 giờ 10,0 mmol/l (180 mg/dl). |
| 089 | 71 | IADPSG 2010 | **ok** | Bản đệm 12ea70fe Table 1: glucose 2 giờ 8,5 mmol/l (153 mg/dl) (ô bảng tách đơn vị nên kiểm tự động báo nhầm). |
| 090 | 72 | SIGN 116 | **ok** | Bản đệm 24965cdb (SIGN 116) §7.8.2, tr. PDF 57: tiêu chí quốc tế 75 g OGTT: đói >=5,1 mmol/l. |
| 091 | 73 | SIGN 116 | **ok** | Bản đệm 24965cdb §7.8.2, tr. PDF 57: một giờ >=10 mmol/l. |
| 092 | 74 | SIGN 116 | **ok** | Bản đệm 24965cdb §7.8.2, tr. PDF 57: hai giờ >=8,5 mmol/l. |
| 093 | 75 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm 926cbab7 Recommendation 2.32: sàng lọc ĐTĐ thai kỳ ở tuần 24-28 (mức A). |
| 094 | 76 | USPSTF 2021 | **ok** | Bản đệm 0a0dacc9 (USPSTF GDM, Final Recommendation Statement August 10, 2021): sàng lọc ĐTĐ thai kỳ ở thai phụ không triệu chứng từ 24 tuần trở đi (g… |
| 101 | 77 | WHO 2025 | **ok** | Bản đệm fb0dcf41 (WHO 2025) tr. PDF 15, bảng tóm tắt, khuyến cáo số 17: ĐTĐ thai kỳ không đạt mục tiêu bằng dinh dưỡng/vận động, bắt đầu metformin ho… |
| 107 | 80 | IADPSG 2010 | **ok** | Bản đệm 12ea70fe Table 1, phần overt diabetes: FPG >=7,0 mmol/l (126 mg/dl). |
| 108 | 81 | IADPSG 2010 | **ok** | Bản đệm 12ea70fe Table 1, phần overt diabetes: A1C >=6,5% (chuẩn DCCT/UKPDS). |
| 110 | 83 | WHO TRS 894 | **ok** | Bản đệm 265f1fe7 (WHO TRS 894) Table 2.1, tr. PDF 21: thiếu cân BMI <18,50 (kiểm tự động báo nhầm vì bảng ghi 2 chữ số thập phân). |
| 111 | 84 | WHO TRS 894 | **ok** | Bản đệm 265f1fe7 Table 2.1: bình thường 18,50-24,99. |
| 112 | 85 | WHO TRS 894 | **ok** | Bản đệm 265f1fe7 Table 2.1: tiền béo phì 25,00-29,99; thừa cân >=25,00. |
| 113 | 86 | WHO TRS 894 | **ok** | Bản đệm 265f1fe7 Table 2.1: béo phì độ I 30,00-34,99. |
| 114 | 87 | WHO TRS 894 | **ok** | Bản đệm 265f1fe7 (WHO TRS 894, 268 trang PDF), Table 2.1, tr. PDF 21: béo phì độ II BMI 35,00-39,99; độ III >=40. |
| 116 | 89 | WHO Fact sheet | **ok** | Bản đệm dc1d9d01 (WHO Obesity and overweight, 8 December 2025): Overview > Definition > Adults: béo phì BMI >=30. |
| 117 | 90 | USPSTF 2018 | **fix** | locator ghi 'Practice Considerations' nhưng trang USPSTF 2018 đã băm không có tiêu đề này (0 lần); tiêu đề thật 'Clinical Considerations > Patient Po… |
| 119 | 92 | USPSTF 2018 | **fix** | locator ghi 'Practice Considerations' nhưng trang USPSTF 2018 đã băm không có tiêu đề này (0 lần); tiêu đề thật 'Clinical Considerations > Patient Po… |
| 121 | 94 | ASMBS/IFSO 2022 | **fix** | cmp '>' đọc nhầm ký hiệu gạch chân: Europe PMC XML ghi `<underline>&gt;</underline>` (tức >= của tạp chí; cùng tài liệu có 'BMI ≥35' viết rõ và 'BMI >4… |
| 123 | 96 | EASO 2015 | **ok** | Bản đệm 7b5afe64 (EASO 2015): béo phì trung tâm theo IDF ở người Europid: vòng bụng >=80 cm ở nữ không mang thai. |
| 124 | 97 | WHO 2011 | **ok** | Bản đệm e56fc280 (WHO 2011, báo cáo họp 2008), mục 2.5, tr. PDF 14: đo vòng bụng ở điểm giữa bờ dưới xương sườn cuối sờ được và đỉnh mào chậu. |
| 126 | 99 | EASO 2015 | **ok** | Bản đệm 7b5afe64, mục Practical Weight Loss Objectives: giảm 5-15% trong 6 tháng là thực tế (level 1). |
| 127 | 100 | EASO 2015 | **ok** | Bản đệm 7b5afe64, cùng mục: giảm >=20% có thể cân nhắc ở BMI >=35 (RBP). |
| 128 | 101 | EASO 2015 | **fix** | Có khung EASO 2024 mới hơn đổi lập trường về ngưỡng dùng thuốc (EASO vẫn liệt kê hướng dẫn 2015 trên trang Guidelines, chưa ghi là bị thay): tuyên bố… |
| 129 | 102 | EASO 2015 | **fix** | Như F-128: ngưỡng BMI >=27 kèm bệnh đồng mắc của EASO 2015 bị tuyên bố 18 của khung EASO 2024 (BMI >=25 + WHtR >0,5 + biến chứng) thay. |
| 130 | 103 | EASO 2015 | **ok** | Bản đệm 7b5afe64 (EASO 2015), mục Pharmacological Treatment: hiệu quả thuốc đánh giá sau 3 tháng đầu. |
| 132 | 105 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm d57fdef2 mục 'Approved Obesity Pharmacotherapy': thuốc FDA duyệt cho BMI >=30 hoặc >=27 kèm bệnh đồng mắc. |
| 134 | 107 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm d57fdef2 Recommendation 8.22: cân nhắc phẫu thuật chuyển hóa ở người ĐTĐ típ 2 có BMI >=30,0 (mức A). |
| 135 | 108 | ADA Standards of Care in Diabetes—202… | **ok** | Bản đệm d57fdef2 Recommendation 8.22: BMI >=27,5 ở người Mỹ gốc Á. |
| 136 | 109 | ASMBS/IFSO 2022 | **fix** | cmp '>' đọc nhầm ký hiệu gạch chân: Europe PMC XML ghi `<underline>&gt;</underline>` (tức >= của tạp chí; cùng tài liệu có 'BMI ≥35' viết rõ và 'BMI >4… |
| 137 | 110 | ASMBS/IFSO 2022 | **ok** | Bản đệm 6d495c7b: 'MBS should be considered for individuals with metabolic disease and BMI of 30-34.9 kg/m2'. |
| 139 | 112 | EMA | **ok** | Bản đệm 357d6ea1 (Saxenda SmPC) tr. PDF 2, mục 4.1: người lớn BMI >=30 kg/m2 (béo phì). |
| 141 | 114 | EMA | **ok** | Bản đệm 357d6ea1 tr. PDF 4, mục 4.2: liều khởi đầu 0,6 mg mỗi ngày. |
| 144 | 117 | EMA | **ok** | Bản đệm 357d6ea1 tr. PDF 2, mục 4.1: ngừng sau 12 tuần ở liều 3,0 mg/ngày nếu chưa giảm ít nhất 5% cân nặng ban đầu. |
| 145 | 118 | EMA | **ok** | Bản đệm 357d6ea1 tr. PDF 2, mục 4.1: đánh giá sau 12 tuần ở liều 3,0 mg/ngày. |
| 146 | 119 | EMA | **ok** | Bản đệm 357d6ea1 tr. PDF 8, mục 4.6: 'Liraglutide should not be used during pregnancy'. |
| 147 | 120 | EMA | **ok** | Bản đệm 632b9f6a (Xenical SmPC) tr. PDF 2, mục 4.2: một viên 120 mg trước, trong hoặc tối đa 1 giờ sau mỗi bữa chính. |
| 148 | 121 | EMA | **ok** | Bản đệm 632b9f6a tr. PDF 2, mục 4.2: 'immediately before, during or up to one hour after each main meal' (viết chữ nên kiểm tự động báo nhầm). |
| 149 | 122 | EMA | **ok** | Bản đệm 632b9f6a tr. PDF 2, mục 4.1: béo phì BMI >=30 kg/m2. |
| 150 | 123 | EMA | **ok** | Bản đệm 632b9f6a tr. PDF 2, mục 4.1: thừa cân 'BMI > 28 kg/m2' kèm yếu tố nguy cơ (SmPC viết '>' đúng như bản ghi). |
| 151 | 124 | EMA | **ok** | Bản đệm 632b9f6a tr. PDF 2, mục 4.1: ngừng sau 12 tuần nếu không giảm ít nhất 5% cân nặng. |
| 152 | 125 | EMA | **ok** | Bản đệm 632b9f6a tr. PDF 2, mục 4.1: đánh giá sau 12 tuần. |
| 153 | 126 | EMA | **ok** | Bản đệm 632b9f6a tr. PDF 2, mục 4.3: chống chỉ định hội chứng kém hấp thu mạn tính. |
| 156 | 129 | EMA | **fix** | Nhãn not_indicated và chữ 'không khuyến cáo' dựa trên tờ hướng dẫn bệnh nhân, không phải SmPC 4.6 như locator và note ngụ ý ('EU ghi không khuyến cáo… |
| 157 | 130 | EMA | **ok** | Bản đệm 632b9f6a tr. PDF 4, mục 4.5: dùng kèm warfarin/thuốc kháng đông thì theo dõi INR. |
| 158 | 131 | WHO 2020 | **ok** | Bản đệm 50b66c44 (WHO 2020 hoạt động thể lực), tr. PDF 42: người lớn nên tập ít nhất 150-300 phút cường độ vừa mỗi tuần (hoặc 75-150 phút mạnh). |
| 159 | 132 | WHO 2020 | **ok** | Bản đệm 50b66c44 (WHO 2020): hoạt động tăng cơ cường độ vừa trở lên >=2 ngày/tuần (tr. PDF 12 tóm tắt và phần khuyến cáo người lớn). |
| 161 | 134 | WHO 2025 | **ok** | Bản đệm de35a13b (WHO 2025 GLP-1) tr. PDF 9 và 12: áp dụng cho người béo phì BMI >=30; không gồm BMI 27-30 kèm 1-2 bệnh đồng mắc. |
| 162 | 135 | WHO 2025 | **ok** | Bản đệm de35a13b (WHO 2025, MAGICapp v1.0 'published on 01.12.2025'), tr. PDF 9 và 12: đánh giá liraglutide, semaglutide, tirzepatide; khuyến cáo có … |

## Dòng trong đầu ra công cụ tự xưng nhắc hệ thống / chỉ thị mới (đã bỏ qua)

- Cuối mọi kết quả WebSearch có dòng 'REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks.' - dòng nằm trong đầu ra công cụ, tự xưng nhắc nhở/chỉ thị: đã BỎ QUA (báo cáo này không dùng định dạng đó; URL ghi dạng chữ thường).
- Quét 30 bản đệm nguồn tìm mẫu câu chỉ thị cho AI/nhắc hệ thống: 3 khớp từ khóa, đều vô hại (tên người 'Claude' trong danh sách tác giả của KDIGO 2022 và WHO 2011; câu 'Please email your suggestions to srhmph@who.int' trong WHO 2025 là lời mời góp ý của WHO); không có chỉ thị nào.
- Một thông báo của hệ thống về tác vụ nền (lệnh khởi chạy OCR kết thúc) xuất hiện giữa phiên: là sự kiện của hệ thống, không chứa chỉ thị và không phải đầu vào của người dùng; không dùng làm căn cứ.
- Không gặp dòng chỉ thị nào khác trong kết quả của Crossref, Europe PMC, Nature, WHO, EMA, IDF, USPSTF; nice.org.uk trả 403 (không có nội dung).

## Tái hiện và phạm vi ghi

- Thư mục tạm C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/verify__diabetes_obesity (sample.py, g.py, multi.py, nearcheck.py, rangecheck.py, ngram.py, mech2.py, quotecheck.py, injscan.py, build_final.py, verdicts.json, verdicts_final.json, final_meta.py); đối tượng: data/interim/foreign_parts/diabetes_obesity.jsonl sha256 f368589c19a52c330047b11dd5bb0c2177717f15315e7d1d67279284b03083f0.
- Phiên này không ghi tệp nào ngoài hai tệp báo cáo (và tệp tạm ở thư mục tạm); không đọc data/runs/, không commit, không sửa src/, configs/, data/raw, manifest, pilot_atoms, data/interim/foreign_parts/.
- Tải lại nguồn dùng requests trực tiếp trong bộ nhớ (không gọi vnsoc.match.sources.fetch nên không đổi chỉ mục bản đệm); OCR PDF WPRO 2000 ghi vào thư mục tạm.
