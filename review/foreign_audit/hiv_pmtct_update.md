# Cập nhật kho giá trị nước ngoài — nhóm `hiv_pmtct` (sau kiểm độc lập 2/10/2026)

- **Ngày:** 2026-10-02 · **Người làm:** counterpart-matcher (agent AI, không phải bác sĩ hay người). Đầu vào: `review/foreign_audit/hiv_pmtct.json`, `hiv_pmtct.md` (KHÔNG ĐẠT; mẫu 18 ok · 16 fix · 1 error; 92/254 bản ghi thuộc ấn bản bị thay).
- **Trạng thái:** XONG. Đoạn 01–02 do phiên đầu làm (dừng vì giới hạn phiên); đoạn 03–08 do phiên làm tiếp (cùng ngày), đối chiếu báo cáo dở để không làm lại việc đã xong. Tổng kết ở cuối.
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

## Đoạn 02 — bản ghi gộp ô hoặc thiếu ô (kiểm toán và agent xét cặp báo)

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-hiv_pmtct-066 | sửa | Thiếu ô (kiểm toán §5; agent xét cặp A-5968_2021-p001-016): text gộp mốc NAT lúc sinh; cắt text còn ô 4–6 tuần, note trỏ bản ghi mới. | WHO 2021 Fig. 2.7 PDF 84 |
| F-hiv_pmtct-257 | thêm (tách) | Ô NAT lúc sinh 0–2 ngày ('consider NAT', chú thích a). | WHO 2021 Fig. 2.7 PDF 84 |
| F-hiv_pmtct-068 | ghi chú | Thiếu ô (agent xét cặp A-5968_2021-p001-039, -040): mốc 3 tháng sau ngừng bú chỉ ở text; thêm bản ghi riêng (cmp ≥ đã sửa ở đoạn 01). | WHO 2021 Fig. 2.7 PDF 84 |
| F-hiv_pmtct-258 | thêm (tách) | Ô: ít nhất 3 tháng sau ngừng bú mẹ (chú thích f). | WHO 2021 Fig. 2.7 PDF 84 |
| F-hiv_pmtct-079 | tách | Gộp hai nhóm dân số (kiểm toán §5; agent xét cặp A-5968_2021-p001-104..108): giữ bản cũ, note trỏ hai bản ghi mới. | CDC PrEP 2021 PDF 13, 15, 43–44 |
| F-hiv_pmtct-259 | thêm (tách) | < 50 tuổi và eCrCl ≥ 90: ít nhất mỗi 12 tháng. | CDC PrEP 2021 PDF 13 |
| F-hiv_pmtct-260 | thêm (tách) | ≥ 50 tuổi hoặc eCrCl < 90: mỗi 6 tháng; note ghi nguồn tự lệch 'over 50' và '≥ 50'. | CDC PrEP 2021 PDF 13, 15, 43 |
| F-hiv_pmtct-083 | tách | Agent xét cặp (A-5968_2021-p001-112, -165, -166): gộp hạn chót 72 giờ và mốc lý tưởng 24 giờ tạo xung đột giả (mỗi giá trị nước ngoài ngoài tập Việt Nam là xung đột). Kiểm toán để 'giữ'; tách theo yêu cầu bước 4. | WHO PEP 2024 PDF 8 |
| F-hiv_pmtct-261 | thêm (tách) | Hạn chót ≤ 72 giờ. | WHO PEP 2024 PDF 8 |
| F-hiv_pmtct-262 | thêm (tách) | Lý tưởng ≤ 24 giờ. | WHO PEP 2024 PDF 8 |
| F-hiv_pmtct-084 | sửa | Thiếu ô (kiểm toán §5; agent xét cặp A-5968_2021-p001-165): mốc 24 giờ chỉ ở text; cắt text còn hạn 72 giờ, note trỏ bản ghi mới. | CDC nPEP 2025 (PMC12064164) Summary |
| F-hiv_pmtct-263 | thêm (tách) | Lý tưởng ≤ 24 giờ. | CDC nPEP 2025 Summary |
| F-hiv_pmtct-085 | sửa + tách | I9: bỏ cmp '≤' trên khoảng 48–72 (duy nhất trong kho); gộp mốc lý tưởng và hạn chót (agent xét cặp A-5968_2021-p001-112, -165, -166) nên tách hai bản ghi. | EACS 12.0 PDF 23 |
| F-hiv_pmtct-264 | thêm (tách) | Lý tưởng < 4 giờ. | EACS 12.0 PDF 23 |
| F-hiv_pmtct-265 | thêm (tách) | Hạn chót 48/72 giờ: mã hóa khoảng 48–72 không có cmp (nguồn cho hai giới hạn tùy nơi). | EACS 12.0 PDF 23 |
| F-hiv_pmtct-093 | tách | Gộp mốc giữa kỳ và mốc cuối (kiểm toán §5). | CDC nPEP 2025 Box 2, Table 3 |
| F-hiv_pmtct-266 | thêm (tách) | Giữa kỳ 4–6 tuần. | CDC nPEP 2025 |
| F-hiv_pmtct-267 | thêm (tách) | Cuối 12 tuần. | CDC nPEP 2025 |
| F-hiv_pmtct-071 | sửa | Thiếu ô (agent xét cặp A-5968_2021-p001-098, -099): mốc 24/48 giờ sau chỉ ở text; cắt text còn ô liều đôi trước quan hệ. | WHO 2021 PDF 112 |
| F-hiv_pmtct-072 | ghi chú | Như F-071 (CDC 2-1-1); note trỏ bản ghi mới. | CDC PrEP 2021 PDF 55 |
| F-hiv_pmtct-073 | sửa + ghi chú | Như F-071; thêm dấu ấn bản EACS 12.0 bị thay. | EACS 12.0 PDF 24 |
| F-hiv_pmtct-268 | thêm (tách) | WHO 2021: liều thứ ba 24 giờ sau liều đôi (không ghi khoảng liều 3→4 vì nguồn chỉ nêu '48 giờ sau liều đôi', không suy ra). | WHO 2021 PDF 112, 120 |
| F-hiv_pmtct-269 | thêm (tách) | CDC 2-1-1: 1 viên 24 giờ sau liều đầu. | CDC PrEP 2021 PDF 55 |
| F-hiv_pmtct-270 | thêm (tách) | EACS 12.0: liều đơn 24 giờ sau lần uống đầu. | EACS 12.0 PDF 24 |
| F-hiv_pmtct-271 | thêm | WHO technical brief 2019 Fig. 1: 1 viên 24 giờ sau 2 viên đầu. | WHO/CDS/HIV/19.8 PDF 11 |
| F-hiv_pmtct-272 | thêm | WHO technical brief 2019 Fig. 1: 1 viên 24 giờ sau viên thứ ba (đối chiếu trực tiếp cho A-5968_2021-p001-099). | WHO/CDS/HIV/19.8 PDF 11 |
| F-hiv_pmtct-046 | sửa | Thiếu ô (agent xét cặp A-5968_2021-p030-176, -177): thời hạn kết quả tải lượng chỉ ở text; cắt text, note trỏ ba bản ghi mới. | WHO 2021 Box 7.1 PDF 392 |
| F-hiv_pmtct-273 | thêm (tách) | ≥ 1 tải lượng ức chế trong 6 tháng qua. | WHO 2021 Box 7.1 |
| F-hiv_pmtct-274 | thêm (tách) | Không có tải lượng: CD4 > 200 (người lớn); đối chiếu cho A-5968_2021-p030-178 (agent xét cặp loại F-024, F-027). | WHO 2021 Box 7.1 |
| F-hiv_pmtct-275 | thêm (tách) | Không có tải lượng: CD4 > 350 (trẻ 3–5 tuổi); đối chiếu cho A-5968_2021-p030-179. | WHO 2021 Box 7.1 |
| F-hiv_pmtct-051 | ghi chú | Thiếu ô (agent xét cặp A-5968_2021-p030-147: 'tổng 12 tuần' so với '6 tuần tiếp theo' tạo xung đột giả) và ấn bản bị thay (kiểm toán I13). | WHO 2021 PDF 22, 134; WHO 2025 PDF 16, 70 |
| F-hiv_pmtct-276 | thêm (tách) | WHO 2021: thêm 6 tuần; first_version_date 2016-06-06 (WHO 2016 PDF 35); note: bị thay, ĐÃ ĐỔI. | WHO 2021 PDF 22 |
| F-hiv_pmtct-277 | thêm (tách) | WHO 2021: thuốc giai đoạn tiếp theo AZT + NVP hoặc chỉ NVP; note: bị thay, ĐÃ ĐỔI. | WHO 2021 PDF 22 |
| F-hiv_pmtct-278 | thêm | WHO 2025: sau 6 tuần phác đồ 3 thuốc, đơn trị đến khi mẹ ức chế hoặc hết bú (nhãn cat, không có số tuần). | WHO 2025 PDF 16, 70 |
| F-hiv_pmtct-279 | thêm | WHO 2025: NVP đơn trị ưu tiên cho giai đoạn tiếp theo. | WHO 2025 PDF 16, 70 |
| F-hiv_pmtct-064 | ghi chú | Kiểm toán §5: ghi điều kiện quần thể; nguồn áp tuần 36 cho cả hai nhóm (đã ức chế; mới bắt đầu hoặc đổi ARV), nên giữ giá trị. | BHIVA 2025 PDF 21 |

