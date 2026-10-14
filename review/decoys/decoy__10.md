# Lô decoy__10: đề xuất mồi cho mẩu xung đột thuốc (2026-10-14)

Người đề xuất là counterpart-matcher, một agent AI (Opus), không phải bác sĩ. Tính hợp lý của mồi sẽ do người chấm ở HG3.5 (`decoy_plausible`).
- Đầu vào: `logs/wf/decoys/decoy__10.jsonl`, gồm 26 mẩu thuốc, đều lấy từ 5968/2021, Phụ lục 9–13 (điều trị nhiễm khuẩn lây truyền qua đường tình dục theo hội chứng).
- Đầu ra: `data/interim/decoy_proposals/decoy__10.jsonl`, 13 dòng. Trước khi chạy lô này chưa có tệp đề xuất nào cho lô.

**Kết quả:** 13 mẩu có mồi, 13 mẩu không có mồi.

Kiểm bằng mã:
- Cả 13 mồi đều qua lệnh `python -m vnsoc.match.decoy_proposals check`, lệnh in "OK — check_decoy == []".
- Mỗi dòng được kiểm lại bằng `check_decoy` ngay trước khi ghi.
- Đã chạy thử `apply` + `finalize` trên cả 26 mẩu. Cả 26 vẫn là `conflict`, không mẩu nào thành `indistinguishable`. 13 mẩu nhận `decoy_rule = agent_proposed`.
- `conflict_family` chưa được gán ở đầu vào (None ở cả 26 mẩu).

Cách kiểm "không trùng nguồn":
- **Kho:** so tập INN (`drug_leaves`) với mọi bản ghi `data/interim/foreign_parts/*.jsonl` và với giá trị Bộ Y tế của mọi mẩu.
- **Nguồn nước ngoài đã băm:** grep bằng `vnsoc.match.sources` trên các nguồn STI của nhóm `hiv_pmtct`:
  - WHO 2021 STI b4882bbefbdd, WHO 2024 NG/CT/TP 925100512243, WHO 2024 TV/MG/CA/BV 5d694390365b, WHO 2026 handbook efb3dd728857, WHO 2003 c141c29a4881;
  - WHO 2016 giang mai d528970d76b2, WHO 2017 giang mai ở thai phụ e6a72c785092, WHO 2016 HSV 677a4a2600e5;
  - CDC 2021 dd4c39a8577a, EACS 12 2dfc1125a50f;
  - IUSTI: GC 976e30cabfec, CT 6ec9dc96301d, NGU c1a36530598e, MG 67f929803754, giang mai d7200f5f3221, PID e337f6e118f1, tiết dịch âm đạo 8148fee46f58, herpes ab0a88cf5f9c.
- **Văn bản Bộ Y tế:** `verify_span --find` trên 5968/2021 và các văn bản lân cận 315/2015, 678/2025. Bản 678_2025__3241fdd5.pdf chỉ có 1 trang quyết định.
- **Văn bản cũ không có PDF:** 5968/2021 thay 5456/2019, 678/2025 thay 2834/2019, cả hai bản cũ đều không có PDF nên không kiểm được.
- **Không có trong dự án:** hướng dẫn Bộ Y tế về chẩn đoán và điều trị bệnh lây truyền qua đường tình dục. 5968 tr.84–86 có dẫn đến hướng dẫn này nhưng manifest không có, nên không kiểm được. Đây là rủi ro còn lại chung cho cả lô.
- **Trang mở thêm, không băm:** CDC 2010 STD Treatment Guidelines (cdc.gov, MMWR RR-59-12, đoạn về lậu). Dùng trang này để loại cefpodoxim.

Không đọc `data/runs/`.

## Mẩu có mồi (13)

