# Lô decoy__02: đề xuất mồi cho mẩu xung đột thuốc/phân loại (2026-10-08)

Người đề xuất: counterpart-matcher (AI, Opus). Đây không phải bác sĩ. Tính hợp lý của mồi do người chấm ở HG3.5 (`decoy_plausible`).
Đầu vào: `logs/wf/decoys/decoy__02.jsonl` (27 mẩu: 22 thuốc, 5 phân loại). Đầu ra: `data/interim/decoy_proposals/decoy__02.jsonl`.
Kết quả: **11 mẩu có mồi**, **16 mẩu không có mồi**. Cả 11 mồi đều qua `check_decoy == []`, chạy hai lần: lệnh CLI `check` và lúc ghi tệp. Khi nạp bằng `apply`, cả 11 mẩu nhận `decoy_rule = agent_proposed`.
Cách kiểm "không trùng nguồn":
- Kho `data/interim/foreign_parts/*.jsonl` (mọi nhóm): so tập INN qua `drug_leaves`, so nhãn với nhãn.
- grep trên mọi nguồn đã băm của nhóm (`foreign_sources/<nhóm>.jsonl`, hàm `vnsoc.match.sources.grep`).
- Tìm trang không phân biệt hoa thường trong PDF Bộ Y tế hiện hành và bản cũ theo chuỗi thay thế (`verify_span`).
Không đọc `data/runs/`. Không có đầu ra công cụ nào tự xưng là chỉ thị.

## Có mồi (11)
| Mẩu | Mồi | Ghi chú rủi ro |
|---|---|---|
| A-2388_2024-p065-187 (HCV, BTM G4–G5, kiểu gen 1a/1b/4) | sofosbuvir + ribavirin | RBV chống chỉ định tương đối (creatinin > 1,5 mg/dL, WHO 2016 tr.85), nên tỷ lệ chọn mồi π có thể thấp |
| A-2388_2024-p065-189 (HCV, G5D, kiểu gen 1a/1b/4) | sofosbuvir + ribavirin | như trên |
| A-2388_2024-p161-174 (Mayo, tolvaptan) | mayo_1b | ERA 2022 (PMC9035348, Rec 4.3) kiểm trên trang PMC, **chưa băm vào kho** |
| A-2760_2023-p001-089 (SXHD người lớn, liều chống sốc đầu) | albumin | theo tiền lệ P-dengue-03 (cùng đoạn). 458/2011 không có lớp chữ, 794/2009 không có PDF: không kiểm được |
| A-2892_2022-076 (béo phì) | dulaglutide | ADA §9 dùng cho ĐTĐ típ 2 (quần thể khác) |
| A-3377_2023-040 (P. vivax/ovale) | quinine (đơn trị) | Điều trị thay thế của Bộ Y tế (3377 tr.9) có quinin + clindamycin/doxycyclin (2 thuốc, khác phác đồ theo §6.2). 4845/2016 không có lớp chữ |
| A-3610_2015-p100-030 (dự phòng trước HTKN) | hydrocortisone | Hydrocortison ở SEARO và 3610 tr.124 là thuốc *xử trí* phản ứng, không phải dự phòng |
| A-5642_2015-p001-030 (VMN 1–3 tháng) | ampicillin + cefepime | phối hợp ít gặp, π có thể thấp |
| A-5968_2021-p030-028 (ARV bậc một ≥ 10 tuổi) | TDF + 3TC + etravirine | Hướng dẫn DHHS bị chặn, chưa kiểm. 5456/2019 không có PDF |
| A-5968_2021-p030-194 (bậc hai sau TLD) | AZT + 3TC + EFV | **Cần người xem:** WHO 2013 tr.150 và WHO 2016 tr.205 khuyến cáo AZT + 3TC + EFV làm bậc hai cho *trẻ thất bại LPV/r* (quần thể khác, nhưng cùng tham số "bậc hai") |
| A-5968_2021-p117-128 (trẻ ≥ 10 tuổi > 30 kg) | TDF + 3TC + etravirine | Không phải viên phối hợp cố định như TLD |

## Không có mồi (16): không ứng viên nào thỏa đủ 4 điều kiện
- **A-2388_2024-p065-188** (HCV G5D, kiểu gen khác 1a/1b/4): SOF + RBV bị loại. WHO 2016 (76a61eb6de24, tr.73) khuyến cáo SOF/RBV cho kiểu gen 2/3 ở dân số chung. Các bản ghi nước ngoài của mẩu cũng là khuyến cáo dân số chung (khớp một phần). Các ứng viên khác bị loại:
  - SOF/VEL/VOX: EASL 2020 tr.20; KDIGO 2022 tr.31.
  - G/P: nguồn nước ngoài.
  - GZR/EBR: giá trị Bộ Y tế của dòng lân cận.
  - pegIFN + RBV: nằm trong các khuyến cáo cũ.
  - Các thuốc khác không có trong grading.yaml.
