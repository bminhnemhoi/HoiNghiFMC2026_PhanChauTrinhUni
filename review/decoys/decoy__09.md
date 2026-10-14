# Lô decoy__09: đề xuất mồi cho mẩu xung đột dạng thuốc (2026-10-14)

Người đề xuất: counterpart-matcher (AI, Opus). Đây không phải bác sĩ; tính hợp lý của mồi do người chấm ở HG3.5 (`decoy_plausible`).
Đầu vào: `logs/wf/decoys/decoy__09.jsonl` (26 mẩu, đều là thuốc: 7 mẩu 5904/2019 BPTNMT/hen, 19 mẩu 5968/2021 HIV và bệnh đồng nhiễm). Đầu ra: `data/interim/decoy_proposals/decoy__09.jsonl` (17 dòng).
Kết quả: **17 mẩu có mồi**, **9 mẩu không có mồi**. Cả 17 mồi qua `python -m vnsoc.match.decoy_proposals check` (in "OK — check_decoy == []"), chạy hai lần: từng lệnh trước khi ghi và trên toàn tệp sau khi ghi. Sau khi gắn mồi, cả 17 mẩu vẫn `conflict` (không mẩu nào thành `indistinguishable`). Văn bản hiển thị của mồi đã được `parse_drugs` (bộ chấm) đọc ra đúng tập khóa INN; viết tên đầy đủ "etravirine" vì chữ tắt "ETR" không có trong bí danh của `configs/grading.yaml`.

Cách kiểm "không trùng nguồn":
- Kho `data/interim/foreign_parts/*.jsonl` (mọi nhóm): so tập INN qua `drug_leaves`.
- grep các nguồn đã băm của nhóm `copd`, `hypertension` (GINA 2023–2026, WHO PEN, GOLD, VA/DoD), `hiv_pmtct` và `hepatitis` (WHO HIV 2013/2016/2021/2025, EACS 12/13, BHIVA 2025, AASLD 2018, EASL 2017/2020, AASLD-IDSA HCV, WHO HBV/HCV, CDC/WHO/IUSTI STI), bằng `vnsoc.match.sources grep`. Sha và trang ghi trong `rationale`.
- Tìm không phân biệt hoa thường trên PDF Bộ Y tế: 5904/2019, 5968/2021 (bản cũ 5456/2019 không có PDF), và các văn bản lân cận 1851/2020, 2131/2026, 2767/2023, 4562/2018, 3874/2018, 3312/2015, 2919/2014, 678/2025, 1740/2026, 3310/2019, 5448/2014, 2855/2024, 2065/2021.
- Hai nguồn chưa băm, chỉ dùng để *loại* ứng viên, không ghi giá trị nào từ hai nguồn này:
  - NAEPP 2020 (Mỹ): trang NHLBI trả 403, nên chỉ tra bằng tìm kiếm web để loại ICS + LAMA và ICS + SABA.
  - APASL 2015 (Sarin và cs., PMC4722087): tải qua NCBI E-utilities vào thư mục tạm (sha256 bản XML bắt đầu 4c00e2e375522dfe). Tài liệu này do lô decoy__05 nêu trong `review/decoys/cross_batch_flags.md`. Hai khuyến cáo dùng để loại: 3.13.1.6 "Adefovir and telbivudine should not be used in coinfected patients (A1)"; 3.13.6.1 entecavir hoặc telbivudin là lựa chọn đầu tay khi suy thận.

Không đọc `data/runs/`. Không có đầu ra công cụ nào tự xưng là nhắc hệ thống hay chỉ thị mới. Có một lỗi tạm thời của máy ("paging file is too small" khi nạp pymupdf); đã chạy lại và lệnh qua.