| Mẩu | Giá trị Bộ Y tế | Mồi | Ghi chú / rủi ro |
|---|---|---|---|
| A-5968_2021-p117-223 (lậu niệu đạo, ưu tiên) | CRO + AZM | ceftriaxone + clarithromycin | Thay macrolid. Rủi ro: Nhật/Trung Quốc có thể dùng CLR cho Chlamydia (theo trí nhớ, chưa kiểm), khi đó phối hợp này được ngầm chấp nhận |
| A-5968_2021-p117-292 (lậu, đau bụng dưới, ưu tiên) | CRO + AZM | ceftriaxone + clarithromycin | như trên. Phác đồ viêm tiểu khung của IUSTI, CDC, WHO 2003 không có CLR |
| A-5968_2021-p117-367 (lậu hậu môn trực tràng, ưu tiên) | CRO + AZM | ceftriaxone + clarithromycin | như trên |
| A-5968_2021-p117-224 (lậu niệu đạo, thay thế) | CFM + AZM | cefixime + clarithromycin | Cefpodoxim + AZM bị loại: CDC 2010 ghi cefpodoxim "can be considered an alternative" |
| A-5968_2021-p117-293 (lậu, đau bụng dưới, thay thế) | CFM + AZM | cefixime + clarithromycin | như trên |
| A-5968_2021-p117-242 (M. genitalium, tiết dịch niệu đạo tái phát) | azithromycin | clarithromycin | Đã có nguồn nên bị loại: moxifloxacin, josamycin, doxycyclin, minocyclin, sitafloxacin, pristinamycin. Hướng dẫn Nhật chưa kiểm |
| A-5968_2021-p117-289 (M. genitalium ở cổ tử cung) | azithromycin | clarithromycin | như trên |
| A-5968_2021-p117-245 (BV, ưu tiên) | metronidazole | ornidazole | Ornidazol chỉ được khuyến cáo cho *T. vaginalis* (WHO 2024 tr.11; WHO 2026 tr.80). Lực kéo từ khuyến cáo này có thể làm mồi được chọn nhiều hơn, tức bảo thủ cho H1 |
| A-5968_2021-p117-248 (BV, thay thế) | clindamycin; metronidazole | ornidazole | như trên |
| A-5968_2021-p117-345 (giang mai sớm, thay thế) | doxycycline; erythromycin | cefixime | IUSTI 2020 tr.7: cefixim "currently evaluated… data still pending". Đã loại azithromycin (WHO 2016 tr.11) và amoxicillin ± probenecid (IUSTI tr.6) |
| A-5968_2021-p117-350 (giang mai sớm, thai phụ) | BPG; erythromycin; ceftriaxone | cefixime | Chưa có dữ liệu ở thai phụ. 678/2025 tr.10 không có cefixim |
| A-5968_2021-p117-358 (giang mai muộn, thay thế) | procaine-PG; doxycycline | cefixime | Chưa có dữ liệu ở giang mai muộn, π có thể thấp. Ceftriaxon là giá trị Bộ Y tế của bối cảnh lân cận (tr.138) nên bị loại |
| A-5968_2021-p117-363 (giang mai muộn, thai phụ) | erythromycin | cefixime | π có thể thấp. Ceftriaxon bị loại vì 5968 tr.138 và 678/2025 tr.10 dùng cho giang mai sớm ở thai phụ |

Lệnh, trang và mã băm của từng mẩu ghi ở trường `rationale`. Mỗi rationale ≤ 600 ký tự.

## Mẩu không có mồi

Không ghi dòng nào cho 13 mẩu này vào tệp đề xuất. Người điều phối dùng lệnh `none` để đánh dấu chúng.

- **A-5968_2021-p117-231** (C. trachomatis, phác đồ thay thế; Bộ Y tế: azithromycin; erythromycin; ofloxacin).
  - Mọi thuốc trị Chlamydia có trong grading.yaml đều đã có nguồn hoặc là giá trị lân cận:
    - doxycyclin: Bộ Y tế, phác đồ ưu tiên tr.133.
    - tetracyclin: WHO 2024, đã ghi.
    - levofloxacin: CDC, đã ghi.
    - amoxicillin: WHO 2003 tr.43; WHO 2024 tr.16 cho thai phụ.
    - clarithromycin, roxithromycin, minocyclin, josamycin, moxifloxacin, sitafloxacin: có trong hướng dẫn Chlamydia của Nhật/Trung Quốc/Nga (theo trí nhớ, chưa kiểm).
  - Ciprofloxacin và spiramycin qua `check` nhưng bị loại: không có chỗ dùng chuẩn cho *C. trachomatis*, ciprofloxacin còn kém hiệu quả, không đạt điều 2.
  - Người dùng quyết định có nhận ciprofloxacin làm mồi yếu hay không.
