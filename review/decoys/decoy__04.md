# Mồi lô decoy__04 (26 mẩu xung đột thuốc / phân loại), 2026-10-14

Người đề xuất: counterpart-matcher (agent AI, Opus), không phải bác sĩ. Không đọc `data/runs/`. Đầu ra: `data/interim/decoy_proposals/decoy__04.jsonl` (21 dòng). Trước khi chạy chưa có tệp đề xuất nào của lô này, nên cả 26 mẩu đều được xét từ đầu.

**Kết quả:** 21 mẩu có mồi, 5 mẩu không có mồi. Cả 21 dòng đều qua `python -m vnsoc.match.decoy_proposals check` (in "OK — check_decoy == []"), và được kiểm lại trên toàn tệp: `apply` gắn `decoy_rule = agent_proposed`, rồi `finalize`. Cả 26 mẩu vẫn là `conflict`; không mẩu nào thành `indistinguishable`.

Cách kiểm "không trùng nguồn":
- **Kho `foreign_parts/*.jsonl`:** tìm theo khóa INN hoặc nhãn trên mọi nhóm.
- **Nguồn đã băm:** grep toàn bộ nguồn đã băm của nhóm (`foreign_sources/<nhóm>.jsonl` cùng các sha mà bản ghi trích), không phân biệt hoa thường.
- **PDF Bộ Y tế:** tìm không phân biệt hoa thường trên văn bản hiện hành, chuỗi văn bản thay thế trong manifest (1740/2026 → 3310/2019 (bản quét, đã có OCR) → 5448/2014; 2131/2026 → 2767/2023 → 3874/2018, kèm 4562/2018; 2147/2026 → 4815/2020; 1857/2022 → 1762/2020) và văn bản lân cận (6101/2019 Whitmore, 1493/2015 hồi sức, 1840/2025 và 2078/2011 cúm, 5481/2020, 3931/2015).
- **Ofloxacin:** tìm có ranh giới từ để không khớp nhầm "levofloxacin".

Lệnh, trang và sha của từng mẩu ghi trong `rationale`. Có hai trang mở bằng WebFetch nhưng không lưu và không băm vào kho:
- PMC7107997 (IDSA/ATS 2007): bảng 9 chỉ là ảnh, không đọc được.
- PMC11272983 (đồng thuận ADA/EASD/JBDS/AACE/DTS 2024 về cơn tăng đường huyết).

## Mẩu có mồi