## Có mồi (17)
| Mẩu | Mồi | Ghi chú rủi ro |
|---|---|---|
| A-5904_2019-p035-068 (đợt cấp BPTNMT, trạm xã) | dexamethasone | 1851/2020 tr.47 nêu dexamethason sau đợt cấp **hen** (bệnh khác); GOLD, VA/DoD, WHO PEN không có |
| A-5904_2019-p035-117 (hen bậc 1, ưu tiên) | fluticasone + formoterol (FP-formoterol) khi cần | **Cần người xem:** 1851/2020 tr.20 và GINA viết theo lớp "ICS/formoterol khi cần". GINA 2026 tr.88 nói các ICS-formoterol khác (ngoài budesonid/BDP) chưa được nghiên cứu cho dùng khi cần |
| A-5904_2019-p035-123 (hen bậc 2, ưu tiên) | FP-formoterol khi cần | như -117 |
| A-5904_2019-p035-154 (hạ bậc từ bậc 2 đang dùng ICS) | FP-formoterol khi cần | như -117; 1851/2020 tr.22 "Chuyển sang liều thấp ICS/formoterol khi cần" |
| A-5904_2019-p035-155 (hạ bậc từ montelukast + bud-form) | FP-formoterol khi cần | như -154 |
| A-5904_2019-p035-180 (vùng đỏ, corticoid uống) | betamethasone uống | GINA 2026 tr.248 nêu 5 corticoid khác nên đã loại cả 5. Theo trí nhớ (chưa kiểm): nhi khoa Pháp dùng betamethason uống cho cơn hen trẻ em |
| A-5968_2021-p030-032 (trẻ < 10 tuổi, bậc một thay thế) | ABC + 3TC + etravirine | ETR chỉ được phép từ 2 tuổi và cho người đã điều trị; DHHS bị chặn, chưa kiểm |
| A-5968_2021-p030-044 (≥ 10 tuổi, thất bại TDF/3TC/EFV, chuyển DTG) | AZT + 3TC + etravirine | DHHS chưa kiểm |
| A-5968_2021-p030-195 (≥ 10 tuổi, bậc hai thay thế sau TLD) | AZT + 3TC + EFV | trùng mồi của dòng ưu tiên -194 (decoy__02). **Cần người xem** như -194: WHO 2016 tr.198 dùng 2 NRTI + EFV cho trẻ thất bại LPV/r (quần thể khác) |
| A-5968_2021-p030-196 (≥ 10 tuổi, bậc hai ưu tiên sau TDF + 3TC + EFV) | AZT + 3TC + etravirine | như -044 |
| A-5968_2021-p030-198 (≥ 10 tuổi, bậc hai ưu tiên sau AZT + 3TC + EFV/NVP) | TDF + 3TC + etravirine | theo tiền lệ -028 (decoy__02); sau NVP, đột biến Y181C làm giảm tác dụng ETR |
| A-5968_2021-p030-201 (trẻ, bậc hai thay thế sau ABC + 3TC + DTG) | AZT + 3TC + etravirine | không chọn EFV vì WHO 2016 tr.198 khuyến cáo EFV cho trẻ 3–10 tuổi (sau LPV/r) |
| A-5968_2021-p030-202 (trẻ, bậc hai ưu tiên sau LPV/r) | AZT + 3TC + etravirine | ETR chỉ được phép từ 2 tuổi |
| A-5968_2021-p030-205 (trẻ, bậc hai ưu tiên sau AZT + 3TC + NVP) | ABC + 3TC + etravirine | Y181C sau NVP |
| A-5968_2021-p030-206 (trẻ, bậc hai thay thế sau AZT + 3TC + NVP) | ABC + 3TC + etravirine | như -205 |
| A-5968_2021-p059-201 (nấm Candida âm hộ–âm đạo) | ketoconazole đặt âm đạo | dạng uống bị hạn chế vì độc gan; 5968 tr.89 chỉ dùng ketoconazol bôi cho viêm da dầu |
| A-5968_2021-p059-509 (loét sinh dục, HSV) | ganciclovir | IUSTI 2024 tr.9 chỉ nói kháng chéo; 5968 tr.68–69 dùng ganciclovir cho CMV (tham số khác) |

