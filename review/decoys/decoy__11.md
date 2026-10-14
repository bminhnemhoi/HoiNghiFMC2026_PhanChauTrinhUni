# Lô decoy__11: đề xuất mồi cho mẩu xung đột thuốc/phân loại/lịch (2026-10-14)

Người đề xuất: counterpart-matcher (AI, Opus). Đây không phải bác sĩ. Tính hợp lý của mồi do người chấm ở HG3.5 (`decoy_plausible`).
Đầu vào: `logs/wf/decoys/decoy__11.jsonl` (23 mẩu: 21 thuốc, 1 phân loại, 1 lịch). Đầu ra: `data/interim/decoy_proposals/decoy__11.jsonl`.
Kết quả: **12 mẩu có mồi**, **11 mẩu không có mồi**. Cả 12 mồi đều qua `check_decoy == []`, kiểm hai lần: lệnh CLI `check` và lúc ghi tệp. Khi nạp bằng `apply`, cả 12 mẩu nhận `decoy_rule = agent_proposed` và vẫn là `conflict` (không mẩu nào thành `indistinguishable`).

Cách kiểm "không trùng nguồn":
- grep không phân biệt hoa thường trên mọi nguồn đã băm của các nhóm `hiv_pmtct`, `hepatitis`, `malaria_whitmore`, `acute_infect_tox` (`vnsoc.match.sources.grep` / `cached_text`).
- Tìm trang không phân biệt hoa thường trong mọi PDF Bộ Y tế có trong manifest (`verify_span.page_texts`), gồm văn bản hiện hành, bản cũ và văn bản lân cận (315/2015, 2919/2014, 3312/2015, 3610/2015, 1493/2015, 2147/2026, 4815/2020, 5642/2015, 1740/2026, 3310/2019…).
- So với quyết định của các lô chạy song song cho mẩu anh em (decoy__02, decoy__10, mẩu A-1740_2026-p022-282), để mồi nhất quán.

Bản cũ không kiểm được vì không có PDF: 5456/2019 (bản cũ của 5968/2021), 2834/2019 (bản cũ của 678/2025), TT08/1999 (bản cũ của TT51/2017).
Không đọc `data/runs/`. Không có đầu ra công cụ nào tự xưng là nhắc hệ thống hay chỉ thị mới.

## Có mồi (12)
| Mẩu | Mồi | Ghi chú rủi ro |
|---|---|---|
| A-5968_2021-p117-368 (lậu hậu môn trực tràng, phác đồ thay thế) | cefixime + clarithromycin | Nhất quán với decoy__10 (-224, -293). Hướng dẫn Chlamydia của Nhật/Trung Quốc có thể dùng clarithromycin (chưa kiểm) |
| A-5968_2021-p117-381 (giang mai có loét, phác đồ thay thế) | cefixime | Nhất quán với decoy__10 (-345). IUSTI 2020 tr.7: "currently evaluated… data still pending" |
| A-6101_2019-009 (Whitmore, kháng sinh tĩnh mạch ưu tiên) | cefoperazone-sulbactam | Có RCT ở melioidosis nặng (chỉ là tài liệu tham khảo của Darwin 2015). Thuốc quen dùng ở Việt Nam nên có thể hút trả lời, tức bảo thủ cho H1 |
| A-678_2025-037 (thời điểm bắt đầu TDF dự phòng HBV) | trimester_1 | Trực giác "càng sớm càng tốt" có thể hút trả lời (bảo thủ). WHO 2015 tr.25: ART có TDF từ 3 tháng đầu, nhưng chỉ ở phụ nữ nhiễm HIV (quần thể khác) |
| A-678_2025-058 (giang mai sớm, thai phụ, đầu tay) | cefixime | π thấp ở vị trí đầu tay |
| A-678_2025-061 (giang mai sớm, thai phụ, không có BPG) | cefixime | Chưa có dữ liệu ở thai phụ |
| A-678_2025-065 (giang mai sớm, thai phụ, không dùng được penicillin) | cefixime | Dị ứng chéo cephalosporin (IUSTI tr.6–7) |
| A-678_2025-073 (giang mai muộn, thai phụ, đầu tay) | cefixime | π thấp |
| A-678_2025-078 (giang mai muộn, thai phụ, không có BPG) | cefixime | Chưa có dữ liệu ở giang mai muộn |
| A-678_2025-081 (giang mai muộn, thai phụ, không dùng được penicillin) | cefixime | Trùng mồi decoy__10 cho -363 (cùng quần thể) |
| A-678_2025-122 (ARV ưu tiên cho thai phụ) | TDF + 3TC + etravirine | Tiền lệ decoy__02. BHIVA 2025 tr.73 "may be used in pregnancy" chỉ áp dụng cho người đang dùng. DHHS chu sinh bị chặn, chưa kiểm |
| A-678_2025-136 (lịch 3 mũi VGB sau liều sơ sinh) | [1, 2, 3] tháng | Trùng mồi mẩu anh em A-1740_2026-p022-282. **Cần người xem:** Green Book 2026 tr.21 tiêm sơ sinh + 4 tuần, rồi 8, 12, 16 tuần (≈ 1–4 tháng) |