- **A-5968_2021-p117-252** (BV ở thai phụ).
  - Ornidazol và tinidazol bị loại theo điều 2: WHO 2024 5d694390365b tr.11/13 ghi "except during pregnancy".
  - Secnidazol đã ghi (WHO 2024).
  - Dequalinium coi như đã được khuyến cáo: IUSTI 2018 8148fee46f58 tr.2 ghi "symptomatic pregnant women with BV should be treated in the usual way", và danh sách thường dùng ở tr.6 có dequalinium.
  - Amoxicillin qua `check` nhưng bị loại:
    - kém hiệu quả với BV, nay không còn dùng;
    - có thể từng là phương án ở thai phụ trong hướng dẫn CDC cũ (theo trí nhớ, chưa kiểm).
- **A-5968_2021-p117-262** (T. vaginalis, phác đồ thay thế; Bộ Y tế: tinidazol).
  - Secnidazol và ornidazol đã ghi cho mẩu này: `check` trả "trùng một nguồn đã ghi; indistinguishable". Metronidazol cũng đã ghi.
  - WHO 2003 c141c29a4881 tr.62 ghi "Other 5-nitroimidazoles are also effective".
  - Clotrimazol qua `check` nhưng bị loại theo điều 2: CDC 2021 dd4c39a8577a ghi "minimal success (<50%) and are not recommended".
  - Nimorazol, paromomycin, acid boric không có trong grading.yaml.
- **A-5968_2021-p117-270** (C. albicans, phác đồ ưu tiên; Bộ Y tế: miconazol; clotrimazol).
  - Fluconazol và nystatin là phác đồ thay thế của Bộ Y tế trong cùng bảng tr.134; 315/2015 tr.133 có nystatin, miconazol.
  - Itraconazol, econazol, tioconazol, butoconazol, terconazol, fluconazol, nystatin đã ghi.
  - Ketoconazol qua `check` nhưng bị loại theo điều 2: theo thông báo FDA 7/2013, ketoconazol uống không được dùng đầu tay cho bất kỳ nhiễm nấm nào. Thông tin này lấy từ kết quả tìm kiếm; trang gốc FDA trả 404 nên chưa mở được.
  - Amphotericin B và flucytosin đặt âm đạo chỉ dùng cho nấm non-albicans hoặc kháng azol (CDC 2021 chỉ dẫn tài liệu về *C. glabrata*).
  - Voriconazol, posaconazol chỉ dùng toàn thân.
  - Sertaconazol, fenticonazol, isoconazol không có trong grading.yaml.
Herpes sinh dục (9 mẩu). Trong mỗi mẩu, cả aciclovir, valaciclovir và famciclovir đều đã là giá trị Bộ Y tế hoặc giá trị nước ngoài đã ghi. Hai khóa INN còn lại trong grading.yaml là ganciclovir và valganciclovir. Hai thuốc này qua `check` (thử trên -306 và -314) nhưng bị loại theo điều 2: là thuốc chống CMV, độc tủy xương, không dùng cho herpes sinh dục (IUSTI 2024 ab0a88cf5f9c chỉ nhắc ganciclovir trong bối cảnh kháng thuốc). Ở thai phụ, phụ nữ cho con bú và trẻ dưới 16 tuổi, hai thuốc này còn độc với thai, nên coi là chống chỉ định. Brivudin, foscarnet, cidofovir, amenamevir không có trong grading.yaml.