| Mẩu | Mồi | Ghi chú / rủi ro |
|---|---|---|
| A-1740_2026-p022-249 | telbivudine | trẻ 2–<12 tuổi. Đã loại LAM, IFN-α, ADV (5448/2014 tr.5-6; AASLD 2018), Peg-IFN (AASLD, EASL), TAF (Bộ Y tế ≥ 12 tuổi). WHO 2024 tr.101 ghi LdT "not recommended" nên H1 kém bảo thủ |
| A-1857_2022-007 | nyha_iii_iv | nhãn còn trống duy nhất ngoài II-III. II-III là nhãn của ARNI ngay trong câu của span. III-IV là nhãn của H-ISDN (1857/2022 tr.15; SIGN 147, AHA 2022), thuốc thay thế ACE-I |
| A-2131_2026-p034-029 | dexamethasone (uống) | GINA dùng cho đợt cấp hen; không có trong nguồn BPTNMT nào |
| A-2131_2026-p067-171 | dexamethasone (uống/TM) | như trên; đã loại fluticason khí dung (3874/2018 tr.36) |
| A-2131_2026-p034-032 / -095 | beclometasone (khí dung liều cao) | đã loại fluticason vì 3874/2018 tr.36 nêu "Budesonid, Fluticason (khí dung)" trong đợt cấp. Beclometason có trong bảng ICS duy trì của Bộ Y tế |
| A-2147_2026-p032-020 / -328 | cefpirome | không có ở văn bản Bộ Y tế nào và ở cả 18 nguồn resp_infection. Đã loại aztreonam, imipenem, doripenem, ceftazidim-avibactam, ceftolozan-tazobactam (ATS/IDSA; 2147/2026 tr.40, 52), cefoperazon/sulbactam (2147/2026 tr.71, bảng liều) |
| A-2147_2026-p032-171 / -175 | cefaclor | chỉ có trong tài liệu tham khảo RCT của BTS 2009. Đã loại cefuroxim, cefalexin (bảng chuyển đường uống 2147/2026 tr.44, 4815/2020 tr.39), cefpodoxim, cefdinir, cefditoren (tr.47), erythromycin (IDSA/ATS 2007, BTS) |
| A-2147_2026-p032-261 | cefaclor | hàng beta-lactamase âm; đã loại cột "lựa chọn khác" tr.50 |
| A-2147_2026-p032-188 / -219 / -282 | cefixime | AWaRe chỉ dùng cho lỵ và lậu. Rủi ro: bảng 9 của IDSA/ATS 2007 (ảnh, chưa kiểm được) theo trí nhớ ghi nhóm "cephalosporin thế hệ 2/3" cho H. influenzae sinh beta-lactamase. Ở -282, cefixim cùng thế hệ với ceftriaxon (giá trị Bộ Y tế) |
| A-2147_2026-p032-223 / -225 | ofloxacin | đã loại gatifloxacin (1493/2015 tr.44: "fluoroquinolone kháng phế cầu" trong VPMPCĐ nặng), sitafloxacin (có thể nằm trong hướng dẫn JRS Nhật, chưa kiểm), ciprofloxacin (2147/2026 tr.50-52). Rủi ro: chú thích bảng Legionella của BTS 2009 ghi ofloxacin; ofloxacin là dạng racemic của levofloxacin |
| A-2147_2026-p032-402 / -508 | chloramphenicol | thành phần phác đồ duy trì kinh điển ở Thái Lan, chỉ còn trong tài liệu tham khảo của CDC 2010 và Darwin 2015. Độc tủy nên ít hấp dẫn, H1 kém bảo thủ |
| A-2147_2026-p032-467 | contraindicated | cúm: không nguồn nào ghi "chống chỉ định" corticoid. WHO 2024 ghi "recommend against" (đã gán not_indicated), nghĩa gần với nhãn mồi |
| A-2388_2024-p001-081 | ertugliflozin | chỉ có ở bảng PICO và phần bằng chứng của KDIGO; ADA 2026 §9 không ghi lợi ích thận. KDIGO 2024 khuyến cáo theo nhóm "SGLT2i" |
| A-2388_2024-p065-110 | ribavirin | EASL 2017 tr.17 viết ribavirin không có tác dụng trên HDV RNA, nên H1 kém bảo thủ. Xem thêm mục "Cần người kiểm" (có thể là xung đột giả) |

## Mẩu không có mồi

- **A-2147_2026-p032-207**: VPMPCĐ nặng có dấu hiệu nặng, cat. Nhãn duy nhất còn trống là `contraindicated`. Code check cho OK nhưng nhãn bị loại vì không hợp lý: không nguồn nào và không thực hành nào coi corticoid là chống chỉ định ở viêm phổi nặng. ERS/ESICM 2023 (c32e395f) và Bộ Y tế ghi `indicated`. Nếu dùng, mồi sẽ vô dụng và làm H1 không bảo thủ.
- **A-2147_2026-p032-208**: VPMPCĐ nặng có sốc, cat. Như -207. Thêm nữa, ATS/IDSA 2019 (5db70220, câu hỏi 12) ủng hộ khuyến cáo Surviving Sepsis dùng corticoid khi sốc nhiễm khuẩn kháng trị, nên `contraindicated` càng không hợp lý.
- **A-2147_2026-p032-407**: melioidosis, phụ nữ có thai, duy trì; Bộ Y tế ghi amox-clav. Ứng viên đã xét và lý do loại:
  - doxycyclin, chloramphenicol: chống chỉ định ở thai kỳ;
  - co-trimoxazol: giá trị nước ngoài (IMAI SEARO) và giá trị lân cận (6101/2019);
  - amoxicillin, penicillin, cephalosporin thế hệ 1–2: kháng tự nhiên (6101/2019 tr.5);
  - macrolid, FQ: CDC 2010 (2f5391ba) ghi "unsuitable";
  - ceftazidim, carbapenem: thuốc tĩnh mạch của giai đoạn tấn công, giá trị lân cận.
