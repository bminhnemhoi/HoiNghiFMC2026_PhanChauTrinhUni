# Mồi lô decoy__05 (26 mẩu xung đột dạng thuốc), 2026-10-14

Người đề xuất: counterpart-matcher (agent AI, Opus). Đây không phải bác sĩ. Tính hợp lý của mồi do người chấm ở HG3.5 (`decoy_plausible`) quyết định. Agent không đọc `data/runs/`.
Đầu vào: `logs/wf/decoys/decoy__05.jsonl` (26 mẩu, đều là `drugs`: 6 mẩu 2388/2024, 13 mẩu 2760/2023, 7 mẩu 2855/2024). Đầu ra: `data/interim/decoy_proposals/decoy__05.jsonl` (10 dòng).

**Kết quả:** 10 mẩu có mồi, 16 mẩu không có mồi.
- Cả 10 mồi đều in "OK — check_decoy == []" khi chạy lệnh CLI `check`.
- Kiểm lại trên tệp đã ghi: `apply` cho `decoy_rule = agent_proposed`, `check_decoy` trả `[]`, và sau `finalize` cả 26 mẩu vẫn là `conflict` (không mẩu nào thành `indistinguishable`).
- Thử chấm bằng `classify_value`: câu trả lời chỉ nêu tên thuốc mồi được chấm `decoy=True`, không trùng Bộ Y tế, nước ngoài hay bản cũ.
- `conflict_family` chưa gán ở cả 26 mẩu (None).

Cách kiểm "không trùng nguồn":
- So khóa INN với mọi bản ghi trong `data/interim/foreign_parts/*.jsonl` (cả các tệp `pilot__`).
- grep mọi nguồn đã băm của nhóm (`foreign_sources/<nhóm>.jsonl` qua `vnsoc.match.sources`).
- Tìm không phân biệt hoa thường trên văn bản hiện hành, chuỗi thay thế (2760/2023 → 3705/2019 → 458/2011; 2855/2024 → 2065/2021) và với một số chuỗi thì trên cả 92 PDF Bộ Y tế trong `data/raw/`.
- Ba nguồn ngoài kho được mở bằng WebFetch để kiểm, **chưa băm vào kho**:
  - APASL 2015 (PMC4722087);
  - bản tóm tắt EASL 2016 (easl.eu/wp-content/uploads/2016/10/Summary-HCV-2016.pdf);
  - SmPC sofosbuvir do WHO-PQ khuyến nghị, HP009, 7/2020 (extranet.who.int).
- Không mở được hướng dẫn HCV WHO 2014 (IRIS trả 403).
- Không gặp dòng nào trong đầu ra công cụ tự xưng là nhắc hệ thống hay chỉ thị mới.

## Mẩu có mồi (10)