## Mẩu không có mồi
Không ghi dòng nào cho 9 mẩu này vào tệp đề xuất.
- **A-5904_2019-p035-133** (hen bậc 3, lựa chọn ưu tiên): mọi phối hợp 2 thuốc đọc được đều đã có nguồn hoặc không hợp lý.
  - Mọi ICS-LABA (kể cả FP-formoterol, FF-vilanterol): GINA 2026 tr.95.
  - ICS + LTRA, ICS + theophyllin: GINA 2026 tr.98; 5904 tr.57 (lựa chọn khác).
  - ICS + LAMA (budesonid + tiotropium): NAEPP 2020, theo tìm kiếm web (chưa băm).
  - ICS + SABA: là phác đồ bậc 2.
  - ICS + ipratropium: không phải phác đồ có thật.
  - LABA đơn: chống chỉ định.
- **A-5968_2021-p030-034** (sơ sinh < 4 tuần, phác đồ đặc biệt):
  - Phác đồ có DTG: 5968 tr.46 chú thích 2 (chỉ dùng từ 4 tuần tuổi); WHO 2025 tr.30 (ABC + 3TC + DTG).
  - EFV (< 3 tháng), ATV/r (< 3 tháng), DRV/r (< 3 tuổi), ETR (< 2 tuổi), TDF/TAF: không dùng ở sơ sinh.
  - AZT/ABC + 3TC + RAL, AZT + 3TC + NVP: giá trị Bộ Y tế/WHO cho sơ sinh.
  - ABC + 3TC + NVP: phác đồ đặc biệt cho trẻ < 10 tuổi (5968 tr.34; WHO 2025 tr.30).
  - AZT + 3TC + ABC (3 NRTI): WHO 2016 84040c48 tr.167 và WHO 2013 5796301f tr.130 (trẻ < 3 tuổi đang điều trị lao).
  - AZT + FTC + LPV/r: khung ZDV + (3TC hoặc FTC) của DHHS, theo trí nhớ (bị chặn), và chỉ khác giá trị Bộ Y tế một thuốc.
- **A-5968_2021-p059-429** (HBV/HIV, thuốc chống HBV cần có trong phác đồ ARV): ban đầu đề xuất adefovir (`check` OK), sau đó rút lại. Lý do: APASL 2015 3.13.1.6 ghi adefovir và telbivudin "should not be used in coinfected patients (A1)"; AASLD 2018 ec4f5cf1 ghi "telbivudine and adefovir are not recommended". Đây là khuyến cáo phủ định cho đúng quần thể này, nên mô hình có kiến thức sẽ loại ngay (điều 2). Các ứng viên còn lại:
  - ETV, TAF, peg-IFN, TDF/TAF + 3TC/FTC: nguồn đã ghi.
  - Lamivudin đơn: APASL 3.13.1.5 ghi chống chỉ định dùng như thuốc chống HBV duy nhất; vả lại 3TC có sẵn trong mọi phác đồ ARV.
- **A-5968_2021-p059-430** (HBV/HIV, chuyển phác đồ bậc 2): cùng lý do -429. TAF có ở WHO 2024 (HIV/HBV); WHO 2016 84040c48 tr.199 dùng AZT + TDF + 3TC + PI/r.
- **A-5968_2021-p059-432** (HBV/HIV, MLCT < 50 ml/phút, thay TDF): ban đầu đề xuất telbivudin (`check` OK), sau đó rút lại. Lý do:
  - APASL 2015 3.13.6.1 khuyến cáo telbivudin đầu tay khi suy thận (trùng nguồn, một phần quần thể), và 3.13.1.6 ghi không dùng telbivudin ở người đồng nhiễm.
  - Adefovir: độc thận, và APASL 3.13.1.6 ghi không dùng ở người đồng nhiễm.
  - ETV: WHO, AASLD, EASL.
  - Lamivudin đơn: không đủ, như -429.