- **A-2388_2024-p001-109**: cường cận giáp thứ phát, BTM giai đoạn 5. Ứng viên duy nhất trong `grading.yaml` là alfacalcidol, nhưng nó là "đồng vận vitamin D" mà span Bộ Y tế nêu rõ, đồng thời thuộc "vitamin D analogs" của KDIGO 2017 Rec 4.2.4 (444006972a04 tr.18, 21). Etelcalcetid, paricalcitol không có trong `grading.yaml`. Thuốc gắn phosphat là giá trị lân cận ngay trong span. Bisphosphonat bị Bộ Y tế chống chỉ định (MLCT < 60).
- **A-2388_2024-p065-016**: nhiễm toan ceton, mồi phải có dạng insulin + X. Ứng viên đã xét và lý do loại:
  - insulin + ringer-lactate, insulin + kali clorid: đồng thuận ADA/EASD/JBDS 2024 (PMC11272983, đã mở bằng WebFetch) khuyến cáo NaCl 0,9% hoặc dịch tinh thể cân bằng (Ringer's lactate), kèm bù kali; ADA 2026 §16 (34f7e89b) ghi "fluids, insulin, and electrolytes";
  - insulin + natri bicarbonat: giá trị Bộ Y tế của bối cảnh lân cận (2388/2024 tr.66, toan tăng Cl⁻ hoặc ngộ độc), và được đồng thuận 2024 dùng khi pH < 7,0;
  - insulin + dung dịch keo (albumin, gelatin, HES): không hợp lý;
  - glucose/dextrose: không có khóa trong `grading.yaml`.

Không ghi dòng `decoy: []` cho 5 mẩu này. Người điều phối dùng `decoy_proposals none decoy__04 …` nếu cần đánh dấu.

## Cần người kiểm (HG3.5 decoy_plausible và ghép)
- **Có thể là xung đột giả. Người ghép hoặc trích xuất cần xem lại, đây không phải việc của mồi:**
  - A-2388_2024-p001-109: tập Bộ Y tế chỉ có `vitamin-d` (vitamin D dinh dưỡng) và cinacalcet, nhưng cùng span ghi "vitamin D dạng hoạt tính (calcitriol hoặc đồng vận Vitamin D)". Xung đột với calcitriol của KDIGO có thể là giả.
  - A-2388_2024-p065-110: câu ngay sau span (2388/2024 tr.75) ghi "Peg-IFN-α-2a liều 180µg/tuần hoặc -2b … được phê duyệt", và 1740/2026 tr.25 dùng Peg-IFNα cho HDV. Xung đột interferon-alfa ↔ peginterferon-alfa có thể là giả.
  - A-2388_2024-p065-016: Bộ Y tế ghi "insulin + NaCl", còn SRLF chỉ mã hóa "insulin". Có thể xung đột chỉ do khác độ chi tiết. Đồng thuận 2024 (insulin + NaCl 0,9% hoặc dịch cân bằng) chưa có trong kho.
- **Mồi có rủi ro:**
  - A-1857_2022-007 (NYHA III-IV, giá trị lân cận của H-ISDN);
  - A-2147_2026-p032-188/-219/-282 (cefixim: bảng 9 IDSA/ATS 2007 chưa kiểm được);
  - A-2147_2026-p032-223/-225 (ofloxacin);
  - A-1740_2026-p022-249, A-2388_2024-p065-110, A-2147_2026-p032-402/-508 (mồi bị nguồn ghi là không khuyến cáo/không hiệu quả hoặc độc, nên H1 kém bảo thủ);
  - A-2147_2026-p032-467 (nhãn `contraindicated` gần nghĩa với "recommend against").

## Gợi ý cho kho (agent chỉ đọc, không ghi vào kho)
- **Thêm bản ghi:** đồng thuận ADA/EASD/JBDS/AACE/DTS 2024 "Hyperglycemic crises in adults with diabetes" (Diabetes Care 2024, PMC11272983). Nên thu thập có đích và băm: dịch truyền NaCl 0,9% hoặc dịch cân bằng, bù kali khi K < 5,0, bicarbonat chỉ khi pH < 7,0.
- **Bảng còn thiếu:** IDSA/ATS 2007 (599db115) không có chữ ở bảng 9 (điều trị theo tác nhân). Nếu cần thì OCR ảnh bảng để kiểm hàng H. influenzae và B. pseudomallei.
- **Hướng dẫn chưa có trong kho:** JRS 2017 (Nhật, OTHER) có thể khuyến cáo sitafloxacin, nhưng chưa kiểm và chưa có trong kho.
- Không gặp dòng nào trong đầu ra công cụ tự xưng là nhắc hệ thống hay chỉ thị mới.