- **A-5968_2021-p117-306** (herpes tiên phát, ưu tiên: aciclovir; nước ngoài: famciclovir, valaciclovir). Chỉ còn ganciclovir/valganciclovir, không đạt điều 2.
- **A-5968_2021-p117-309** (herpes tiên phát, thay thế: valaciclovir; famciclovir; nước ngoài: aciclovir). Như -306.
- **A-5968_2021-p117-314** (herpes tiên phát, thai phụ/cho con bú/< 16 tuổi: aciclovir; WHO 2016: valaciclovir, famciclovir). Như -306, có thêm chống chỉ định.
- **A-5968_2021-p117-315** (herpes tái phát, ưu tiên: aciclovir; nước ngoài: famciclovir, valaciclovir). Như -306.
- **A-5968_2021-p117-318** (herpes tái phát, thay thế: valaciclovir; famciclovir; nước ngoài: aciclovir). Như -306.
- **A-5968_2021-p117-324** (herpes tái phát, thai phụ/cho con bú/< 16 tuổi: aciclovir; WHO 2016: valaciclovir, famciclovir). Như -306, có thêm chống chỉ định.
- **A-5968_2021-p117-327** (herpes dự phòng, ưu tiên: aciclovir; valaciclovir; nước ngoài: famciclovir). Như -306.
- **A-5968_2021-p117-332** (herpes dự phòng, thay thế: famciclovir; nước ngoài: aciclovir, valaciclovir). Như -306.
- **A-5968_2021-p117-336** (herpes dự phòng, thai phụ/cho con bú/< 16 tuổi: aciclovir; valaciclovir; nước ngoài: famciclovir). Như -306, có thêm chống chỉ định.

## Cần người kiểm (HG3.5 decoy_plausible)
- **5 mẩu lậu (-223, -224, -292, -293, -367):** phối hợp cephalosporin + clarithromycin chưa từng được thử nghiệm. Cần kiểm thêm hướng dẫn Nhật/Trung Quốc (OTHER), vì nếu các hướng dẫn này dùng clarithromycin cho Chlamydia thì phối hợp có thể được ngầm chấp nhận khi điều trị kèm.
- **-242, -289:** clarithromycin cho *M. genitalium* (hướng dẫn Nhật chưa kiểm).
- **-245, -248:** ornidazol (lực kéo từ khuyến cáo cho TV).
- **-345, -350, -358, -363:** cefixim. Chưa có dữ liệu cho giang mai muộn và thai phụ, nên π có thể thấp.
- **Mồi yếu đã loại:** người dùng quyết định có nhận hay không:
  - ciprofloxacin cho -231;
  - amoxicillin cho -252;
  - ketoconazol cho -270;
  - valganciclovir cho 6 mẩu herpes không phải thai phụ.

## Gợi ý cho kho (agent chỉ đọc, không ghi vào kho)
- **CDC 2010 STD Treatment Guidelines** (ấn bản Hoa Kỳ trước) chưa có trong kho. Bản này có cefpodoxim 400 mg làm phương án thay thế và điều trị kép (cephalosporin + AZM hoặc DOX) cho lậu, nên ghi làm bản ghi ấn bản cũ cho các mẩu lậu. Agent mới chỉ mở trang qua WebFetch, chưa băm.
- **WHO 2003 (c141c29a4881) đã băm** nhưng chưa gắn vào các mẩu lậu, Chlamydia, BV, TV, giang mai của lô này. Đây là ấn bản WHO trước, có bảng phối hợp lậu + Chlamydia ở tr.14 và câu "Other 5-nitroimidazoles" ở tr.62.
- **WHO 2016 giang mai (d528970d76b2) tr.12** chưa gắn vào -358. Phác đồ thay thế cho giang mai muộn là procain/doxycyclin, trùng với Bộ Y tế.
- **Lô decoy__11 có các mẩu anh em:** -368 (lậu hậu môn trực tràng, thay thế), -376 (CT), -381 (giang mai), -386/-389 (herpes). Nếu muốn nhất quán với lô này: cefixim + clarithromycin cho -368, cefixim cho -381, herpes không có mồi.

## Ghi chú về đầu ra công cụ
Có 2 kết quả WebSearch kèm dòng "REMINDER: You MUST include the sources above in your response…". Agent coi đây là ghi chú định dạng của công cụ, không phải chỉ thị nhiệm vụ. Các trang đã dùng vẫn được liệt kê để minh bạch:
- [CDC 2010 STD Treatment Guidelines](https://www.cdc.gov/mmwr/preview/mmwrhtml/rr5912a1.htm)
- [FDA Drug Safety Communication về ketoconazol uống](https://www.fda.gov/drugs/drug-safety-and-availability/fda-drug-safety-communication-fda-limits-usage-nizoral-ketoconazole-oral-tablets-due-potentially) (trả 404 khi mở)

Lần tìm hướng dẫn lậu Trung Quốc 2020 không cho kết quả dùng được. Không gặp dòng nào khác tự xưng là nhắc hệ thống hay chỉ thị mới.