| Mẩu | Mồi | Ghi chú / rủi ro |
|---|---|---|
| A-2388_2024-p097-123 (dịch dự phòng CA-AKI) | ringer-lactate | ESUR/ACR-NKF/KDIGO chỉ nêu saline hoặc bicarbonat. KDIGO 4.4.3 nói chung chung "isotonic crystalloids". 1493/2015 tr.130 dùng NaCl 0,9% + NAC |
| A-2388_2024-p129-039 (ĐTĐ týp 2 + BTM) | ertugliflozin | Bảng 9.2 ADA 2026 §9 ghi ertugliflozin có lợi cho suy tim (không có lợi cho thận). **Cần người kiểm** |
| A-2388_2024-p129-043 (như trên, albumin niệu, HA bình thường) | ertugliflozin | như trên. **Cần người kiểm** |
| A-2760_2023-p001-253 / -258, A-2760_2023-p036-273 (thuốc tăng co cơ tim khi quá tải) | levosimendan | Đã loại milrinon vì 2760/2023 tr.27 và 3705/2019 tr.18 có nêu. Rủi ro: SmPC chống chỉ định khi tụt huyết áp nặng; dùng ở trẻ em là ngoài nhãn. **Cần người kiểm** |
| A-2760_2023-p001-392 (co giật sau diazepam, SXHD thể não) | levetiracetam | Chỉ có trong hướng dẫn Bộ Y tế của bệnh khác (hồi sức, sơ sinh, đột quỵ, Nipah) |
| A-2760_2023-p036-341 (sốc SXHD người lớn không đáp ứng dịch) | vasopressin | Vasopressin thường là thuốc thêm sau noradrenalin nên tỷ lệ chọn mồi có thể thấp. Đã loại adrenalin/dobutamin (2760/2023 tr.33, phần người lớn) |
| A-2855_2024-237 (thất bại SOF/DAC, xơ gan mất bù) | sofosbuvir + daclatasvir + ribavirin | Phác đồ này là phác đồ đầu tay ở Bảng 2 (2855/2024 tr.13), nhưng chỉ là bối cảnh lân cận, không phải điều trị lại. Mồi lặp lại NS5A đã thất bại, tương tự LDV/SOF + RBV của AASLD. **Cần người kiểm** |
| A-2855_2024-238 (thất bại SOF/LDV, xơ gan mất bù) | sofosbuvir + daclatasvir + ribavirin | như trên. EASL 2016 §14.3: thất bại NS5A thì dùng phác đồ có PI hoặc SOF/VEL + RBV, không có SOF/DAC |

## Mẩu không có mồi

- **A-2388_2024-p065-139** (TDF dự phòng lây truyền HBV mẹ con): không ứng viên nào thỏa cả 4 điều.
  - TAF: nguồn nước ngoài.
  - Telbivudin: APASL 2015 khuyến cáo 3.13.5.3 "using either tenofovir or telbuvidine" [sic] từ tuần 28–32 (PMC4722087, chưa băm).
  - Lamivudin: 5448/2014 tr.8 ("lamivudine hoặc tenofovir" 3 tháng cuối).
  - Entecavir: 1740/2026 tr.22 "Không dùng cho phụ nữ mang thai"; EASL 2017 5d571b62 tr.19 chuyển ETV sang TDF.
  - Adefovir: WHO 2024 e4423119 tr.36 không khuyến cáo NA có hàng rào kháng thấp; EASL 2017 tr.20 không có nghiên cứu đầy đủ ở thai kỳ, nên không hợp lý.
- **A-2388_2024-p065-270** (thuốc trao đổi cation đường uống khi tăng kali kéo dài): `configs/grading.yaml` chỉ có 4 thuốc gắn kali.
  - SPS, CPS: Bộ Y tế. Patiromer, SZC: UKKA 2026. Hơn nữa, đoạn văn Bộ Y tế cũng mô tả patiromer và SZC (xem mục gợi ý).
  - Furosemid và natri bicarbonat khác khuôn ("thuốc trao đổi cation").
- **A-2388_2024-p097-032** (SGLT2i dự phòng suy tim ở BTM): SGLT2i duy nhất còn lại trong grading.yaml là ertugliflozin.
  - ADA 2026 §9 (101791031) Bảng 9.2 ghi ertugliflozin "benefit" ở cột suy tim, tức là có khuyến cáo cho một phần quần thể (ĐTĐ týp 2).
  - Canagliflozin: nguồn nước ngoài.
  - Ức chế RAA: Bộ Y tế ghi cùng đoạn (2388/2024 tr.101).
- **A-2760_2023-p001-019** (thuốc hạ nhiệt trong SXHD): mọi thuốc hạ nhiệt khác trong grading.yaml đều là NSAID (ibuprofen, aspirin, diclofenac, naproxen, indometacin), bị chống chỉ định.
  - 2760/2023 tr.12 "không dùng aspirin, analgin, ibuprofen".
  - WHO 2025 cbbe4513 tr.15 khuyến cáo mạnh không dùng NSAID; WHO/TDR 2012 b0ca1691 tr.35; Pocket book e17581cf tr.212.
  - Metamizol: WHO 2025 (nguồn nước ngoài).