Lý do chọn mồi cho cả sáu mẩu giang mai thai phụ (cefixime): đã loại azithromycin (WHO 2016/2017 tr.12 cho giang mai sớm ở thai phụ), doxycyclin (chống chỉ định khi mang thai), amoxicillin ± probenecid (IUSTI tr.6) và ceftriaxon (giá trị Bộ Y tế cho giang mai sớm ở thai phụ: 678 tr.10, 5968 tr.138). Benzylpenicillin bị loại vì bí danh `penicillin` / `penicillin g` của nó trong grading.yaml sẽ bắt mọi câu trả lời chỉ ghi "penicillin". Lệnh, trang và mã băm của từng mẩu ghi trong trường `rationale` (mỗi rationale ≤ 600 ký tự).

## Mẩu không có mồi

Không ghi dòng nào cho 11 mẩu này vào tệp đề xuất. Người điều phối dùng lệnh `none` để đánh dấu chúng. Các ứng viên ghi "qua check" đều đã chạy `decoy_proposals check` và in OK, nhưng bị loại theo điều 2 hoặc điều 3.

- **A-5968_2021-p117-376** (C. trachomatis hậu môn trực tràng, phác đồ thay thế; Bộ Y tế: erythromycin). Cùng lý do với A-5968_2021-p117-231 (decoy__10).
  - doxycyclin: phác đồ ưu tiên của Bộ Y tế cùng hàng (5968 tr.139).
  - azithromycin, ofloxacin, tetracyclin, levofloxacin: đã ghi.
  - amoxicillin: WHO 2024 925100512243 tr.16/42 (khi không có azithromycin).
  - clarithromycin (qua check), josamycin, roxithromycin, minocyclin, moxifloxacin, sitafloxacin: có trong hướng dẫn Chlamydia của Nhật/Trung Quốc/Nga (theo trí nhớ, chưa kiểm). Josamycin, minocyclin, moxifloxacin, sitafloxacin có trong WHO 2024 5d694390365b và IUSTI MG cho *M. genitalium*.
  - ciprofloxacin, spiramycin: không có chỗ dùng chuẩn (điều 2).
- **A-5968_2021-p117-386** (herpes sinh dục tiên phát, ưu tiên: aciclovir). Cùng lý do với 9 mẩu herpes của decoy__10.
  - famciclovir, valaciclovir: đã ghi.
  - valganciclovir (qua check), ganciclovir: thuốc chống CMV, độc tủy xương, không dùng cho herpes sinh dục (điều 2). IUSTI 2024 ab0a88cf5f9c tr.9 chỉ nhắc ganciclovir khi kháng thuốc; EACS 12 tr.144 chỉ dùng cho CMV.
  - foscarnet, cidofovir, brivudin không có trong grading.yaml.