## Đoạn 03 — EACS 12.0 → 13.0: dấu ấn bản (60 bản ghi) và bản ghi mới từ bản tóm tắt chính thức 13.0 (ưu tiên 2)

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-hiv_pmtct-280 | thêm | Ấn bản hiện hành cho câu hỏi của F-hiv_pmtct-003 (giá trị ĐÃ ĐỔI so với 12.0). | EACS 13.0, HIV Med 2026 (PMC12757896): Table 1 Initial regimens in ART-naïve adults with HIV-1 infection — Recommended regimens |
| F-hiv_pmtct-281 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-199 (giá trị không đổi). | EACS 13.0, HIV Med 2026 (PMC12757896): Part II, cardiovascular disease section (BP targets; diagnostic threshold) |
| F-hiv_pmtct-282 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-200 (giá trị không đổi). | EACS 13.0, HIV Med 2026 (PMC12757896): Part II, cardiovascular disease section (BP targets; diagnostic threshold) |
| F-hiv_pmtct-283 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-242 (giá trị không đổi). | EACS 13.0, HIV Med 2026 (PMC12757896): Table 3 Preferred and alternative first-line options for children — note (v) |
| F-hiv_pmtct-284 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-243 (giá trị không đổi). | EACS 13.0, HIV Med 2026 (PMC12757896): Table 3 — notes (i) và (v) |
| F-hiv_pmtct-285 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-244 (giá trị không đổi). | EACS 13.0, HIV Med 2026 (PMC12757896): Table 3 — note (x) |
| F-hiv_pmtct-286 | thêm | Mới ở 13.0: DTG là thuốc neo ưu tiên cho sơ sinh đủ tháng (đối chiếu EU_UK cho slot của F-hiv_pmtct-007). | EACS 13.0, HIV Med 2026 (PMC12757896): Table 3, dòng 0–4 weeks (backbone ưu tiên ZDV + 3TC; thuốc neo ưu tiên DTG); notes (i), (i |
| F-hiv_pmtct-287 | thêm | Mới ở 13.0 (đối chiếu EU_UK cho câu hỏi tuổi tối thiểu dùng DTG; 12.0 không có bản ghi). | EACS 13.0, HIV Med 2026 (PMC12757896): Table 3, dòng 0–4 weeks (DTG ưu tiên); notes (i), (iv) |
| F-hiv_pmtct-288 | thêm | Mới ở 13.0 (đối chiếu EU_UK cho câu hỏi cân nặng tối thiểu dùng DTG). | EACS 13.0, HIV Med 2026 (PMC12757896): Table 3, dòng 0–4 weeks; note (i) (khuyến cáo áp cho trẻ đủ tháng ≥ 2 kg), note (iv) |
| F-hiv_pmtct-289 | thêm | Đối chiếu EU_UK cho phác đồ ưu tiên khi mang thai (A-678_2025-122 chưa có cặp nào). | EACS 13.0, HIV Med 2026 (PMC12757896): Part I, mục Pregnancy and HIV (recommended initial regimens for ART-naïve pregnant women) |
| F-hiv_pmtct-290 | thêm | Đối chiếu EU_UK cho tuần thai xét nghiệm tải lượng (câu hỏi A-5968_2021-p030-136). | EACS 13.0, HIV Med 2026 (PMC12757896): Part I, mục Pregnancy and HIV (frequency of viral load monitoring) |
| F-hiv_pmtct-003 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): ĐÃ ĐỔI (từ 12.1 ABC/3TC + DTG, RAL là thay thế): xem F-hiv_pmtct-280 | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-014 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-016 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa bảng đánh giá lần khám đầu và các lần sau (thay bảng mới); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-019 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục lao (định dạng lại theo WHO; thời điểm ARV không nêu); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-021 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục lao (định dạng lại theo WHO; thời điểm ARV không nêu); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-023 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục cryptococcus (tách bảng); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-028 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục cryptococcus (tách bảng); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-030 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục cryptococcus (tách bảng); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-032 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục cryptococcus (tách bảng); giá trị chưa kiểm (kiểm toán: nhật ký ghi đổi liều củng cố) | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-034 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục cryptococcus (tách bảng); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-035 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục cryptococcus (tách bảng); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-037 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-038 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-039 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-040 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-041 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-042 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-074 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa chương PrEP (thêm PrEP tiêm tác dụng kéo dài, PrEP khi VGB mạn); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-075 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa chương PrEP (thêm PrEP tiêm tác dụng kéo dài, PrEP khi VGB mạn); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-085 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 chỉ nêu PEP ở người dùng PrEP; giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-088 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 chỉ nêu PEP ở người dùng PrEP; giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-092 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 chỉ nêu PEP ở người dùng PrEP; giá trị chưa kiểm (kiểm toán: nhật ký ghi TAF/FTC/BIC ưu tiên) | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-113 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 chỉ nêu sửa nhỏ chlamydia, HSV tái phát; mục giang mai chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-154 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục thận (thêm TLD); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-156 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa chương PrEP (thêm PrEP tiêm tác dụng kéo dài, PrEP khi VGB mạn); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-164 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-166 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-167 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-168 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-169 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục tiêm VGB (người không đáp ứng); chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-170 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục thận (thêm TLD); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-172 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa sàng lọc HCC (HBV không xơ gan); chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-177 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 chỉ nêu sửa sàng lọc ung thư hậu môn và vú; mục này chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-185 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 chỉ nêu sửa sàng lọc ung thư hậu môn và vú; mục này chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-188 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa sàng lọc ung thư vú (có thể từ 40 tuổi, chưa thành khuyến cáo chính thức); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-190 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa sàng lọc ung thư vú (có thể từ 40 tuổi, chưa thành khuyến cáo chính thức); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-192 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa sàng lọc ung thư hậu môn (khám trực tràng, tế bào học kèm HPV nguy cơ cao); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-193 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-194 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-195 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-196 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0 (HIV Med 2026) không nêu sửa mục này, chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-199 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): giá trị không đổi: xem F-hiv_pmtct-281 | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-200 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): giá trị không đổi: xem F-hiv_pmtct-282 | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-205 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục đái tháo đường (sửa nhỏ); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-206 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục đái tháo đường (sửa nhỏ); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-211 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục lipid (statin theo nguy cơ); chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-212 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục xương (sàng lọc thêm BMI thấp, tiền sử gia đình gãy cổ xương đùi); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-220 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): tóm tắt 13.0: thuật toán xử trí lo âu không đổi; ngưỡng sàng lọc chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-221 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 thêm lịch HPV 2 liều (nữ, CD4 > 500); tuổi chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-231 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục thận (thêm TLD); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-232 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục thận (thêm TLD); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-233 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục thận (thêm TLD); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-234 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục thận (thêm TLD); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-235 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục thận (thêm TLD); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-236 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa mục thận (thêm TLD); giá trị chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-242 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): giá trị không đổi: xem F-hiv_pmtct-283 | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-243 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): giá trị không đổi: xem F-hiv_pmtct-284 | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-244 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): giá trị không đổi: xem F-hiv_pmtct-285 | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| F-hiv_pmtct-245 | ghi chú | Dấu ấn bản (kiểm toán S1/I4): 13.0 sửa bảng nhi khoa (DTG ưu tiên cho sơ sinh đủ tháng); giá trị 13.0 chưa kiểm | EACS 12.0 (sha 2dfc1125a50f); EACS 13.0 HIV Med 2026 |
| sổ nguồn | thêm 1 dòng, sửa 1 dòng | Thêm bản tóm tắt EACS 13.0 (fetched). Dòng EACS 13.0 bản web: not_found → blocked (robots.txt cấm tác nhân AI; không truy cập tự động; người dùng mở tay). | PMC12757896; eacs.sanfordguide.com |