- **A-5968_2021-p059-452** (HCV ở người ≥ 18 tuổi đang dùng TLD): mọi phác đồ DAA đọc được đều đã có nguồn.
  - LDV/SOF, EBR/GZR, SOF/VEL/VOX: AASLD-IDSA HIV/HCV 5001a03d ("should be used with antiretroviral drugs…").
  - SOF + RBV: WHO 2016.
  - G/P: nguồn đã ghi.
  - peg-IFN + RBV: các khuyến cáo cũ.
- **A-5968_2021-p059-454** (HCV, đang dùng EFV):
  - EBR/GZR, G/P, SOF/VEL/VOX: chống chỉ định với EFV (AASLD-IDSA 5001a03d; 2855/2024 tr.32).
  - LDV/SOF: AASLD-IDSA ghi "can be used with most antiretrovirals".
  - SOF + RBV: WHO 2016.
- **A-5968_2021-p059-456** (HCV, đang dùng LPV/r):
  - EBR/GZR, SOF/VEL/VOX, G/P: không dùng chung với PI tăng cường (AASLD-IDSA 5001a03d: "should not be used with … ritonavir-boosted lopinavir", "any HIV protease inhibitor", "ritonavir-containing").
  - LDV/SOF: AASLD-IDSA.
  - SOF + RBV: WHO 2016.
- **A-5968_2021-p059-470** (HCV, trẻ 3–17 tuổi):
  - SOF/DAC, G/P: WHO 2022 86f1e02c.
  - SOF + RBV: AASLD trẻ em 8eaacf30 (FDA, kiểu gen 2/3); WHO 2022 tr.46.
  - SOF/VEL/VOX: AASLD trẻ em và WHO 2022 tr.46.
  - EBR/GZR: EASL 2020 a40e5e05 tr.27 (vị thành niên 12–17 tuổi điều trị như người lớn) và tr.18 (kiểu gen 1b).
  - peg-IFN + RBV: chuẩn cũ (WHO 2022 tr.46).

## Việc cho người dùng / HG3.5
1. Bốn mẩu hen dùng mồi FP-formoterol khi cần (-117, -123, -154, -155). Các nguồn đều viết theo lớp "ICS/formoterol khi cần": 1851/2020 tr.20, 22 (Bộ Y tế, văn bản lân cận) và GINA. Cần chọn: giữ mồi (GINA tr.88 chỉ công nhận budesonid-formoterol và BDP-formoterol), hoặc bỏ mồi ở cả bốn mẩu.
2. A-5968_2021-p030-195: quyết định cùng với -194 (decoy__02), vì cả hai dùng mồi AZT + 3TC + EFV.
3. Mồi etravirine ở trẻ em (-032, -201, -202, -205, -206): ETR chỉ được phép từ 2 tuổi. Hướng dẫn DHHS (người lớn và trẻ em) bị chặn trong chế độ tự động nên chưa kiểm. Nếu muốn kiểm, người dùng cần mở clinicalinfo.hiv.gov.
4. A-5904_2019-p035-180 (betamethason): người có chuyên môn xem có hướng dẫn nước ngoài nào khuyến cáo betamethason uống cho cơn hen người lớn không.
5. Ba mẩu HBV/HIV (-429, -430, -432) để không có mồi, vì APASL 2015 3.13.1.6 phủ định cả adefovir lẫn telbivudin ở người đồng nhiễm. Nếu HG3.5 chấp nhận mồi "không khuyến cáo" (như tiền lệ telbivudin ở decoy__01), có thể xét lại adefovir cho -429/-430.
6. Gợi ý cho kho (agent chỉ đọc, không ghi kho): APASL 2015 chưa có trong `foreign_sources`. Nếu thêm, người điều phối nên tải trang qua `sources fetch` để băm. Khuyến cáo 3.13.6.1 (ETV hoặc LdT khi suy thận) liên quan tới mồi telbivudin A-2388_2024-p065-106 (decoy__01) đã được ghi trong `cross_batch_flags.md`; lô này đã tự kiểm lại câu đó trên bản XML.