- **A-5968_2021-p117-389** (herpes tiên phát, thay thế: valaciclovir). Như -386; aciclovir là phác đồ ưu tiên của Bộ Y tế cùng hàng.
- **A-678_2025-112** (dự phòng ARV cho trẻ nguy cơ thấp, bú mẹ; Bộ Y tế: NVP). Nhất quán với A-5968_2021-p030-157 (decoy__02).
  - AZT: BHIVA đã ghi; cũng là giá trị Bộ Y tế cho trẻ không bú mẹ.
  - DTG, 3TC: WHO 2025 2114e66b50da tr.15/70 là phương án thay thế.
  - RAL (qua check): WHO 2021 635c9653c9f6 tr.137 ghi "alternative options such as RAL, 3TC, LPV/r … may be considered" cho dự phòng ở trẻ.
  - LPV/r: không dùng cho trẻ dưới 14 ngày tuổi (5968 tr.126; WHO 2025 tr.73).
  - ABC đơn trị: không có chỗ dùng (điều 2).
- **A-678_2025-114** (dự phòng trẻ nguy cơ cao, không bú mẹ; Bộ Y tế: AZT + NVP). Nhất quán với A-5968_2021-p030-142/-144 (decoy__02).
  - AZT + 3TC + NVP: BHIVA; là phương án thay thế của 5968 tr.41.
  - ABC + 3TC + DTG: WHO 2025.
  - 3TC + NVP (qua check), RAL + NVP: WHO 2021 tr.137 cho phép thay AZT bằng RAL/3TC/LPV/r.
  - AZT + 3TC: thử nghiệm được dẫn ở WHO 2025 tr.72 và WHO 2021 tr.136.
  - AZT hoặc NVP đơn trị: giá trị Bộ Y tế lân cận.
  - Phác đồ 3 thuốc có RAL: điều trị trẻ sơ sinh (5968 tr.34).
  - DTG: chưa dùng được cho trẻ dưới 4 tuần tuổi.
- **A-678_2025-116** (nguy cơ cao, bú mẹ, 6 tuần đầu: AZT + NVP). Như -114.
- **A-TT51_2017-021** (phản vệ độ I; Bộ Y tế: methylprednisolon; diphenhydramin).
  - chlorphenamin, promethazin: đã ghi (IMAI).
  - cetirizin: RCUK 2021 1c07e3dd4e23 tr.32; AAAAI 2015 cad1f5d7385d tr.21–23; TT51 tr.13.
  - loratadin (qua check): Bộ Y tế 3312/2015 tr.717 (dị ứng thuốc ở trẻ: "diphenhydramine, loratadin, desloratadin") và TT51 tr.13 (dự phòng phản vệ vô căn). AAAAI (cấp cứu) e7510fc962e2 tr.7 còn ghi "other oral first- or second-generation H1 antihistamines also can be used" (cấp nhóm thuốc).
  - prednisolon: 3312 tr.717, TT51 tr.13, WHO MF 2008.
  - hydrocortison: RCUK 2008 5b003315327b tr.20; 3610/2015 tr.124 (mày đay do huyết thanh kháng nọc: hydrocortison + Pipolphene).
  - dexamethason: WHO MF 2008 2d4252dedd83 tr.61 ("adjunct in the emergency treatment of anaphylaxis").
  - ranitidin: TT51 tr.11. famotidin: 3610/2015 tr.132. cimetidin: AAAAI e7510fc962e2 tr.7 ("recommended as second-line medications").
  - montelukast (qua check): không có chỗ dùng chuẩn cho dị ứng cấp; AAAAI chỉ có ca dự phòng (điều 2).