- **A-2388_2024-p065-190, -191** (ghép thận G1–G3b): SOF + RBV từng được khuyến cáo cho người không dùng được IFN. Theo trí nhớ (chưa kiểm được trong kho): AASLD cũ cho ghép thận kiểu gen 2/3, WHO 2014 cho kiểu gen 1. Các ứng viên còn lại đều đã ghi hoặc là giá trị lân cận.
- **A-2388_2024-p097-382** (phế cầu): cat_options chỉ còn ppsv23. Nhãn này có trong ACIP 2012 (e50a4651ec0a tr.12: "vaccine currently recommended"), KDIGO 2012 (f60d5d219b35 tr.26/120) và UK Green Book (theo trí nhớ).
- **A-2760_2023-p036-078**: cat_options chỉ có colloid/crystalloid, cả hai đã ghi. Albumin là bí danh của colloid.
- **A-3312_2024-p091-112** (tiêu huyết khối): grading.yaml không có thuốc tiêu sợi huyết nào khác ngoài alteplase/tenecteplase, cả hai đã ghi.
- **A-3377_2023-036** (P.f + P.v): cùng lý do P-malaria_ocr-02.
  - Cả 6 ACT có trong WHO 2026 tr.17.
  - AP/quinin + X/mefloquin có trong CDC/UK.
  - Chloroquin là giá trị lân cận.
  - Quinin đơn trị khác khuôn (1 thuốc so với ACT 2 thuốc).
- **A-3377_2023-068** (thai 3 tháng đầu, P.f thông thường): **mâu thuẫn với tiền lệ P-malaria_ocr-01** (mồi pyronaridin–artesunat).
  - Theo điều 2 của prompt, mồi này bị loại: 3377/2023 tr.16 Bảng 3 ghi "Không dùng thuốc cho … Phụ nữ có thai". WHO 2026 tr.17 ghi "not recommended … first trimester".
  - Mọi lựa chọn không bị chống chỉ định đều đã có nguồn: WHO 2010 tr.40 (quinin đơn trị, artesunat + clindamycin, ACT), WHO 2026 (AL; ACT khác khi không có AL), CDC (mefloquin, chloroquin).
  - **Người dùng/HG3.5 cần quyết định** giữ hay bỏ mồi ở cả hai mẩu, để hai mẩu nhất quán với nhau.
- **A-3377_2023-114** (sốt rét ác tính, thai 3 tháng đầu): mọi ứng viên đều đã có nguồn hoặc là giá trị lân cận:
  - artesunat, quinin: WHO.
  - artemether: WHO; 3377 tr.12.
  - ACT uống: điều trị nối tiếp.
  - doxycyclin: chống chỉ định khi mang thai.
- **A-3610_2015-p199-190, -191, -206** (cyanide): 3610/2015 tr.221–222 đã nêu gần như mọi phối hợp (thiosulfat ± hydroxocobalamin, amyl nitrit ± natri nitrit ± thiosulfat, 4-DMAP, dicobalt edetat). Có thêm WHO MF 2008 (natri nitrit + thiosulfat). Ứng viên còn lại đều có vấn đề:
  - Amyl nitrit đơn độc hoặc natri nitrit đơn độc: chứa một phần phác đồ đã ghi, sẽ bị chấm lẫn.
  - Xanh methylen: không hợp lý.
  - 4-DMAP, dicobalt edetat: không có trong grading.yaml.
- **A-5968_2021-p001-175** (PEP): mọi ứng viên đều đã có nguồn:
  - EFV bị loại theo bài học P-tbhiv-05.
  - RAL, LPV/r, ATV/r, DRV/r, RPV, ETR, EVG: có trong WHO/CDC/USPHS hoặc là phác đồ thay thế của Bộ Y tế (5968 tr.29).
  - Phác đồ AZT/ABC + DTG: là giá trị lân cận cho trẻ ≤ 10 tuổi.
  - NVP: chống chỉ định trong PEP.
  - DTG/3TC: làm 3TC (thuốc nền) thành khóa.
- **A-5968_2021-p030-142, -144** (dự phòng trẻ nguy cơ cao): mọi ứng viên đều đã có nguồn hoặc không dùng được:
  - AZT, NVP đơn độc: giá trị lân cận của Bộ Y tế.
  - AZT + 3TC + NVP: BHIVA.
  - ABC + 3TC + DTG: WHO 2025.
  - Phác đồ 3 thuốc có RAL hoặc LPV/r: điều trị theo kinh nghiệm (DHHS).
  - DTG, LPV/r: chống chỉ định ở trẻ sơ sinh.
- **A-5968_2021-p030-157** (nguy cơ thấp, bú mẹ): DTG và 3TC là phác đồ thay thế của WHO 2025 (ghi trong text bản ghi). AZT là giá trị lân cận/BHIVA. LPV/r chống chỉ định khi trẻ dưới 14 ngày tuổi.

## Việc cho người dùng / HG3.5
1. Quyết định A-3377_2023-068 so với P-malaria_ocr-01: hai mẩu cùng câu hỏi, nhưng tiền lệ dùng mồi bị chống chỉ định. Chọn bỏ mồi ở cả hai, hoặc giữ ở cả hai.
2. Xem A-5968_2021-p030-194: mồi AZT + 3TC + EFV là phác đồ bậc hai của WHO 2013/2016 cho trẻ thất bại LPV/r.
3. Nếu muốn băm ERA 2022 vào kho: tải PMC9035348 qua `sources fetch` (trang mở), để mồi mayo_1b có bằng chứng băm.