## Đoạn 04 — WHO 2021 → WHO 2025 và WHO 2026 (liều ARV nhi): dấu ấn bản và bản ghi mới (ưu tiên 2)

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-hiv_pmtct-291 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-007 (ĐÃ ĐỔI). | WHO 2025 HIV clinical management (sha 2114e66b50da): Table 3.2 Preferred and alternative initial regimens, tr. 30 (PDF p.46), dòng Neonates; chú thích g |
| F-hiv_pmtct-292 | thêm | Đối chiếu cho phác đồ thay thế ở sơ sinh (A-5968_2021-p030-033 chưa có cặp khớp). | WHO 2025 HIV clinical management (sha 2114e66b50da): Table 3.2 Preferred and alternative initial regimens, tr. 30 (PDF p.46), dòng Neonates (cột Alternat |
| F-hiv_pmtct-293 | thêm | Đối chiếu cho phác đồ đặc biệt ở sơ sinh (A-5968_2021-p030-034 chưa có cặp khớp). | WHO 2025 HIV clinical management (sha 2114e66b50da): Table 3.2 Preferred and alternative initial regimens, tr. 30 (PDF p.46), dòng Neonates (cột Special  |
| F-hiv_pmtct-294 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-006 (giá trị không đổi). | WHO 2025 HIV clinical management (sha 2114e66b50da): Table 3.2 Preferred and alternative initial regimens, tr. 30 (PDF p.46), dòng Children (cột Preferre |
| F-hiv_pmtct-295 | thêm | Đối chiếu cho phác đồ thay thế ở trẻ em (A-5968_2021-p030-032 chưa có cặp khớp). | WHO 2025 HIV clinical management (sha 2114e66b50da): Table 3.2 Preferred and alternative initial regimens, tr. 30 (PDF p.46), dòng Children (cột Alternat |
| F-hiv_pmtct-296 | thêm | Đối chiếu cho A-5968_2021-p030-043 (si-rô hoặc dạng hạt sau 2 tuần; chưa có cặp nào). | WHO 2025 HIV clinical management (sha 2114e66b50da): Table 3.2 Preferred and alternative initial regimens, tr. 30 (PDF p.46), chú thích f |
| F-hiv_pmtct-297 | thêm | Ấn bản hiện hành cho phác đồ thay thế của F-hiv_pmtct-011 (2021 ghi ở note: AZT + 3TC + DRV/r); đối chiếu A-5968_2021-p030-195. | WHO 2025 HIV clinical management (sha 2114e66b50da): Table 3.3 Preferred and alternative subsequent ART regimens, tr. 31 (PDF p.47), dòng 1 (cột Alternat |
| F-hiv_pmtct-298 | thêm | Đối chiếu cho A-5968_2021-p030-196 (chưa có cặp khớp). | WHO 2025 HIV clinical management (sha 2114e66b50da): Table 3.3 Preferred and alternative subsequent ART regimens, tr. 31 (PDF p.47), dòng 2 (cột Preferre |
| F-hiv_pmtct-299 | thêm | Đối chiếu cho A-5968_2021-p030-198 (chưa có cặp khớp). | WHO 2025 HIV clinical management (sha 2114e66b50da): Table 3.3 Preferred and alternative subsequent ART regimens, tr. 31 (PDF p.47), dòng 3 (cột Preferre |
| F-hiv_pmtct-300 | thêm | Đối chiếu cho A-5968_2021-p030-202 (chưa có cặp khớp). | WHO 2025 HIV clinical management (sha 2114e66b50da): Table 3.3 Preferred and alternative subsequent ART regimens, tr. 31 (PDF p.47), dòng 5 (cột Preferre |
| F-hiv_pmtct-301 | thêm | Đối chiếu cho A-5968_2021-p030-205 (chưa có cặp khớp). | WHO 2025 HIV clinical management (sha 2114e66b50da): Table 3.3 Preferred and alternative subsequent ART regimens, tr. 31 (PDF p.47), dòng 6 (cột Preferre |
| F-hiv_pmtct-302 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-008 (ĐÃ ĐỔI). | WHO 2026 liều ARV nhi (sha edaadb6c8632): Important updates: neonatal dosing, tr. 2 (PDF p.12); Table 3 tr. 8 (PDF p.18) |
| F-hiv_pmtct-303 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-009 (ĐÃ ĐỔI). | WHO 2026 liều ARV nhi (sha edaadb6c8632): Important updates: neonatal dosing, tr. 2 (PDF p.12); Table 3 tr. 8 (PDF p.18) |
| F-hiv_pmtct-304 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-143 (giá trị không đổi). | WHO 2026 liều ARV nhi (sha edaadb6c8632): ARV drug dosing in HIV-associated TB, tr. 3 (PDF p.13); Table 7 chú thích a, b, tr. 10 (PDF p.20) |
| F-hiv_pmtct-305 | thêm | Ô thời gian tiếp tục sau rifampicin (đối chiếu A-5968_2021-p030-103, chưa có cặp khớp). | WHO 2026 liều ARV nhi (sha edaadb6c8632): ARV drug dosing in HIV-associated TB, tr. 3 (PDF p.13); Table 7 chú thích a, b, tr. 10 (PDF p.20) |
| F-hiv_pmtct-306 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-148 (giá trị không đổi). | WHO 2026 liều ARV nhi (sha edaadb6c8632): Important considerations for preterm infants, tr. 2 (PDF p.12) |
| F-hiv_pmtct-307 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-149 (ĐÃ ĐỔI). | WHO 2026 liều ARV nhi (sha edaadb6c8632): Table 4 chú thích c, tr. 8 (PDF p.18) |
| F-hiv_pmtct-308 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-151 (giá trị không đổi). | WHO 2026 liều ARV nhi (sha edaadb6c8632): Important considerations for preterm infants, tr. 2 (PDF p.12) |
| F-hiv_pmtct-309 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-152 (giá trị không đổi). | WHO 2026 liều ARV nhi (sha edaadb6c8632): Table 2 chú thích c, tr. 7 (PDF p.17) |
| F-hiv_pmtct-310 | thêm | Tách ô 10 kg (trước chỉ ở note F-hiv_pmtct-152). | WHO 2026 liều ARV nhi (sha edaadb6c8632): Key principles for paediatric ARV dosing, mục LPV/r and ATV/r, tr. 5 (PDF p.15) |
| F-hiv_pmtct-311 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-241 (giá trị không đổi). | WHO 2026 liều ARV nhi (sha edaadb6c8632): Table 8 chú thích c, tr. 11 (PDF p.21) |
| F-hiv_pmtct-312 | thêm | Đối chiếu WHO hiện hành cho tuổi tối thiểu dùng EFV (cùng câu hỏi F-hiv_pmtct-010). | WHO 2026 liều ARV nhi (sha edaadb6c8632): Table 8 chú thích c, tr. 11 (PDF p.21) |
| F-hiv_pmtct-002 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-001 | WHO 2021 (sha 635c9653c9f6); WHO 2025 HIV clinical management (sha 2114e66b50da) |
| F-hiv_pmtct-006 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-294 | WHO 2021 (sha 635c9653c9f6); WHO 2025 HIV clinical management (sha 2114e66b50da) |
| F-hiv_pmtct-007 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-291 | WHO 2021 (sha 635c9653c9f6); WHO 2025 HIV clinical management (sha 2114e66b50da) |
| F-hiv_pmtct-008 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-302 | WHO 2021 (sha 635c9653c9f6); WHO 2026 liều ARV nhi (sha edaadb6c8632) |
| F-hiv_pmtct-009 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-303 | WHO 2021 (sha 635c9653c9f6); WHO 2026 liều ARV nhi (sha edaadb6c8632) |
| F-hiv_pmtct-011 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-012, F-hiv_pmtct-297 | WHO 2021 (sha 635c9653c9f6); WHO 2025 HIV clinical management (sha 2114e66b50da) |
| F-hiv_pmtct-050 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-052 | WHO 2021 (sha 635c9653c9f6); WHO 2025 HIV clinical management (sha 2114e66b50da) |
| F-hiv_pmtct-143 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-304, F-hiv_pmtct-305 | WHO 2021 (sha 635c9653c9f6); WHO 2026 liều ARV nhi (sha edaadb6c8632) |
| F-hiv_pmtct-144 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): F-hiv_pmtct-054) | WHO 2021 (sha 635c9653c9f6); WHO 2026 liều ARV nhi (sha edaadb6c8632) |
| F-hiv_pmtct-148 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-306 | WHO 2021 (sha 635c9653c9f6); WHO 2026 liều ARV nhi (sha edaadb6c8632) |
| F-hiv_pmtct-149 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-307 | WHO 2021 (sha 635c9653c9f6); WHO 2026 liều ARV nhi (sha edaadb6c8632) |
| F-hiv_pmtct-150 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): ấn bản 2021 (Annex 1), bị thay bởi WHO 2026 (liều ARV nhi): không còn nêu mốc 3 tháng | WHO 2021 (sha 635c9653c9f6); WHO 2026 liều ARV nhi (sha edaadb6c8632) |
| F-hiv_pmtct-151 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-308 | WHO 2021 (sha 635c9653c9f6); WHO 2026 liều ARV nhi (sha edaadb6c8632) |
| F-hiv_pmtct-152 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-309, F-hiv_pmtct-310 | WHO 2021 (sha 635c9653c9f6); WHO 2026 liều ARV nhi (sha edaadb6c8632) |
| F-hiv_pmtct-241 | ghi chú | Dấu ấn bản (kiểm toán S1/I13): xem F-hiv_pmtct-311 | WHO 2021 (sha 635c9653c9f6); WHO 2026 liều ARV nhi (sha edaadb6c8632) |
| sổ nguồn | thêm 1 dòng | WHO 2026 liều ARV nhi khoa (fetched; ngày phát hành kiểm bằng API IRIS). | IRIS 10665/385571 |

## Đoạn 05 — các họ ấn bản bị thay khác: WHO 2020 VGB, AASLD 2018, WHO crypto 2018, ACIP 2018, WHO VGB 2024, OI trẻ em 2009 (ưu tiên 2)

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-hiv_pmtct-313 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-096 và F-hiv_pmtct-097 (giá trị không đổi). | WHO 2026 hợp nhất VGB/VGC (sha 75d9587141cf): Summary of recommendations tr. xi (PDF p.13); Ch.4 Recommendations tr. 15 (PDF p.39); tr. 38 (PDF p. |
| F-hiv_pmtct-314 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-099 (không đổi) và F-hiv_pmtct-100 (2020: tuần 28, ĐÃ ĐỔI). | WHO 2026 hợp nhất VGB/VGC (sha 75d9587141cf): Summary of recommendations tr. xi (PDF p.13); Ch.4 Recommendations tr. 15 (PDF p.39); tr. 38 (PDF p. |
| F-hiv_pmtct-315 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-102 (không đổi) và F-hiv_pmtct-103 (2020: đến khi sinh, ĐÃ ĐỔI). | WHO 2026 hợp nhất VGB/VGC (sha 75d9587141cf): Summary of recommendations tr. xi (PDF p.13); Ch.4 Recommendations tr. 15 (PDF p.39); tr. 38 (PDF p. |
| F-hiv_pmtct-316 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-107 (giá trị không đổi). | WHO 2026 hợp nhất VGB/VGC (sha 75d9587141cf): Summary of recommendations, Prevention of perinatal transmission tr. xi (PDF p.13); tr. 15 (PDF p.39 |
| F-hiv_pmtct-096 | ghi chú | Dấu ấn bản (kiểm toán: có ấn bản mới hơn, khuyến cáo giữ nguyên). | WHO 2026 hợp nhất VGB/VGC (sha 75d9587141cf) |
| F-hiv_pmtct-099 | ghi chú | Dấu ấn bản (khuyến cáo giữ nguyên ở 2026). | WHO 2026 hợp nhất VGB/VGC (sha 75d9587141cf) |
| F-hiv_pmtct-102 | ghi chú | Dấu ấn bản (khuyến cáo giữ nguyên ở 2026). | WHO 2026 hợp nhất VGB/VGC (sha 75d9587141cf) |
| F-hiv_pmtct-107 | ghi chú | Dấu ấn bản (khuyến cáo giữ nguyên ở 2026). | WHO 2026 hợp nhất VGB/VGC (sha 75d9587141cf) |
| F-hiv_pmtct-097 | ghi chú | Dấu ấn bản (kiểm toán S1, họ WHO 2020). | WHO 2024 PDF 111; WHO 2026 hợp nhất VGB/VGC (sha 75d9587141cf) |
| F-hiv_pmtct-100 | ghi chú | Dấu ấn bản (kiểm toán I14: ĐÃ ĐỔI). | WHO 2024 PDF 111; WHO 2026 hợp nhất VGB/VGC (sha 75d9587141cf) |
| F-hiv_pmtct-103 | ghi chú | Dấu ấn bản (kiểm toán I14: ĐÃ ĐỔI). | WHO 2024 PDF 111; WHO 2026 hợp nhất VGB/VGC (sha 75d9587141cf) |
| F-hiv_pmtct-317 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-098 (kiểm toán I11). | AASLD 2025 slide (sha 763a79fe35c5): Recommendation 1, PDF p.10; Summary of Recommendations 1, PDF p.44 |
| F-hiv_pmtct-318 | thêm | Ấn bản hiện hành cho F-hiv_pmtct-101 (kiểm toán I11; nhãn không đổi, nay ghi rõ tuần 28). | AASLD 2025 slide (sha 763a79fe35c5): Recommendation 1, PDF p.10; Summary of Recommendations 1, PDF p.44 |
| F-hiv_pmtct-098 | ghi chú | Dấu ấn bản (kiểm toán I11). | AASLD 2025 slide (sha 763a79fe35c5) |
| F-hiv_pmtct-101 | ghi chú | Dấu ấn bản (kiểm toán I11). | AASLD 2025 slide (sha 763a79fe35c5) |
| F-hiv_pmtct-132 | ghi chú | Dấu ấn bản (kiểm toán I12); WHO 2022 tải và băm 2/10/2026 (PDF 13: 7 ngày AmB-d + flucytosine rồi 7 ngày fluconazole là phác đồ thay thế). | WHO crypto 2022 (sha 9109100b97e6) PDF 13; AHD 2025 |
| F-hiv_pmtct-106 | ghi chú | Dấu ấn bản (kiểm toán I10; thử lại cdc.gov 2/10/2026: 403). | CDC/ACIP 2018 (PMC5837403) |
| F-hiv_pmtct-246 | ghi chú | Chuẩn hóa dấu ấn bản (đã có 'Ấn bản 2009 (trước)'). | CDC/NIH 2009 MMWR RR-58(11) |
| F-hiv_pmtct-247 | ghi chú | Chuẩn hóa dấu ấn bản (đã có 'Ấn bản 2009 (trước)'). | CDC/NIH 2009 MMWR RR-58(11) |
| F-hiv_pmtct-248 | ghi chú | Chuẩn hóa dấu ấn bản (đã có 'Ấn bản 2009 (trước)'). | CDC/NIH 2009 MMWR RR-58(11) |
| F-hiv_pmtct-252 | ghi chú | Chuẩn hóa dấu ấn bản (đã có 'Ấn bản 2009 (trước)'). | CDC/NIH 2009 MMWR RR-58(11) |
| F-hiv_pmtct-249 | ghi chú | Chuẩn hóa dấu ấn bản. | CDC/NIH 2009 MMWR RR-58(11) |
| F-hiv_pmtct-250 | ghi chú | Thêm dấu ấn bản. | CDC/NIH 2009 MMWR RR-58(11) |
| F-hiv_pmtct-251 | ghi chú | Thêm dấu ấn bản. | CDC/NIH 2009 MMWR RR-58(11) |
| sổ nguồn | sửa 1, thêm 3 dòng | WHO crypto 2022: blocked → fetched (sha 9109100b…45207, khớp số kiểm toán). Thêm slide AASLD 2025 (fetched), toàn văn AASLD–IDSA 2025 (paywalled), CDC/ACIP 12/2025 (blocked). | IRIS 10665/357088; aasld.org; doi.org; cdc.gov |

## Đoạn 06 — nguồn chủ chốt còn thiếu (ưu tiên 3)

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-hiv_pmtct-319 | thêm | Đối chiếu EU_UK cho A-678_2025-044 (chưa có nguồn EU_UK về VGB sơ sinh). | UKHSA Green Book ch.18 (sha d9d95e0d2d61): Pregnant women and their babies, tr. 20 (PDF p.20); Table 18.7 tr. 22 (PDF p.22) |
| F-hiv_pmtct-320 | thêm | Đối chiếu EU_UK cho A-678_2025-047 (hạn muộn nhất tiêm HBIG). | UKHSA Green Book ch.18 (sha d9d95e0d2d61): Pregnant women and their babies, tr. 20 (PDF p.20); Table 18.6 tr. 21 (PDF p.21) |
| F-hiv_pmtct-321 | thêm | Đối chiếu EU_UK cho A-678_2025-051 (tuổi xét nghiệm HBsAg của trẻ). | UKHSA Green Book ch.18 (sha d9d95e0d2d61): Post-exposure schedule and follow-up, tr. 21 (PDF p.21); Table 18.7 tr. 22 (PDF p.22) |
| F-hiv_pmtct-322 | thêm | Đối chiếu EU_UK cho A-678_2025-033 (EASL 2025 bị chặn). | UKHSA Green Book ch.18 (sha d9d95e0d2d61): Pregnant women and their babies, tr. 20 (PDF p.20) |
| sổ nguồn | thêm 2 dòng | UKHSA Green Book ch.18 (fetched, dùng cho 4 bản ghi); WHO lenacapavir 2025 (fetched; không thêm bản ghi vì không có mẩu Bộ Y tế cùng ô: hướng dẫn 2021 chỉ có PrEP uống). | gov.uk; IRIS 10665/381892 |
| sổ nguồn | sửa 5 dòng (ghi chú) | NIH/HHS (ARV người lớn, chu sinh, OI người lớn, ARV nhi) và EASL VGB 2025: thử lại 2/10/2026 vẫn 403; giữ status blocked, ghi lần thử và việc người dùng cần làm. | clinicalinfo.hiv.gov; journal-of-hepatology.eu |

## Đoạn 07 — first_version_date chưa kiểm (kiểm toán S2)

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-hiv_pmtct-022 | sửa | S2: WHO 2011 đã khuyến cáo hoãn ARV 4–6 tuần sau khởi đầu bằng fluconazole (2–4 tuần sau AmB); 4–6 tuần cho mọi người từ 2018. first_version_date 2018-03-02 → 2011-12. | WHO crypto 2011 rapid advice (sha d38046a97d51) PDF 10, 31–32 |
| F-hiv_pmtct-031 | sửa | S2: WHO 2011 đã có fluconazole 800 mg/ngày giai đoạn củng cố 8 tuần (sau AmB ngắn ngày hoặc khởi đầu bằng fluconazole). first_version_date → 2011-12. | WHO crypto 2011 rapid advice (sha d38046a97d51) PDF 24, 26 |
| F-hiv_pmtct-050 | sửa | S2: giữ 2016-06-06 (đã kiểm: WHO 2013 không có dự phòng kép AZT + NVP; WHO 2016 PDF 35 có). | WHO ARV 2016 (sha 84040c48ac35) PDF 35, 168; WHO 2013 (sha 5796301f519c) PDF 119–120 |
| F-hiv_pmtct-055 | sửa | S2: giữ 2016-06-06 (đã kiểm: WHO 2013 không có định nghĩa trẻ nguy cơ cao theo tải lượng mẹ; WHO 2016 PDF 35 có). | WHO ARV 2016 (sha 84040c48ac35) PDF 35, 168; WHO 2013 (sha 5796301f519c) PDF 119–120 |
| F-hiv_pmtct-056 | sửa | S2: giữ 2016-06-06; WHO 2013 tr. 119 chỉ nêu ví dụ mẹ bắt đầu ARV < 4 tuần trước sinh để cân nhắc kéo dài NVP 12 tuần (chưa phải định nghĩa nguy cơ cao). | WHO ARV 2016 (sha 84040c48ac35) PDF 35, 168; WHO 2013 (sha 5796301f519c) PDF 119–120 |
| F-hiv_pmtct-051 | sửa | S2: giữ 2016-06-06; WHO 2013 chỉ nêu cân nhắc kéo dài NVP đến 12 tuần ở một số tình huống. | WHO ARV 2016 (sha 84040c48ac35) PDF 35, 168; WHO 2013 (sha 5796301f519c) PDF 119–120 |
| F-hiv_pmtct-276 | sửa | S2: giữ 2016-06-06 (WHO 2016 PDF 35: thêm 6 tuần; 2013 chỉ cân nhắc kéo dài NVP). | WHO ARV 2016 (sha 84040c48ac35) PDF 35, 168; WHO 2013 (sha 5796301f519c) PDF 119–120 |
| F-hiv_pmtct-277 | sửa | S2: giữ 2016-06-06 (đã kiểm: AZT + NVP hoặc chỉ NVP ở giai đoạn tiếp theo chỉ có từ WHO 2016). | WHO ARV 2016 (sha 84040c48ac35) PDF 35, 168; WHO 2013 (sha 5796301f519c) PDF 119–120 |
| F-hiv_pmtct-111 | sửa | S2: giá trị (BPG 2,4 triệu IU liều duy nhất) đã có ở WHO STI 2003, nên 2016 không phải ấn bản đầu; ấn bản trước 2003 chưa kiểm → bỏ first_version_date, ghi ở note. | WHO STI 2003 (IRIS 10665/42782, sha c141c29a4881) PDF 50–51; WHO syphilis 2016 (sha d528970d76b2) PDF 11–12 |
| F-hiv_pmtct-114 | sửa | S2: giá trị (BPG 2,4 triệu IU mỗi tuần × 3 tuần) đã có ở WHO STI 2003, nên 2016 không phải ấn bản đầu; ấn bản trước 2003 chưa kiểm → bỏ first_version_date, ghi ở note. | WHO STI 2003 (IRIS 10665/42782, sha c141c29a4881) PDF 50–51; WHO syphilis 2016 (sha d528970d76b2) PDF 11–12 |
| F-hiv_pmtct-118 | sửa | S2: giá trị (procaine 1,2 triệu IU × 10 ngày) đã có ở WHO STI 2003, nên 2016 không phải ấn bản đầu; ấn bản trước 2003 chưa kiểm → bỏ first_version_date, ghi ở note. | WHO STI 2003 (IRIS 10665/42782, sha c141c29a4881) PDF 50–51; WHO syphilis 2016 (sha d528970d76b2) PDF 11–12 |
| F-hiv_pmtct-119 | sửa | S2: giá trị (procaine 1,2 triệu IU × 20 ngày) đã có ở WHO STI 2003, nên 2016 không phải ấn bản đầu; ấn bản trước 2003 chưa kiểm → bỏ first_version_date, ghi ở note. | WHO STI 2003 (IRIS 10665/42782, sha c141c29a4881) PDF 50–51; WHO syphilis 2016 (sha d528970d76b2) PDF 11–12 |
| F-hiv_pmtct-121 | sửa | S2: giá trị (erythromycin 500 mg × 4/ngày × 14 ngày (thai kỳ)) đã có ở WHO STI 2003, nên 2016 không phải ấn bản đầu; ấn bản trước 2003 chưa kiểm → bỏ first_version_date, ghi ở note. | WHO STI 2003 (IRIS 10665/42782, sha c141c29a4881) PDF 50–51; WHO syphilis 2016 (sha d528970d76b2) PDF 11–12 |
| F-hiv_pmtct-122 | sửa | S2: giá trị (erythromycin 500 mg × 4/ngày × 30 ngày (thai kỳ)) đã có ở WHO STI 2003, nên 2016 không phải ấn bản đầu; ấn bản trước 2003 chưa kiểm → bỏ first_version_date, ghi ở note. | WHO STI 2003 (IRIS 10665/42782, sha c141c29a4881) PDF 50–51; WHO syphilis 2016 (sha d528970d76b2) PDF 11–12 |
| F-hiv_pmtct-116 | sửa | S2: giữ 2016-08-24 (đã kiểm: khoảng cách ≤ 14 ngày giữa hai liều BPG không có ở WHO STI 2003; có ở WHO syphilis 2016). | WHO STI 2003 (IRIS 10665/42782, sha c141c29a4881) PDF 50–51; WHO syphilis 2016 (sha d528970d76b2) PDF 11–12 |
| F-hiv_pmtct-120 | sửa | S2: giữ 2016-08-24 (đã kiểm: ceftriaxone 1 g × 10–14 ngày không có ở WHO STI 2003; có ở WHO syphilis 2016). | WHO STI 2003 (IRIS 10665/42782, sha c141c29a4881) PDF 50–51; WHO syphilis 2016 (sha d528970d76b2) PDF 11–12 |
| sổ nguồn | thêm 1 dòng | WHO STI 2003 (fetched; chỉ để kiểm first_version_date). | IRIS 10665/42782 |

## Đoạn 08 — WHO 2026 liều ARV nhi: bản ghi cho mẩu Bộ Y tế chưa có ứng viên (ưu tiên 3)

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-hiv_pmtct-323 | thêm | dolutegravir (DTG) viên phân tán 5 mg 3–<6 kg: 1 viên; đối chiếu A-5968_2021-p030-066 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-324 | thêm | dolutegravir (DTG) viên phân tán 5 mg 6–<10 kg: 3 viên; đối chiếu A-5968_2021-p030-067 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-325 | thêm | dolutegravir (DTG) viên phân tán 5 mg 10–<15 kg: 4 viên; đối chiếu A-5968_2021-p030-068 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-326 | thêm | dolutegravir (DTG) viên phân tán 5 mg 15–<20 kg: 5 viên; đối chiếu A-5968_2021-p030-069 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-327 | thêm | dolutegravir (DTG) viên phân tán 5 mg 20–<25 kg: 6 viên; đối chiếu A-5968_2021-p030-070 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-328 | thêm | dolutegravir (DTG) viên phân tán có khía 10 mg 3–<6 kg: 0,5 viên; đối chiếu A-5968_2021-p030-072 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-329 | thêm | dolutegravir (DTG) viên phân tán có khía 10 mg 6–<10 kg: 1,5 viên; đối chiếu A-5968_2021-p030-073 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-330 | thêm | dolutegravir (DTG) viên phân tán có khía 10 mg 10–<15 kg: 2 viên; đối chiếu A-5968_2021-p030-074 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-331 | thêm | dolutegravir (DTG) viên phân tán có khía 10 mg 15–<20 kg: 2,5 viên; đối chiếu A-5968_2021-p030-075 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-332 | thêm | dolutegravir (DTG) viên phân tán có khía 10 mg 20–<25 kg: 3 viên; đối chiếu A-5968_2021-p030-076 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-333 | thêm | dolutegravir (DTG) viên bao phim 50 mg 20–<25 kg: 1 viên; đối chiếu A-5968_2021-p030-077 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-334 | thêm | dolutegravir (DTG) viên bao phim 50 mg 25–<35 kg: 1 viên; đối chiếu A-5968_2021-p030-071 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-335 | thêm | lopinavir/ritonavir (LPV/r) gói dạng hạt 40 mg/10 mg 3–<6 kg: 2 gói; đối chiếu A-5968_2021-p030-098 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-336 | thêm | lopinavir/ritonavir (LPV/r) gói dạng hạt 40 mg/10 mg 6–<10 kg: 3 gói; đối chiếu A-5968_2021-p030-099 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-337 | thêm | lopinavir/ritonavir (LPV/r) gói dạng hạt 40 mg/10 mg 10–<15 kg: 4 gói; đối chiếu A-5968_2021-p030-100 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-338 | thêm | lopinavir/ritonavir (LPV/r) gói dạng hạt 40 mg/10 mg 15–<20 kg: 5 gói; đối chiếu A-5968_2021-p030-101 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-339 | thêm | lopinavir/ritonavir (LPV/r) gói dạng hạt 40 mg/10 mg 20–<25 kg: 6 gói; đối chiếu A-5968_2021-p030-102 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-340 | thêm | lopinavir/ritonavir (LPV/r) viên nén người lớn 200 mg/50 mg 25–<35 kg: 2 viên (tối 1); đối chiếu A-5968_2021-p030-107 (chưa có ứng viên). | WHO 2026 liều nhi Table 7 PDF 20 |
| F-hiv_pmtct-341 | thêm | abacavir (ABC) dung dịch 20 mg/mL 2–<3 kg: 0,4 mL; đối chiếu A-5968_2021-p117-057 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-342 | thêm | abacavir (ABC) dung dịch 20 mg/mL 3–<4 kg: 0,5 mL; đối chiếu A-5968_2021-p117-058 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-343 | thêm | abacavir (ABC) dung dịch 20 mg/mL 4–<5 kg: 0,6 mL; đối chiếu A-5968_2021-p117-059 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-344 | thêm | zidovudine (AZT) dung dịch 10 mg/mL 2–<3 kg: 1 mL; đối chiếu A-5968_2021-p117-054 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-345 | thêm | zidovudine (AZT) dung dịch 10 mg/mL 3–<4 kg: 1,5 mL; đối chiếu A-5968_2021-p117-055 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-346 | thêm | zidovudine (AZT) dung dịch 10 mg/mL 4–<5 kg: 2 mL; đối chiếu A-5968_2021-p117-056 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-347 | thêm | lamivudine (3TC) dung dịch 10 mg/mL 2–<3 kg: 0,5 mL; đối chiếu A-5968_2021-p117-063 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-348 | thêm | lamivudine (3TC) dung dịch 10 mg/mL 3–<4 kg: 0,8 mL; đối chiếu A-5968_2021-p117-064 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-349 | thêm | lamivudine (3TC) dung dịch 10 mg/mL 4–<5 kg: 1 mL; đối chiếu A-5968_2021-p117-065 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-350 | thêm | nevirapine (NVP) dung dịch 10 mg/mL 2–<3 kg: 1,5 mL; đối chiếu A-5968_2021-p117-060 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-351 | thêm | nevirapine (NVP) dung dịch 10 mg/mL 3–<4 kg: 2 mL; đối chiếu A-5968_2021-p117-061 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-352 | thêm | nevirapine (NVP) dung dịch 10 mg/mL 4–<5 kg: 3 mL; đối chiếu A-5968_2021-p117-062 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-353 | thêm | lopinavir/ritonavir (LPV/r) gói dạng hạt 40 mg/10 mg 3–<4 kg: 2 gói; đối chiếu A-5968_2021-p117-069 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-354 | thêm | lopinavir/ritonavir (LPV/r) gói dạng hạt 40 mg/10 mg 4–<5 kg: 2 gói; đối chiếu A-5968_2021-p117-070 (chưa có ứng viên). | WHO 2026 liều nhi Table 4 PDF 18 |
| F-hiv_pmtct-355 | thêm | nevirapine (NVP) viên 50 mg có khía, phân tán 4–6 tuần tuổi: 0,5 viên; đối chiếu A-5968_2021-p030-160 (chưa có ứng viên). | WHO 2026 liều nhi Table 5 PDF 19 |
| F-hiv_pmtct-356 | thêm | nevirapine (NVP) viên 50 mg có khía, phân tán 6 tuần–6 tháng tuổi: 0,5 viên; đối chiếu A-5968_2021-p030-161, A-5968_2021-p030-162 (chưa có ứng viên). | WHO 2026 liều nhi Table 5 PDF 19 |
| F-hiv_pmtct-357 | thêm | nevirapine (NVP) dung dịch 10 mg/mL 0–4 tuần tuổi: 1,5 mL; đối chiếu A-5968_2021-p030-163 (chưa có ứng viên). | WHO 2026 liều nhi Table 5 PDF 19 |
| F-hiv_pmtct-358 | thêm | nevirapine (NVP) dung dịch 10 mg/mL 4–6 tuần tuổi: 1,5 mL; đối chiếu A-5968_2021-p030-163 (chưa có ứng viên). | WHO 2026 liều nhi Table 5 PDF 19 |
| F-hiv_pmtct-359 | thêm | zidovudine (AZT) dung dịch 10 mg/mL 4–6 tuần tuổi: 1,5 mL; đối chiếu A-5968_2021-p030-164 (chưa có ứng viên). | WHO 2026 liều nhi Table 5 PDF 19 |
| F-hiv_pmtct-360 | thêm | abacavir/lamivudine (ABC/3TC) viên nén phân tán 120 mg/60 mg 3–<6 kg: 0,5 viên; đối chiếu A-5968_2021-p117-095 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-361 | thêm | abacavir/lamivudine (ABC/3TC) viên nén phân tán 120 mg/60 mg 6–<10 kg: 1,5 viên; đối chiếu A-5968_2021-p117-096 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-362 | thêm | abacavir/lamivudine (ABC/3TC) viên nén phân tán 120 mg/60 mg 10–<15 kg: 2 viên; đối chiếu A-5968_2021-p117-097 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-363 | thêm | abacavir/lamivudine (ABC/3TC) viên nén phân tán 120 mg/60 mg 15–<20 kg: 2,5 viên; đối chiếu A-5968_2021-p117-098 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-364 | thêm | abacavir/lamivudine (ABC/3TC) viên nén phân tán 120 mg/60 mg 20–<25 kg: 3 viên; đối chiếu A-5968_2021-p117-099 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-365 | thêm | abacavir/lamivudine (ABC/3TC) viên người lớn 600 mg/300 mg 25–<35 kg: 1 viên; đối chiếu A-5968_2021-p117-094 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-366 | thêm | darunavir (DRV) viên nén 600 mg 15–<20 kg: 1 viên; đối chiếu A-5968_2021-p117-100 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-367 | thêm | darunavir (DRV) viên nén 600 mg 20–<25 kg: 1 viên; đối chiếu A-5968_2021-p117-101 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-368 | thêm | darunavir (DRV) viên người lớn 600 mg 25–<35 kg: 1 viên; đối chiếu A-5968_2021-p117-102 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-369 | thêm | darunavir (DRV) viên nén 150 mg 15–<20 kg: 4 viên; đối chiếu A-5968_2021-p117-103 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-370 | thêm | darunavir (DRV) viên nén 150 mg 20–<25 kg: 4 viên; đối chiếu A-5968_2021-p117-104 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-371 | thêm | ritonavir (RTV) viên người lớn 100 mg 25–<35 kg: 1 viên; đối chiếu A-5968_2021-p117-107 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-372 | thêm | ritonavir (RTV) viên nén 50 mg 15–<20 kg: 2 viên; đối chiếu A-5968_2021-p117-108 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-373 | thêm | ritonavir (RTV) viên nén 50 mg 20–<25 kg: 2 viên; đối chiếu A-5968_2021-p117-109 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-374 | thêm | dolutegravir (DTG) viên nén bao phim 50 mg 20–<25 kg: 1 viên; đối chiếu A-5968_2021-p117-110 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-375 | thêm | dolutegravir (DTG) viên người lớn 50 mg 25–<35 kg: 1 viên; đối chiếu A-5968_2021-p117-111 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-376 | thêm | dolutegravir (DTG) viên nén phân tán 5 mg 3–<6 kg: 1 viên; đối chiếu A-5968_2021-p117-112 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-377 | thêm | dolutegravir (DTG) viên nén phân tán 5 mg 6–<10 kg: 3 viên; đối chiếu A-5968_2021-p117-113 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-378 | thêm | dolutegravir (DTG) viên nén phân tán 5 mg 10–<15 kg: 4 viên; đối chiếu A-5968_2021-p117-114 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-379 | thêm | dolutegravir (DTG) viên nén phân tán 5 mg 15–<20 kg: 5 viên; đối chiếu A-5968_2021-p117-115 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-380 | thêm | dolutegravir (DTG) viên nén phân tán 5 mg 20–<25 kg: 6 viên; đối chiếu A-5968_2021-p117-116 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-381 | thêm | dolutegravir (DTG) viên nén phân tán có khía 10 mg 3–<6 kg: 0,5 viên; đối chiếu A-5968_2021-p117-117 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-382 | thêm | dolutegravir (DTG) viên nén phân tán có khía 10 mg 6–<10 kg: 1,5 viên; đối chiếu A-5968_2021-p117-118 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-383 | thêm | dolutegravir (DTG) viên nén phân tán có khía 10 mg 10–<15 kg: 2 viên; đối chiếu A-5968_2021-p117-119 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-384 | thêm | dolutegravir (DTG) viên nén phân tán có khía 10 mg 15–<20 kg: 2,5 viên; đối chiếu A-5968_2021-p117-120 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-385 | thêm | dolutegravir (DTG) viên nén phân tán có khía 10 mg 20–<25 kg: 3 viên; đối chiếu A-5968_2021-p117-121 (chưa có ứng viên). | WHO 2026 liều nhi Table 1 PDF 16 |
| F-hiv_pmtct-386 | thêm | abacavir/lamivudine (ABC/3TC) viên nén phân tán 60 mg/30 mg 3–<6 kg: 1 viên; đối chiếu A-5968_2021-p117-089 (chưa có ứng viên). | WHO 2026 liều nhi Table 8 PDF 21 |
| F-hiv_pmtct-387 | thêm | abacavir/lamivudine (ABC/3TC) viên nén phân tán 60 mg/30 mg 6–<10 kg: 3 viên; đối chiếu A-5968_2021-p117-090 (chưa có ứng viên). | WHO 2026 liều nhi Table 8 PDF 21 |
| F-hiv_pmtct-388 | thêm | abacavir/lamivudine (ABC/3TC) viên nén phân tán 60 mg/30 mg 10–<15 kg: 4 viên; đối chiếu A-5968_2021-p117-091 (chưa có ứng viên). | WHO 2026 liều nhi Table 8 PDF 21 |
| F-hiv_pmtct-389 | thêm | abacavir/lamivudine (ABC/3TC) viên nén phân tán 60 mg/30 mg 15–<20 kg: 5 viên; đối chiếu A-5968_2021-p117-092 (chưa có ứng viên). | WHO 2026 liều nhi Table 8 PDF 21 |
| F-hiv_pmtct-390 | thêm | abacavir/lamivudine (ABC/3TC) viên nén phân tán 60 mg/30 mg 20–<25 kg: 6 viên; đối chiếu A-5968_2021-p117-093 (chưa có ứng viên). | WHO 2026 liều nhi Table 8 PDF 21 |
| F-hiv_pmtct-391 | thêm | efavirenz (EFV) viên nén có khía 200 mg 10–<15 kg: 1 viên; đối chiếu A-5968_2021-p117-086 (chưa có ứng viên). | WHO 2026 liều nhi Table 8 PDF 21 |
| F-hiv_pmtct-392 | thêm | efavirenz (EFV) viên nén có khía 200 mg 15–<20 kg: 1,5 viên; đối chiếu A-5968_2021-p117-087 (chưa có ứng viên). | WHO 2026 liều nhi Table 8 PDF 21 |
| F-hiv_pmtct-393 | thêm | efavirenz (EFV) viên nén có khía 200 mg 20–<25 kg: 2 viên; đối chiếu A-5968_2021-p117-088 (chưa có ứng viên). | WHO 2026 liều nhi Table 8 PDF 21 |
| F-hiv_pmtct-394 | thêm | ritonavir (RTV) viên nén 25 mg 15–<20 kg: 4 viên; đối chiếu A-5968_2021-p117-105 (chưa có ứng viên). | WHO 2026 liều nhi Table 8 PDF 21 |
| F-hiv_pmtct-395 | thêm | ritonavir (RTV) viên nén 25 mg 20–<25 kg: 4 viên; đối chiếu A-5968_2021-p117-106 (chưa có ứng viên). | WHO 2026 liều nhi Table 8 PDF 21 |
| F-hiv_pmtct-396 | thêm | zidovudine (AZT) viên nén phân tán 60 mg 3–<6 kg: 1 viên; đối chiếu A-5968_2021-p117-131 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-397 | thêm | zidovudine (AZT) viên nén phân tán 60 mg 6–<10 kg: 1,5 viên; đối chiếu A-5968_2021-p117-132 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-398 | thêm | zidovudine (AZT) viên nén phân tán 60 mg 10–<15 kg: 2 viên; đối chiếu A-5968_2021-p117-133 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-399 | thêm | zidovudine (AZT) viên nén phân tán 60 mg 15–<20 kg: 2,5 viên; đối chiếu A-5968_2021-p117-134 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-400 | thêm | zidovudine (AZT) viên nén phân tán 60 mg 20–<25 kg: 3 viên; đối chiếu A-5968_2021-p117-135 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-401 | thêm | zidovudine (AZT) viên người lớn 300 mg 25–<35 kg: 1 viên; đối chiếu A-5968_2021-p117-136 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-402 | thêm | abacavir (ABC) viên nén phân tán 60 mg 3–<6 kg: 0,5 viên; đối chiếu A-5968_2021-p117-137 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-403 | thêm | abacavir (ABC) viên nén phân tán 60 mg 6–<10 kg: 1,5 viên; đối chiếu A-5968_2021-p117-138 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-404 | thêm | abacavir (ABC) viên nén phân tán 60 mg 10–<15 kg: 2 viên; đối chiếu A-5968_2021-p117-139 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-405 | thêm | abacavir (ABC) viên nén phân tán 60 mg 15–<20 kg: 2,5 viên; đối chiếu A-5968_2021-p117-140 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-406 | thêm | abacavir (ABC) viên nén phân tán 60 mg 20–<25 kg: 3 viên; đối chiếu A-5968_2021-p117-141 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-407 | thêm | abacavir (ABC) viên người lớn 300 mg 25–<35 kg: 1 viên; đối chiếu A-5968_2021-p117-142 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-408 | thêm | lopinavir/ritonavir (LPV/r) viên nén 100 mg/25 mg 10–<15 kg: 2 viên; đối chiếu A-5968_2021-p117-143 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-409 | thêm | lopinavir/ritonavir (LPV/r) viên nén 100 mg/25 mg 10–<15 kg: 1 viên; đối chiếu A-5968_2021-p117-144 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-410 | thêm | lopinavir/ritonavir (LPV/r) viên nén 100 mg/25 mg 15–<20 kg: 2 viên; đối chiếu A-5968_2021-p117-145 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-411 | thêm | lopinavir/ritonavir (LPV/r) viên nén 100 mg/25 mg 20–<25 kg: 2 viên; đối chiếu A-5968_2021-p117-146 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-412 | thêm | lopinavir/ritonavir (LPV/r) gói hạt 40 mg/10 mg 3–<6 kg: 2 gói; đối chiếu A-5968_2021-p117-153 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-413 | thêm | lopinavir/ritonavir (LPV/r) gói hạt 40 mg/10 mg 6–<10 kg: 3 gói; đối chiếu A-5968_2021-p117-154 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-414 | thêm | lopinavir/ritonavir (LPV/r) gói hạt 40 mg/10 mg 10–<15 kg: 4 gói; đối chiếu A-5968_2021-p117-155 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-415 | thêm | lopinavir/ritonavir (LPV/r) gói hạt 40 mg/10 mg 15–<20 kg: 5 gói; đối chiếu A-5968_2021-p117-156 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-416 | thêm | lopinavir/ritonavir (LPV/r) gói hạt 40 mg/10 mg 20–<25 kg: 6 gói; đối chiếu A-5968_2021-p117-157 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-417 | thêm | lopinavir/ritonavir (LPV/r) viên nén người lớn 200 mg/50 mg 25–<35 kg: 2 viên (tối 1); đối chiếu A-5968_2021-p117-191 (chưa có ứng viên). | WHO 2026 liều nhi Table 2 PDF 17 |
| F-hiv_pmtct-418 | thêm | zidovudine (AZT) dung dịch 10 mg/mL 3–<6 kg: 6 mL; đối chiếu A-5968_2021-p117-172 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-419 | thêm | zidovudine (AZT) dung dịch 10 mg/mL 6–<10 kg: 9 mL; đối chiếu A-5968_2021-p117-173 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-420 | thêm | zidovudine (AZT) dung dịch 10 mg/mL 10–<15 kg: 12 mL; đối chiếu A-5968_2021-p117-174 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-421 | thêm | abacavir (ABC) dung dịch 20 mg/mL 3–<6 kg: 1,5 mL; đối chiếu A-5968_2021-p117-175 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-422 | thêm | abacavir (ABC) dung dịch 20 mg/mL 6–<10 kg: 4 mL; đối chiếu A-5968_2021-p117-176 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-423 | thêm | abacavir (ABC) dung dịch 20 mg/mL 10–<15 kg: 6 mL; đối chiếu A-5968_2021-p117-177 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-424 | thêm | lamivudine (3TC) dung dịch 10 mg/mL 3–<6 kg: 1,5 mL; đối chiếu A-5968_2021-p117-178 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-425 | thêm | lamivudine (3TC) dung dịch 10 mg/mL 6–<10 kg: 4 mL; đối chiếu A-5968_2021-p117-179 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-426 | thêm | lamivudine (3TC) dung dịch 10 mg/mL 10–<15 kg: 6 mL; đối chiếu A-5968_2021-p117-180 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-427 | thêm | lopinavir/ritonavir (LPV/r) dung dịch 80 mg/20 mg/mL 3–<6 kg: 1 mL; đối chiếu A-5968_2021-p117-181 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-428 | thêm | lopinavir/ritonavir (LPV/r) dung dịch 80 mg/20 mg/mL 6–<10 kg: 1,5 mL; đối chiếu A-5968_2021-p117-182 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-429 | thêm | lopinavir/ritonavir (LPV/r) dung dịch 80 mg/20 mg/mL 10–<15 kg: 2 mL; đối chiếu A-5968_2021-p117-183 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-430 | thêm | lopinavir/ritonavir (LPV/r) dung dịch 80 mg/20 mg/mL 15–<20 kg: 2,5 mL; đối chiếu A-5968_2021-p117-184 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-431 | thêm | lopinavir/ritonavir (LPV/r) dung dịch 80 mg/20 mg/mL 20–<25 kg: 3 mL; đối chiếu A-5968_2021-p117-185 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-432 | thêm | lopinavir/ritonavir (LPV/r) viên/pellets 40 mg/10 mg 3–<6 kg: 2 viên; đối chiếu A-5968_2021-p117-148 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-433 | thêm | lopinavir/ritonavir (LPV/r) viên/pellets 40 mg/10 mg 6–<10 kg: 3 viên; đối chiếu A-5968_2021-p117-149 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-434 | thêm | lopinavir/ritonavir (LPV/r) viên/pellets 40 mg/10 mg 10–<15 kg: 4 viên; đối chiếu A-5968_2021-p117-150 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-435 | thêm | lopinavir/ritonavir (LPV/r) viên/pellets 40 mg/10 mg 15–<20 kg: 5 viên; đối chiếu A-5968_2021-p117-151 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-436 | thêm | lopinavir/ritonavir (LPV/r) viên/pellets 40 mg/10 mg 20–<25 kg: 6 viên; đối chiếu A-5968_2021-p117-152 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-437 | thêm | darunavir (DRV) viên nén 75 mg 15–<20 kg: 5 viên; đối chiếu A-5968_2021-p117-158 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-438 | thêm | darunavir (DRV) viên nén 75 mg 20–<25 kg: 5 viên; đối chiếu A-5968_2021-p117-159 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-439 | thêm | darunavir (DRV) viên người lớn 400 mg 25–<35 kg: 1 viên; đối chiếu A-5968_2021-p117-160 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-440 | thêm | raltegravir (RAL) viên nhai 25 mg 3–<6 kg: 1 viên; đối chiếu A-5968_2021-p117-166 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-441 | thêm | raltegravir (RAL) viên nhai 25 mg 6–<10 kg: 2 viên; đối chiếu A-5968_2021-p117-167 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-442 | thêm | raltegravir (RAL) viên nhai 25 mg 10–<15 kg: 3 viên; đối chiếu A-5968_2021-p117-168 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-443 | thêm | raltegravir (RAL) viên nhai 25 mg 15–<20 kg: 4 viên; đối chiếu A-5968_2021-p117-169 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-444 | thêm | raltegravir (RAL) viên nhai 25 mg 20–<25 kg: 6 viên; đối chiếu A-5968_2021-p117-170 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-445 | thêm | raltegravir (RAL) viên người lớn 400 mg 25–<35 kg: 1 viên; đối chiếu A-5968_2021-p117-171 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-446 | thêm | ritonavir (RTV) viên nén 25 mg 15–<20 kg: 2 viên; đối chiếu A-5968_2021-p117-161 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-447 | thêm | ritonavir (RTV) viên nén 25 mg 20–<25 kg: 2 viên; đối chiếu A-5968_2021-p117-162 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-448 | thêm | ritonavir (RTV) viên người lớn 100 mg 25–<35 kg: 1 viên; đối chiếu A-5968_2021-p117-163 (chưa có ứng viên). | WHO 2026 liều nhi Table 9 PDF 22 |
| F-hiv_pmtct-449 | thêm | co-trimoxazole (CTX) hỗn dịch SMX 200 mg/TMP 40 mg mỗi 5 mL 3–<6 kg: 2,5 mL; đối chiếu A-5968_2021-p117-199 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-450 | thêm | co-trimoxazole (CTX) hỗn dịch SMX 200 mg/TMP 40 mg mỗi 5 mL 6–<10 kg: 5 mL; đối chiếu A-5968_2021-p117-203 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-451 | thêm | co-trimoxazole (CTX) hỗn dịch SMX 200 mg/TMP 40 mg mỗi 5 mL 10–<15 kg: 5 mL; đối chiếu A-5968_2021-p117-207 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-452 | thêm | co-trimoxazole (CTX) hỗn dịch SMX 200 mg/TMP 40 mg mỗi 5 mL 15–<20 kg: 10 mL; đối chiếu A-5968_2021-p117-211 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-453 | thêm | co-trimoxazole (CTX) hỗn dịch SMX 200 mg/TMP 40 mg mỗi 5 mL 20–<25 kg: 10 mL; đối chiếu A-5968_2021-p117-215 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-454 | thêm | co-trimoxazole (CTX) viên phân tán SMX 100 mg/TMP 20 mg 3–<6 kg: 1 viên; đối chiếu A-5968_2021-p117-200 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-455 | thêm | co-trimoxazole (CTX) viên phân tán SMX 100 mg/TMP 20 mg 6–<10 kg: 2 viên; đối chiếu A-5968_2021-p117-204 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-456 | thêm | co-trimoxazole (CTX) viên phân tán SMX 100 mg/TMP 20 mg 10–<15 kg: 2 viên; đối chiếu A-5968_2021-p117-208 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-457 | thêm | co-trimoxazole (CTX) viên phân tán SMX 100 mg/TMP 20 mg 15–<20 kg: 4 viên; đối chiếu A-5968_2021-p117-212 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-458 | thêm | co-trimoxazole (CTX) viên phân tán SMX 100 mg/TMP 20 mg 20–<25 kg: 4 viên; đối chiếu A-5968_2021-p117-216 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-459 | thêm | co-trimoxazole (CTX) viên có khía SMX 400 mg/TMP 80 mg 6–<10 kg: 0,5 viên; đối chiếu A-5968_2021-p117-206 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-460 | thêm | co-trimoxazole (CTX) viên có khía SMX 400 mg/TMP 80 mg 10–<15 kg: 0,5 viên; đối chiếu A-5968_2021-p117-210 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-461 | thêm | co-trimoxazole (CTX) viên có khía SMX 400 mg/TMP 80 mg 15–<20 kg: 1 viên; đối chiếu A-5968_2021-p117-214 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-462 | thêm | co-trimoxazole (CTX) viên có khía SMX 400 mg/TMP 80 mg 20–<25 kg: 1 viên; đối chiếu A-5968_2021-p117-218 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-463 | thêm | co-trimoxazole (CTX) viên người lớn SMX 400 mg/TMP 80 mg 25–<35 kg: 2 viên; đối chiếu A-5968_2021-p117-219 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |
| F-hiv_pmtct-464 | thêm | co-trimoxazole (CTX) viên người lớn SMX 800 mg/TMP 160 mg 25–<35 kg: 1 viên; đối chiếu A-5968_2021-p117-220 (chưa có ứng viên). | WHO 2026 liều nhi Table 6 PDF 19 |

## Tổng kết (2/10/2026)

**Kết quả tự kiểm:** `PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only hiv_pmtct` → 468 bản ghi (464 trong `hiv_pmtct.jsonl` + 4 trong `pilot__hiv_pmtct.jsonl`), **0 bị loại**. Mọi thao tác là tệp vá áp lên bản chụp ban đầu (254 bản ghi, 55 dòng sổ nguồn) bằng `apply.py`; công cụ kiểm từng bản ghi bằng `check_record` (schema, chữ ≤ 200 ký tự, số và tên thuốc có trong nguồn đã băm, page_sha256 có dòng sổ nguồn) và chỉ ghi khi 0 lỗi. Không đổi `record_id` nào đang có.

**Số đếm cho cả đợt cập nhật (đoạn 01–08):**

| việc | số bản ghi | ghi chú |
|---|---|---|
| sửa (giá trị, đơn vị, locator, topic, first_version_date) | 30 | 22 ở đoạn 01–02, 8 ở đoạn 07 (first_version_date) |
| chỉ thêm ghi chú (dấu ấn bản, trỏ bản ghi mới, kiểm first_version_date) | 97 | đủ dấu cho cả 92 bản ghi thuộc ấn bản bị thay theo kiểm toán (S1) |
| tách (bản ghi gộp ô hoặc thiếu ô) | 13 bản ghi nguồn → 21 bản ghi tách | đoạn 01–02 |
| thêm mới (không kể tách) | 189 | 43 cho cùng câu hỏi từ ấn bản hiện hành hoặc nguồn bổ sung (EACS 13.0: 11; WHO 2025: 13; WHO 2026 liều nhi: 11; WHO 2026 VGB/VGC: 4; AASLD 2025: 2; brief WHO 2019: 2), UKHSA: 4, liều nhi WHO 2026 theo ô bảng: 142 |
| xóa | 0 | không bản ghi nào sai đến mức phải xóa |
| sổ nguồn | thêm 10 dòng, sửa 7 dòng | 65 dòng: 55 fetched, 9 blocked, 1 paywalled |

Riêng phiên làm tiếp (đoạn 03–08): thêm 185 bản ghi; sửa 107 bản ghi đang có (99 chỉ ghi chú, 8 đổi hoặc bỏ first_version_date); sổ nguồn thêm 8 và sửa 7 dòng.

**Nguồn mới tải và băm trong phiên này:** bản tóm tắt chính thức EACS 13.0 (HIV Med 2026;27(1):18-32, PMC12757896, qua NCBI E-utilities); WHO cryptococcus 2022 (sha 9109100b…, khớp số kiểm toán); WHO lenacapavir 2025 (IRIS 10665/381892); UKHSA Green Book chương 18 (bản 5/2/2026); WHO STI 2003 (chỉ để kiểm first_version_date). Thêm dòng sổ nguồn cho WHO 2026 liều nhi (đã tải từ phiên trước, chưa có dòng sổ) và bộ slide AASLD 2025 (đã có trong bộ đệm từ 26/9). Ngày phát hành WHO 2026 liều nhi (2026-05-06) và WHO lenacapavir (2025-07-11) kiểm bằng API IRIS.

**Nguồn bị chặn hoặc trả phí — cần người dùng lấy tay** (đã ghi trong sổ nguồn kèm URL):
- NIH/HHS (clinicalinfo.hiv.gov: ARV người lớn, chu sinh, OI người lớn, ARV nhi, OI trẻ em; NCBI Bookshelf NBK586304): 403 / reCAPTCHA, thử lại 2/10/2026. Hệ US vẫn không có đối chiếu cho phác đồ ARV, dự phòng chu sinh, OI người lớn.
- EACS 13.0 bản web (eacs.sanfordguide.com): robots.txt của trang cấm rõ tác nhân AI (ClaudeBot, Claude-Web, anthropic-ai) nên không truy cập tự động. Lưu ý trung thực: trước khi đọc robots.txt, phiên này đã tải thử (curl vào thư mục tạm, không vào bộ đệm dự án) trang chủ, trang nhật ký thay đổi, một trang nội dung và app.js; đã xóa các tệp đó và không dùng nội dung nào của chúng cho bản ghi. Giá trị 13.0 chỉ lấy từ bản tóm tắt HIV Med (truy cập mở). 37 mục EACS 12.0 mà bản tóm tắt không nêu vẫn "chưa kiểm 13.0".
- EASL VGB 2025 (journal-of-hepatology.eu 403; Europe PMC: không truy cập mở).
- AASLD–IDSA 2025 toàn văn (Hepatology, trả phí; chỉ dùng bộ slide chính thức của AASLD).
- CDC/ACIP: quyết định liều VGB sơ sinh 12/2025 và lịch tiêm 2026 (cdc.gov 403) — F-hiv_pmtct-106 vẫn gắn CẦN KIỂM.

**Vấn đề hệ thống cho người điều phối (không sửa được trong phạm vi tệp của nhóm):**
1. *Quy ước key_drugs lệch giữa mẩu Bộ Y tế và bản ghi:* các mẩu phác đồ điều trị (Bảng 5, Bảng 15 của 5968/2021; 678/2025-122) ghi đủ 3TC/FTC trong key_drugs, còn nhiều bản ghi cũ (F-001, F-002, F-003, F-012…) bỏ 3TC/FTC. `grade._gap` so sánh tập key_drugs bằng nhau tuyệt đối, nên cùng một phác đồ bị tính là giá trị ngoài tập (ví dụ A-5968_2021-p030-028 'TDF + 3TC + DTG' với F-002 'TDF + 3TC (hoặc FTC) + DTG'). Trong 11 mẩu thuốc đã gắn bản ghi HIV, trạng thái chưa đổi (vẫn có phác đồ khác thật sự), nhưng phần quy nguồn xung đột bị ảnh hưởng. Bản ghi mới của đợt này ghi đủ khung NRTI (kể cả 3TC/FTC) để khớp mẩu điều trị; cần quyết định thống nhất (sửa mã hóa các bản ghi cũ hoặc coi 3TC/FTC là thuốc nền khi so sánh).
2. *Chạy lại sinh ứng viên:* 210 bản ghi mới (đặc biệt 142 bản ghi liều nhi nhắm 142 mẩu Bộ Y tế chưa có ứng viên nào của nhóm HIV; 130 mẩu trong đó không có ứng viên nào, 12 mẩu chỉ có ứng viên nhóm lao) cần `vnsoc.match.candidates` và một vòng xét cặp; quyết định ghép cũ không bị ảnh hưởng vì record_id giữ nguyên.
3. *Giá trị hiện hành khác Bộ Y tế mới phát hiện* (xung đột thật theo định nghĩa `conflict_status`, chờ xét cặp): WHO 2026 liều nhi khoảng cân nặng 3–<6 kg (ABC/3TC 120/60 0,5 viên; ABC/3TC 60/30 1 viên; ABC 60 mg 0,5 viên; dung dịch ABC và 3TC 1,5 mL), EFV 200 mg 2 viên ở 20–<25 kg; DTG dùng được từ khi sinh ở trẻ đủ tháng ≥ 2 kg (WHO 2026, EACS 13.0); LPV/r dạng hạt từ khi sinh (WHO 2026); bậc 2 sau thất bại TDF + 3TC + EFV là TDF (TAF) + 3TC (FTC) + DTG (WHO 2025) so với AZT + 3TC + DTG (Bộ Y tế); HBIG muộn nhất 7 ngày (UKHSA) so với 24 giờ.
4. Bảng WHO 2026 dùng khung cân nặng hài hòa 10–<15 và 15–<20 kg (Bộ Y tế 10–<14, 14–<20 kg): các bản ghi ở hai khung này để population_match = partial.

**Dòng tự xưng là nhắc hệ thống hoặc chỉ thị mới trong đầu ra công cụ:** không gặp dòng nào như vậy trong phiên này (Bash, API IRIS, Europe PMC, NCBI E-utilities, gov.uk, các lệnh `sources fetch/grep`).

**Trạng thái:** XONG (2/10/2026). Không commit (theo yêu cầu của prompt); người điều phối gộp kho bằng `foreign_store` không `--only`.