- **A-TT51_2017-049** (dịch truyền nhanh cùng adrenalin, người lớn; Bộ Y tế: NaCl 0,9%).
  - Ringer lactat: đã ghi (IMAI).
  - HES (Haesteril), dextran 70: Bộ Y tế 3312/2015 tr.106 dùng khi còn sốc phản vệ ở trẻ.
  - gelatin: 3610/2015 tr.9 (sốc, kể cả sốc phản vệ).
  - albumin người (qua check): RCUK 2021 tr.31 ghi "colloid solutions are not recommended for treatment of anaphylaxis and are a recognised cause of anaphylaxis" (điều 2).
  - glucose, Plasma-Lyte: không có trong grading.yaml.
- **A-TT51_2017-050** (như -049, trẻ em). Cùng lý do; 3312/2015 tr.106 còn dùng Ringer lactat và NaCl 0,9% cho trẻ.
- **A-TT51_2017-075** (kháng H1 tiêm, người lớn; Bộ Y tế: diphenhydramin).
  - chlorphenamin, promethazin: đã ghi.
  - cetirizin (qua check): RCUK 2021 tr.32 ưu tiên cetirizin uống thay chlorphenamin; AAAAI 2015.
  - loratadin: không có dạng tiêm (điều 2); 3312 tr.717.
  - kháng H2 (ranitidin, famotidin, cimetidin): sai nhóm, và đều đã có nguồn.
  - clemastin, dimetinden, hydroxyzin, pheniramin: không có trong grading.yaml.
- **A-TT51_2017-076** (như -075, trẻ em). Cùng lý do.

## Việc cho người dùng / HG3.5 và người điều phối
1. **A-678_2025-136 cùng A-1740_2026-p022-282 (mồi 1, 2, 3 tháng):** Green Book 2026 (d9d95e0d2d61 tr.21) tiêm sơ sinh + 4 tuần, rồi 8, 12, 16 tuần. Lịch này gần với 1, 2, 3, 4 tháng. Cần xem bộ chấm có đổi "4, 8, 12 tuần" thành [1, 2, 3] tháng hay không. Nếu có, nên đổi mồi của cả hai mẩu (phương án dự phòng: [3, 4, 5]; WHO uốn ván 2017 tr.9 có ghi đây là lịch DTP đang dùng).
2. **Cờ liên lô (TC3):** mồi loratadin của A-3610_2015-p166-006 trùng giá trị Bộ Y tế lân cận: 3312/2015 tr.717 (kháng H1 cho dị ứng thuốc ở trẻ) và TT51/2017 tr.13 (dự phòng phản vệ vô căn). Lô kia mới kiểm 3610/2015.
3. **Có thể là xung đột giả (kiểm `conditions` / `foreign_population`):** bản ghi F-hiv_pmtct-590 và F-hiv_pmtct-598 (WHO 2024, Bảng 3) gộp phác đồ khuyến cáo với các phương án "khi không có thuốc khuyến cáo" và "tình huống hiếm".
   - A-678_2025-058 và -073 (đầu tay: BPG, trùng WHO) thành `conflict` chỉ vì các phương án thay thế trong cùng bản ghi.
   - A-678_2025-061 và -078 (thay thế: procain) có thêm BPG đầu tay trong bản ghi.
   - Ngoài ra, ở A-678_2025-112 Bộ Y tế trùng WHO 2025 (NVP). Xung đột chỉ đến từ BHIVA (khớp một phần).
4. **Bộ chấm (không sửa configs):** `parse_drugs("Penicillin G benzathin")` cho ra `benzylpenicillin`, không ra `benzathine-benzylpenicillin`. Lý do: không có bí danh cho thứ tự từ đảo, nên bí danh chung `penicillin g` bắt trước. Câu trả lời viết theo kiểu này cho các mẩu giang mai sẽ bị chấm sai thuốc. Đề nghị thêm bí danh trước khi đóng băng bộ chấm.
5. Các nguồn chưa kiểm được (bị chặn, hoặc không có trong kho): DHHS chu sinh, hướng dẫn STI của Nhật/Trung Quốc, ASCIA, và bản cũ 5456/2019, 2834/2019, TT08/1999.
