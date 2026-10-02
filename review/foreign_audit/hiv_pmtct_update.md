# Cập nhật kho giá trị nước ngoài — nhóm `hiv_pmtct` (sau kiểm độc lập 2/10/2026)

- **Ngày:** 2026-10-02 · **Người làm:** counterpart-matcher (agent AI, không phải bác sĩ hay người). Đầu vào: `review/foreign_audit/hiv_pmtct.json`, `hiv_pmtct.md` (KHÔNG ĐẠT; mẫu 18 ok · 16 fix · 1 error; 92/254 bản ghi thuộc ấn bản bị thay).
- **Trạng thái:** ĐANG LÀM (báo cáo ghi theo từng đoạn; mục tổng kết điền khi xong).
- **Đầu ra duy nhất được ghi:** `data/interim/foreign_parts/hiv_pmtct.jsonl`, `data/interim/foreign_sources/hiv_pmtct.jsonl`, báo cáo này. Không đổi `record_id` đang có; không commit; không sửa `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`, `pilot_atoms`; không đọc `data/runs/`; không tắt kiểm TLS; không vượt tường phí.
- **Cách làm:** mọi thay đổi là tệp vá JSON trong `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/update__hiv_pmtct/patches/`, áp lên bản chụp ban đầu của hai tệp đầu ra (`orig_*.jsonl`, sha256 `923beae0…c96f7d` và `84faa3d7…707e71`) bằng `apply.py`; công cụ kiểm từng bản ghi bằng `vnsoc.match.foreign_store.check_record` (schema, trường chữ ≤ 200 ký tự, số và tên thuốc có trong nguồn đã băm) và chỉ ghi tệp khi 0 lỗi.