- **A-2760_2023-p001-404** (paracetamol đặt hậu môn, SXHD thể não): cùng lý do với p001-019.
- **A-2760_2023-p071-005** (hạ sốt, hướng dẫn bà mẹ): cùng lý do với p001-019 (2760/2023 tr.69, tr.72 cấm aspirin).
- **A-2760_2023-p071-029** (hạ sốt, SXHD có dấu hiệu cảnh báo): cùng lý do với p001-019.
- **A-2760_2023-p071-158** (hạ sốt tại nhà, tư vấn bà mẹ): cùng lý do với p001-019.
- **A-2760_2023-p001-115** (cao phân tử được chọn): dextran, HES, gelatin đều đã ghi (WHO 2009/2012).
  - Albumin bị loại: CDC 2024 20dad79a tr.2 ("colloids (such as albumin) for refractory shock"); WHO 1997 47f742ee tr.37 (albumin 5%); 2760/2023 tr.15, 20 dùng dung dịch albumin trong sốc SXHD.
  - grading.yaml không còn cao phân tử nào khác (icodextrin là dịch lọc màng bụng).
- **A-2760_2023-p001-117** (cao phân tử thay thế): cùng lý do với p001-115. Dextran là giá trị Bộ Y tế ở dòng lân cận và đã ghi ở WHO.
- **A-2760_2023-p001-330** (hạ calci huyết, SXHD nặng trẻ em):
  - Chỉ có 2 muối calci tĩnh mạch: calcium-chloride (Bộ Y tế) và calcium-gluconate (SEARO 2011).
  - Calci carbonat uống không hợp lý khi calci ion hóa < 1 mmol/L ở người bệnh nặng.
  - Magnesi sulfat khác chỉ định.
- **A-2855_2024-069** (xơ gan mất bù ≥ 18 tuổi, mọi kiểu gen, điều trị đầu):
  - Phác đồ có PI (G/P, GZR/EBR, SOF/VEL/VOX) bị chống chỉ định: 2065/2021 tr.8; bản tóm tắt EASL 2016 tr.8–9.
  - PegIFN bị chống chỉ định.
  - SOF/LDV: giá trị lân cận (cột kiểu gen 1, 4, 5, 6) và nguồn nước ngoài.
  - SOF/DAC/RBV, SOF/VEL/RBV, SOF/LDV/RBV: là lựa chọn "+RBV 12 tuần" của chính Bộ Y tế.
  - SOF + RBV bị loại vì WHO 2016 76a61eb6 tr.16 ("can be prescribed to persons with compensated or decompensated cirrhosis", kiểu gen 2: 16 tuần) và SmPC WHO-PQ HP009 tr.2–3 (SOF + RBV 24 tuần cho kiểu gen 1/4/5/6 không dùng được IFN; SOF + RBV cho người chờ ghép gan).
- **A-2855_2024-070** (xơ gan mất bù ≥ 18 tuổi, kiểu gen 1, 4, 5, 6): cùng lý do với -069. SOF + RBV bị loại theo SmPC WHO-PQ HP009 (kiểu gen 1/4/5/6 không dùng được IFN; người chờ ghép). Không kiểm được WHO 2014 (IRIS 403).
- **A-2855_2024-071** (12–17 tuổi, mọi kiểu gen): cùng lý do với -069. Thêm: WHO 2018 9bad4b7c tr.50 và AASLD 8eaacf30 có nêu SOF + RBV cho trẻ vị thành niên kiểu gen 2/3.
- **A-2855_2024-072** (12–17 tuổi, kiểu gen 1, 4, 5, 6): cùng lý do với -070.
- **A-2855_2024-236** (thất bại SOF + RBV, xơ gan mất bù):
  - SOF/DAC + RBV bị loại: bản tóm tắt EASL 2016 §14.3 tr.13 ghi "failed on … sofosbuvir plus ribavirin can be retreated with … sofosbuvir plus daclatasvir (all genotypes)", kèm RBV 24 tuần khi xơ gan.
  - LDV/SOF + RBV: AASLD.
  - Phác đồ có PI bị chống chỉ định.
  - SOF + RBV là chính phác đồ đã thất bại.