## Đoạn 01 — lỗi kiểm toán (ưu tiên 1)

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-hiv_pmtct-104 | sửa | Lỗi kiểm toán I1 (error): giá trị 0–3 tháng là mô tả đa số nghiên cứu (technical remarks), không phải khuyến cáo. Đổi thành 0–4 tuần (ngừng lúc sinh hoặc tối đa 4 tuần sau sinh, câu khuyến cáo AASLD dẫn lại trong cùng văn bản); topic, locator; note ghi ấn bản 2018 bị AASLD–IDSA 2025 thay (slide 2025 không nêu mốc ngừng). | AASLD 2018 (PMC5975958, sha ec4f5cf1be9e): 'discontinued at the time of delivery or up to 4 weeks postpartum' |
| F-hiv_pmtct-076 | sửa | I8: số ~20 ngày là dược động học thăm dò, CDC nói chưa có đồng thuận. Đổi values thành nhãn `not_stated` (bản ghi không còn tương thích với mẩu dạng số nên không tạo khớp giả); số PK ghi ở note. | CDC PrEP 2021 tr. 43 (sha af24f26879c9) |
| F-hiv_pmtct-237 | sửa | I2: 12 tháng là mốc đánh giá lại, không phải thời gian điều trị ức chế. Đổi values thành nhãn `no_fixed_duration` (WHO không nêu thời gian cố định). | WHO STI có triệu chứng 2021 PDF 86 (sha b4882bbefbdd): 'may be assessed after one year' |
| F-hiv_pmtct-238 | sửa + ghi chú | Cùng loại I2; nhãn `no_fixed_duration`; note chuẩn hóa dấu ấn bản: ấn bản 2016, bị thay bởi WHO 2021 (F-237). | WHO herpes 2016 PDF 12, 28 (sha 677a4a2600e5): 'reassessment after one year' |
| F-hiv_pmtct-239 | sửa | Cùng loại I2 (CDC: bàn hằng năm về việc tiếp tục, không cần ngừng); nhãn `no_fixed_duration`. | CDC STI 2021 (PMC8344968, sha dd4c39a8577a): 'discuss ... on an annual basis' |
| F-hiv_pmtct-024 | sửa | I3: cmp '<' → '<=' theo định nghĩa chính thức (≤ 200, PDF 8 và 13); locator thêm hai trang định nghĩa; note ghi mục Remarks tr. 41 viết < 200. Cặp ghép đã có không đổi kết quả (điểm '<200' và '≤200' có khoảng cách 0 theo grade._gap). | WHO AHD 2025 (sha 865ab98747ac) |
| F-hiv_pmtct-013 | sửa | I7: first_version_date 2016-06-06 → 2013-06-26; WHO 2013 tr. 133–134 ghi rõ hạ ngưỡng thất bại vi rút học từ 5000 xuống 1000 bản sao/mL (nên 2013 là ấn bản đầu có giá trị này). | WHO 2013 ARV (IRIS 10665/85321; tải và băm 2/10/2026, sha 5796301f519c) |
| F-hiv_pmtct-027 | sửa + tách | I7: < 100 đã có trong WHO 2011 (khuyến cáo có điều kiện, người lớn chưa ARV); < 200 chỉ có từ 2018. first_version_date → 2011-12; tách hai ngưỡng (mạnh/có điều kiện) thành hai bản ghi để mỗi giá trị có ngày xuất hiện riêng và không tạo xung đột giả với mẩu chỉ hỏi < 100. | WHO 2011 rapid advice tr. 19 (PDF 21; sha d38046a97d51); WHO 2018 PDF 13 (sha 43d84eba71a7) |
| F-hiv_pmtct-255 | thêm (tách) | Từ F-027: CrAg khi CD4 < 100 (mạnh), first_version_date 2011-12. | WHO AHD 2025 tr. 27–28 (PDF 40–41) |
| F-hiv_pmtct-256 | thêm (tách) | Từ F-027: có thể cân nhắc khi CD4 < 200 (có điều kiện), first_version_date 2018-03-02; note ghi tóm tắt tr. x in nhầm '>200'. | WHO AHD 2025 tr. 27–28 (PDF 40–41); PDF 11 |
| F-hiv_pmtct-096 | sửa | I6: bỏ trang tóm tắt tr. xxxi (PDF 37) đã bị Corrigenda 21/02/2025 sửa khỏi locator; giữ Ch.7 §7.1 và Bảng 7.1; note ghi đính chính. Bản ghi WHO 2026 hợp nhất (giữ ngưỡng) thêm ở đoạn 04. | WHO HBV 2024 PDF 6, 111, 113 (sha e44231194db4) |
| F-hiv_pmtct-106 | sửa + ghi chú | I10: bỏ mục 'New or updated recommendations' khỏi locator, giữ Table 1 chú thích § và câu khuyến cáo liều sơ sinh; gắn CẦN KIỂM (phiên ACIP 4–5/12/2025; cdc.gov trả 403 khi thử lại 2/10/2026). | CDC/ACIP 2018 (PMC5837403, sha 96d2fed07c7b) |
| F-hiv_pmtct-091 | sửa | I15: key_drugs của BIC/FTC/TAF thống nhất với F-003 (bictegravir + tenofovir-alafenamide). | CDC nPEP 2025 Table 4 |
| F-hiv_pmtct-092 | sửa | I15: như F-091 cho giá trị TAF/FTC/BIC. | EACS 12.0 PDF 23 |
| F-hiv_pmtct-099 | sửa (tự phát hiện) | Nhãn cat 'second_trimester' không thuộc bộ nhãn của mẩu A-678_2025-037 (trimester_1/2/3, at_delivery, week_14) nên bộ ứng viên loại bản ghi; đổi thành `trimester_2`. | WHO HBV 2024 Ch.7 |
| F-hiv_pmtct-100 | sửa (tự phát hiện) | Như F-099: 'from_week_28' → `trimester_3` (tuần 28 là đầu 3 tháng cuối); text giữ 'từ tuần thai 28'. | WHO PMTCT-HBV 2020 |
| F-hiv_pmtct-101 | sửa (tự phát hiện) | Như F-099: 'third_trimester' → `trimester_3`. | AASLD 2018 |
| F-hiv_pmtct-068 | sửa | I9: thêm cmp '>=' cho 18 tháng (18 tháng hoặc 3 tháng sau ngừng bú, mốc nào muộn hơn); ô '3 tháng sau ngừng bú' thêm thành bản ghi riêng ở đoạn 02. | WHO 2021 Fig. 2.7 PDF 84 |
| sổ nguồn | thêm 2 dòng | WHO 2013 ARV và WHO 2011 rapid advice cryptococcus (status fetched): chỉ để kiểm first_version_date, không là page_sha256 của bản ghi nào. | IRIS 10665/85321; 10665/44786 |