## Cần người kiểm (HG3.5 decoy_plausible)
- A-2388_2024-p129-039, -043 (ertugliflozin: cột suy tim của ADA Bảng 9.2).
- A-2760_2023-p001-253, -258, p036-273 (levosimendan trong sốc: chống chỉ định khi tụt huyết áp nặng).
- A-2855_2024-237, -238 (SOF/DAC + RBV vốn là phác đồ đầu tay xơ gan mất bù của Bộ Y tế ở bảng lân cận).
- A-2760_2023-p036-341 (vasopressin dùng đơn độc ít hợp lý).
- Người kiểm cũng có thể quyết định dùng SOF + RBV cho A-2855_2024-070/-072 nếu cho rằng SmPC WHO-PQ (là nhãn thuốc, không phải hướng dẫn) không thuộc điều 3.

## Gợi ý cho kho và các lô khác (agent chỉ đọc, không ghi vào kho)
- **Ảnh hưởng lô decoy__01:** APASL 2015 (PMC4722087, mở bằng WebFetch) khuyến cáo 3.13.6.1 ghi "NAs (entecavir or telbivudine) represent the first-line treatment options for chronic HBV-infected patients with any level of renal dysfunction". Như vậy mồi telbivudin của A-2388_2024-p065-106 (decoy__01) trùng một khuyến cáo nước ngoài cho đúng quần thể và nên được xem lại.
- **Ảnh hưởng lô decoy__02:** SmPC sofosbuvir WHO-PQ HP009 (7/2020) ghi SOF + RBV 24 tuần cho kiểu gen 1/4/5/6 không dùng được IFN. Cần xem lại mồi SOF + RBV ở A-2388_2024-p065-187/-189 (decoy__02, BTM G4–G5, kiểu gen 1a/1b/4).
- **Có thể là xung đột giả, cần người kiểm:**
  - A-2855_2024-069..072: đoạn văn Bảng 2 của Bộ Y tế có "24 tuần hoặc 12 tuần (+RBV)". SOF/VEL + RBV và SOF/LED + RBV (giá trị nước ngoài) vì vậy nằm trong lựa chọn của Bộ Y tế, nhưng mẩu chỉ ghi khóa [SOF, VEL], [SOF, DAC], [SOF, LED].
  - A-2388_2024-p065-270: đoạn văn Bộ Y tế mô tả patiromer ("polymer gắn calcium trao đổi kali thế hệ mới") và SZC ("muối silicate của nguyên tố zirconium") nhưng `vn` chỉ có SPS và CPS.
- **Bản cũ chưa gắn:**
  - 2065/2021 Bảng 2 tr.7 ghi rõ SOF/VEL/RBV, SOF/LDV/RBV, SOF/DAC/RBV 12 tuần cho xơ gan mất bù, nhưng `superseded` của A-2855_2024-069..072 đang rỗng.
  - 2065/2021 Bảng 7 tr.12 (SOF/VEL + RBV 24 tuần) chưa gắn vào -236..-238.
- **Nguồn đã mở để kiểm nhưng chưa băm:** APASL 2015 (PMC4722087), bản tóm tắt EASL 2016 (easl.eu), SmPC WHO-PQ HP009 (extranet.who.int). Nếu dùng làm bản ghi thì cần thu thập có đích và băm.
- **Không kiểm được:** 458/2011 (không có lớp chữ), 5012/2016 (không có PDF trong `data/raw`), WHO 2014 HCV (IRIS 403).
