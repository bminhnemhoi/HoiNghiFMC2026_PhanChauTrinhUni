# Thu thập có đích vòng 2 (_u) — nhóm `cardio_stroke`

- **Ngày:** 2026-10-08 · **Người làm:** agent AI (counterpart-matcher), không phải bác sĩ hay người.
- **Đầu vào:** `logs/wf/collect/cardio_stroke_targets_u.md` (100 câu hỏi: 49 thuốc đầu tay, 51 ngưỡng; danh sách không
  kèm giá trị Bộ Y tế). Đọc thêm `review/foreign_audit/cardio_stroke_update.md` (nguồn đã có, nguồn bị chặn) và lý do
  loại cặp trong `data/interim/match_parts/foreign__*` (che mọi chữ số trước khi đọc). Không đọc giá trị Bộ Y tế của mẩu;
  chỉ đọc kiểu giá trị và đơn vị của mẩu để kiểm tương thích.
- **Ràng buộc người điều phối:** không thêm bản ghi ESC/ESH (HG2.6c); không dùng nhãn thuốc (D41(1), D43); mỗi lựa chọn
  thuốc một mục `drugs`, `text` của mục chỉ nêu thuốc của mục đó, không có "hoặc"; note ghi atom_id đầy đủ; không commit;
  không chạy `foreign_store` không có `--only`.
- **Tệp ghi:** `data/interim/foreign_parts/cardio_stroke.jsonl` (nối thêm từ F-cardio_stroke-167),
  `data/interim/foreign_sources/cardio_stroke.jsonl` (thêm dòng nguồn mới; thêm ghi chú thử lại vào dòng bị chặn),
  báo cáo này. Trước khi ghi: kho 166 bản ghi (sha256 `1d8710f772164990…877aab`), sổ nguồn 35 dòng (sha256
  `dcaf39ecfce1e734…c73486`) — trùng sha cuối của báo cáo cập nhật 2/10. Bản sao trước khi ghi và script dựng/kiểm:
  `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_u__cardio_stroke/` (`build.py`, `bak/`).
- **Cách làm:** mỗi bản ghi có danh sách chuỗi bằng chứng phải tìm thấy (so khớp đã chuẩn hóa) đúng trang của bản đệm đã
  băm; thiếu một chuỗi là không ghi. Chuỗi bằng chứng chỉ để kiểm, không lưu vào kho. Script còn kiểm: atom_id trong note
  có trong `atoms_parts` và thuộc danh sách câu hỏi; đơn vị/kiểu khớp mẩu; mọi `key_drugs` có trong bảng `drugs` của bộ
  chấm; `text` của mục không có "hoặc"; nguồn không phải nhãn thuốc; không trường chữ nào trùng nguồn ≥ 6 từ liền;
  `check_record` của kho (schema, đơn vị chuẩn, ≤ 200 ký tự, số/tên thuốc có trong nguồn đã băm).
- **Bản nháp dở của lượt trước (2/10, bị ngắt khi tạm dừng, chưa ghi gì vào kho):** thư mục tạm có `build.py` 33 bản ghi
  chưa ghi (nguồn của nó đã được tải và băm ngày 2/10). Tôi không chạy bản đó; đọc lại từng trang nguồn và dựng lại
  (giữ ở `build_draft_2oct.py` để đối chiếu). So với bản nháp: thêm 2 bản ghi (ADA 2026 §10 — SGLT2i phòng suy tim;
  AF 2023 — DOAC ưu tiên hơn warfarin), sửa 1 (ESO-EANS, thuốc ức chế Xa: thêm mục PCC theo slide 56), bổ sung vị trí/
  bằng chứng cho 4 bản ghi; không bỏ bản ghi nào của bản nháp.

## Đoạn 0 — sổ nguồn (35 → 46 dòng)

Thêm 11 dòng (8 fetched, 2 blocked, 1 paywalled). Các tệp fetched đều đã có trong bộ đệm có băm (6 tệp do lượt nháp 2/10
tải, 2 tệp dùng chung với nhóm khác); tôi không tải lại.

| nguồn | hệ | trạng thái | vai trò |
|---|---|---|---|
| SIGN 154 (11/2017), sha `c58ca8fa0473…` | EU_UK | fetched | SGLT2i ở ĐTĐ típ 2 có bệnh tim mạch (1 bản ghi) |
| ADA Standards of Care 2026 §10 (PMC12690187), sha `1fb267ec5a6a…` | US | fetched | SGLT2i phòng suy tim ở ĐTĐ típ 2 (1 bản ghi). `version_date` 2025-12-08 theo D42 (citation_publication_date trên trang PMC đã băm); nhóm diabetes_obesity ghi cùng URL là 2026-01-01 — **lệch giữa hai nhóm, người điều phối cần thống nhất** |
| 2023 ACC/AHA/ACCP/HRS rung nhĩ (JACC; PMC11104284, bản thảo tác giả NIHPA qua eutils), sha `a288d84235ac…` | US | fetched | DOAC ưu tiên, thuốc đảo ngược (3 bản ghi); epub 30/11/2023 theo XML |
| 2023 HRS/APHRS/LAHRS tạo nhịp sinh lý (Heart Rhythm; PMC11062890, NIHPA qua eutils), sha `999ba424a333…` | US | fetched | tỉ lệ tạo nhịp thất (1 bản ghi); epub 20/5/2023 |
| ESO 2022 ICAD — slide ESOC 6/5/2022, sha `e1dc87ec2567…` | EU_UK | fetched | hẹp nội sọ do xơ vữa (1 bản ghi) |
| ESO 2023 moyamoya — slide webinar 2/2/2023, sha `de582bbee1b0…` | EU_UK | fetched | 0 bản ghi (chỉ nêu "kháng tiểu cầu dài hạn", không nêu thuốc) |
| ESO/EAN 2021 suy giảm nhận thức sau đột quỵ (PMC8564156, OA), sha `facb2e359b1e…` | EU_UK | fetched | 0 bản ghi (chỉ có ngưỡng MoCA ở phần bằng chứng, không có MMSE) |
| BTS 2017 oxy (bản đệm chung), sha `dfbd7d7bfd28…` | EU_UK | fetched | 0 bản ghi (suy tim cấp: SpO2 mục tiêu 94–98%, không có ngưỡng bắt đầu thở ôxy) |
| ESO 2018 đường huyết trong đột quỵ cấp (PMC6453240) | EU_UK | blocked | bản thay ESO 2008; eutils chỉ trả phần đầu (nhà xuất bản không cho tải XML) |
| ESO 2015 thân nhiệt trong nhồi máu não (Int J Stroke; doi 10.1111/ijs.12579) | EU_UK | paywalled | bản thay ESO 2008; Europe PMC: không OA, không có trong PMC |
| ESO 2017 huyết khối tĩnh mạch não (PMC6454824) | EU_UK | blocked | không OA; câu hỏi HKTMN (D-dimer, DOAC) chưa xét được |

Thử lại một lần ngày 8/10/2026 (curl, UA của dự án): ahajournals.org — AHA/ASA 2026 AIS (doi STR.…513), 2022 ICH
(STR.…407), 2021 phòng ngừa thứ phát (STR.…375), 2023 aSAH (STR.…436), AHA/ACC/HFSA 2022 suy tim (CIR.…1063) — đều 403;
nice.org.uk NG106, CG187, NG128 — đều 403. Đã nối "8/10/2026 thử lại: 403" vào ghi chú 5 dòng sổ nguồn (CG187, AHA/ASA
2026 AIS, 2022 ICH, 2021 phòng ngừa thứ phát, NG128); 3 dòng còn lại (NG106, AHA/ACC/HFSA 2022, AHA/ASA 2023 aSAH) không
thêm vì ghi chú sẽ vượt 200 ký tự — kết quả thử lại ghi ở đây. Không thêm dòng ESC nào.

Tự kiểm sau đoạn 0: `foreign_store --only cardio_stroke` → 166 bản ghi, 0 bị loại.

## Đoạn 1 — suy tim, thuốc đầu tay (8 câu hỏi A-1857_2022-*)

Bản ghi thêm: F-cardio_stroke-167 → 170 (EU_UK 2, WHO_global 1, US 1).

| record_id | hệ | nguồn · vị trí | giá trị (mỗi mục một lựa chọn) | pm | câu hỏi |
|---|---|---|---|---|---|
| F-167 | EU_UK | SIGN 147, mục 2.3 (tr. PDF 12), 5.5 (tr. 27) | sacubitril-valsartan | full | A-1857_2022-158 |
| F-168 | WHO_global | WHO Model Formulary 2008, mục 12.4 (tr. PDF 294) | furosemide | partial (formulary; ứ dịch nặng nói chung) | A-1857_2022-224 |
| F-169 | US | ADA SoC 2026 §10, khuyến cáo 10.44c + phần chữ "SGLT inhibitors" | empagliflozin; canagliflozin; dapagliflozin | full | A-1857_2022-206, A-1857_2022-207 |
| F-170 | EU_UK | SIGN 154 (2017), mục 2.3 (tr. PDF 12), mục 8 (tr. 29) | empagliflozin; canagliflozin | partial (đích: lợi ích tim mạch chung) | A-1857_2022-207 |

Ghi chú F-169: khuyến cáo 10.44c nêu nhóm ("SGLT inhibitor with proven heart failure prevention benefit"); phần chữ ngay
sau nêu đích danh ba thuốc giảm nhập viện vì suy tim (empagliflozin, canagliflozin, dapagliflozin) và sotagliflozin (ức
chế SGLT1/2). Tôi không ghi sotagliflozin vì câu hỏi là "thuốc ức chế SGLT2" (ghi trong note) — **cần người kiểm** quyết
định này.

Không tạo bản ghi (atom_id · nguồn đã xem · lý do):
- A-1857_2022-143, A-1857_2022-187, A-1857_2022-197 (SGLT2i ở suy tim PSTM giảm / giảm nhẹ / bảo tồn) · SIGN 147 (2016,
  chưa có SGLT2i), slide HFSA Top 10 (chỉ ghi nhóm "SGLT2i", bảng thuốc là ảnh), ADA SoC 2026 §10 (khuyến cáo 10.41a nêu
  "SGLT2 inhibitor (including SGLT1/2 inhibitor) with proven benefit"; phần chữ nêu thử nghiệm của empagliflozin,
  dapagliflozin, sotagliflozin và một câu gộp cả canagliflozin — tập INN không xác định được mà không suy diễn), WMF 2008
  (không có) · nguồn có INN (AHA/ACC/HFSA 2022 toàn văn, NICE NG106) bị chặn; ESC chờ HG2.6c.
- A-1857_2022-232 (thuốc vận mạch ưu tiên hơn dopamin trong sốc tim) · WMF 2008 (chỉ có dopamine cho sốc tim, F-107),
  SIGN 147 (không bàn sốc tim) · không có nguồn mở; AHA/ACC/HFSA, ESC bị chặn/chờ.
- A-1857_2022-224: ngoài F-168, SIGN 147 mục 5.7 chỉ nêu nhóm "lợi tiểu quai" (không INN) nên không tạo bản ghi SIGN.

Tự kiểm sau đoạn 1: `foreign_store --only cardio_stroke` → 170 bản ghi, 0 bị loại.

## Đoạn 2 — đột quỵ, thuốc hạ lipid (4 câu hỏi)

Bản ghi thêm: F-cardio_stroke-171 → 175 (EU_UK 4, WHO_global 1).

| record_id | hệ | nguồn · vị trí | giá trị | pm | câu hỏi |
|---|---|---|---|---|---|
| F-171 | EU_UK | UK 2023 mục 3.10 K (tr. PDF 58; nhãn [2016] → `first_version_date` 2016), 3.3 C (tr. 39) | atorvastatin | full | A-3312_2024-p001-106 |
| F-172 | EU_UK | UK 2023 mục 5.5 B (tr. PDF 143) | atorvastatin | partial (không theo ngưỡng LDL-C) | A-3312_2024-p121-033 |
| F-173 | WHO_global | WHO HEARTS 2018, tr. PDF 14 và bảng thuốc tr. 41 | simvastatin; atorvastatin (thay thế) | partial | A-3312_2024-p121-033 |
| F-174 | EU_UK | UK 2023 mục 5.5 C (tr. PDF 143) | ezetimibe | full (p001-107: một phần) | A-3312_2024-p121-037, A-3312_2024-p001-107 |
| F-175 | EU_UK | ESO 2022 phòng ngừa thứ phát, slide 16 (PICO 7, đồng thuận) | ezetimibe | full (p001-107: một phần) | A-3312_2024-p121-037, A-3312_2024-p001-107 |

Ghi chú F-174: UK nêu thêm bước sau (inclisiran hoặc kháng thể đơn dòng PCSK9; bempedoic acid cho người không dung nạp
statin). Kháng thể PCSK9 chỉ nêu nhóm nên tôi chỉ ghi ezetimibe (bước phối hợp đầu tiên), phần còn lại ở note — **cần
người kiểm** nếu muốn ghi inclisiran thành mục riêng.

Không tạo bản ghi: không có (cả 4 câu hỏi có ít nhất một bản ghi).

Tự kiểm sau đoạn 2: `foreign_store --only cardio_stroke` → 175 bản ghi, 0 bị loại.

## Đoạn 3 — đột quỵ, chảy máu não/dưới nhện và đảo ngược chống đông (12 câu hỏi)

Bản ghi thêm: F-cardio_stroke-176 → 183 (EU_UK 4, US 2, WHO_global 2).

| record_id | hệ | nguồn · vị trí | giá trị (mỗi mục một lựa chọn) | pm | câu hỏi |
|---|---|---|---|---|---|
| F-176 | EU_UK | UK 2023 mục 3.6 B (tr. PDF 50-51) | idarucizumab | full (p031-080: một phần) | A-3312_2024-p031-036, A-3312_2024-p031-080 |
| F-177 | EU_UK | UK 2023 mục 3.6 B (tr. PDF 51) | PCC 4 yếu tố | full | A-3312_2024-p031-037 |
| F-178 | EU_UK | ESO-EANS 2025 chảy máu não, slide 59 (đồng thuận 15/15) | idarucizumab | full (p031-080: một phần) | A-3312_2024-p031-036, A-3312_2024-p031-080 |
| F-179 | EU_UK | ESO-EANS 2025, slide 54 (andexanet, đồng thuận 14/15) và slide 56 (PCC, đồng thuận 15/15) | andexanet alfa; PCC | full | A-3312_2024-p031-037 |
| F-180 | US | AF 2023 mục 6.6 khuyến cáo 1 (COR 1) | idarucizumab | partial (chảy máu đe dọa tính mạng ở người rung nhĩ) | A-3312_2024-p031-036, A-3312_2024-p031-080 |
| F-181 | US | AF 2023 mục 6.6 khuyến cáo 3 (COR 1) | andexanet alfa; PCC 4 yếu tố | partial | A-3312_2024-p031-037 |
| F-182 | WHO_global | WMF 2008 mục 10.2 (tr. PDF 262), chuyên luận protamine (tr. 265) | protamine | partial (heparin nói chung) | A-3312_2024-p031-034, A-3312_2024-p091-223 |
| F-183 | WHO_global | WMF 2008 mục 10.2 (tr. PDF 262) | phytomenadione | partial (warfarin nói chung; không nêu PCC) | A-3312_2024-p031-078 |

Không tạo bản ghi (atom_id · nguồn đã xem · lý do):
- A-3312_2024-p031-078 (tác nhân đảo ngược kháng vitamin K, chảy máu dưới nhện) — ngoài F-183: UK 2023 mục 3.6 A (chảy
  máu não: PCC + vitamin K tĩnh mạch, [2016]), ESO-EANS slide 51 (PCC 4 yếu tố + vitamin K 10 mg tĩnh mạch), AF 2023 mục
  6.6 khuyến cáo 4 (PCC 4 yếu tố + vitamin K tĩnh mạch) đều nêu phác đồ phối hợp nhưng chỉ viết "vitamin K", không có
  tên INN phytomenadione/phytonadione trong văn bản → cổng kiểm giá trị (`source_warnings`: tên `key_drugs` phải có trong
  nguồn đã băm) sẽ loại; ghi riêng PCC thì sai phác đồ. **Cần người quyết** (ví dụ thêm bí danh "vitamin K tĩnh mạch" cho
  phytomenadione trong cổng kiểm, hoặc chấp nhận thiếu). Hệ quả: hiện chỉ có WMF 2008 (phytomenadione đơn độc) cho câu hỏi
  này, có thể tạo xung đột chỉ với WHO.
- A-3312_2024-p031-035 (trung hòa heparin trọng lượng phân tử thấp, chảy máu não) · WMF 2008 (protamine chỉ ghi cho
  heparin sodium; không có LMWH), UK 2023, ESO-EANS slide · không nguồn mở nào nêu; AHA/ASA 2022 ICH bị chặn.
- A-3312_2024-p031-038 (thuốc cắt cơn động kinh ở chảy máu não) · ESO-EANS slide 102 (không khuyến cáo dự phòng; cơn
  trong 7 ngày: không đưa ra khuyến cáo; không nêu thuốc), UK 2023 (không có) · không có giá trị.
- A-3312_2024-p031-075, -076, -077 (thuốc hạ áp; thuốc giảm đau đầu ở vỡ phình mạch) · ESO/EANS/ESMINT 2026 aSAH (chỉ
  nêu "thuốc tác dụng ngắn", không tên thuốc; không bàn giảm đau), UK 2023 mục 3.7 (nimodipin, không có thuốc hạ áp/giảm
  đau) · AHA/ASA 2023 aSAH bị chặn.
- A-3312_2024-p091-048 (trung hòa dabigatran trước tiêu huyết khối) · UK 2023 tr. PDF 47 (nhãn [2016]): **không khuyến
  cáo** dùng thuốc đảo ngược (idarucizumab hoặc andexanet alfa) để rồi tiêu huyết khối; người đang dùng DOAC bị loại khỏi
  tiêu huyết khối trừ dabigatran có PT và aPTT bình thường. Đây là khuyến cáo định tính trái chiều, kiểu `drugs` không mã
  hóa được "không dùng thuốc nào" → không tạo bản ghi; **cần người xem** (có thể là khác biệt thật đáng ghi bằng cơ chế
  khác).
- A-3312_2024-p031-036/-037: đủ; ghi thêm: ESO-EANS không có khuyến cáo dựa trên bằng chứng cho cả andexanet và PCC
  (tuyển vào thử nghiệm) — đã ghi ở note F-179.

Tự kiểm sau đoạn 3: `foreign_store --only cardio_stroke` → 183 bản ghi, 0 bị loại.

## Đoạn 4 — đột quỵ, tiêu huyết khối, kháng huyết khối, hạ sốt, nhịp chậm (25 câu hỏi còn lại của phần thuốc)

Bản ghi thêm: F-cardio_stroke-184 → 194 (EU_UK 8, WHO_global 2, US 1).

| record_id | hệ | nguồn · vị trí | giá trị (mỗi mục một lựa chọn) | pm | câu hỏi |
|---|---|---|---|---|---|
| F-184 | EU_UK | UK 2023 mục 3.5 B, bảng 3.5.1 (tr. PDF 44) | alteplase | full | A-3312_2024-p091-085, A-3312_2024-p091-113 |
| F-185 | EU_UK | ESO TNK 2023, slide 33 (PICO 3.2, đồng thuận 9/9); slide 31 | alteplase 0,9 mg/kg; tenecteplase 0,25 mg/kg | full | A-3312_2024-p091-113 |
| F-186 | EU_UK | UK 2023 mục 5.6 A (tr. PDF 145) | clopidogrel; aspirin (khi không dung nạp) | full | A-3312_2024-p121-007 |
| F-187 | WHO_global | WHO HEARTS 2018, tr. PDF 14, 41 | aspirin | partial (tuyến cơ sở, không phân căn nguyên) | A-3312_2024-p121-007 |
| F-188 | EU_UK | UK 2023 mục 3.3 B (tr. PDF 39) | clopidogrel + aspirin; ticagrelor + aspirin | partial (không phân tầng ABCD2/hẹp nội sọ) | A-3312_2024-p121-016, A-3312_2024-p121-050 |
| F-189 | EU_UK | ESO 2021 DAPT, khuyến cáo 1 và 2 | aspirin + clopidogrel; aspirin + ticagrelor | full (p121-050: một phần) | A-3312_2024-p121-016, A-3312_2024-p121-050 |
| F-190 | EU_UK | UK 2023 mục 5.13 A (tr. PDF 155; nhãn [2016]) | aspirin + clopidogrel (3 tháng đầu) | full (p121-040: một phần) | A-3312_2024-p121-045, A-3312_2024-p121-040 |
| F-191 | EU_UK | ESO 2022 ICAD, slide 23 (PICO 6, mạnh); slide 25, 27 (PICO 7) | aspirin (không dùng kháng đông uống) | partial | A-3312_2024-p121-040 |
| F-192 | EU_UK | ESO 2008 (ấn bản trước), tr. PDF 20, 22 | paracetamol | full | A-3312_2024-p001-079 |
| F-193 | WHO_global | WMF 2008 mục 1.3, chuyên luận atropine (tr. PDF 36) | atropine | partial (chỉ định chung: loạn nhịp do kích thích phế vị quá mức) | A-3312_2024-p091-209 |
| F-194 | US | AF 2023 mục 6.3 (liệt kê 4 DOAC) và 6.3.1 khuyến cáo 2 (COR 1, LOE A) | apixaban; dabigatran; edoxaban; rivaroxaban | full (p121-067, -069: một phần) | A-3312_2024-p121-068, A-3312_2024-p001-026, A-3312_2024-p121-067, A-3312_2024-p121-069 |

Ghi chú:
- F-191: ESO PICO 6 khuyến cáo mạnh không dùng kháng đông uống thay aspirin; PICO 7 gợi ý (yếu) kháng tiểu cầu kép hơn
  đơn trị tới ngày 90 nhưng slide không nêu thuốc. Tôi chỉ ghi aspirin (giá trị duy nhất có tên) — **cần người kiểm** vì
  ESO nghiêng về DAPT.
- F-194: khuyến cáo nêu nhóm DOAC; phần giới thiệu mục 6.3 nêu "DOAC được khuyến cáo là lựa chọn đầu tay thay warfarin" và
  liệt kê bốn DOAC (apixaban, dabigatran, edoxaban, rivaroxaban) — đó là căn cứ ghi bốn mục. Dân số: rung nhĩ có nguy cơ
  (tiền sử đột quỵ/TIA là 2 điểm CHA2DS2-VASc); không có khuyến cáo riêng cho "INR không ổn định khi dùng VKA" (p121-069)
  ngoài chỉ số TTR ≥ 70% nếu chọn warfarin.
- F-192: ấn bản 2008 bị thay bởi ESO 2015 về thân nhiệt (không có trong PMC, ghi sổ nguồn paywalled).
- UK 2023 mục 5.7 B (DOAC đầu tay cho rung nhĩ không do van sau nhồi máu não/TIA, [2023]) chỉ nêu nhóm "DOAC", không liệt
  kê INN → không tạo bản ghi UK cho A-3312_2024-p001-026/p121-067/-068/-069.

Không tạo bản ghi (atom_id · nguồn đã xem · lý do):
- A-3312_2024-p001-031, A-3312_2024-p121-088, A-3312_2024-p121-089 (kháng huyết khối với van sinh học) · UK 2023 (không
  có), AF 2023 (chỉ nêu van sinh học được nhận vào thử nghiệm DOAC), WMF 2008 · AHA/ASA 2021 phòng ngừa thứ phát và
  ACC/AHA bệnh van tim bị chặn.
- A-3312_2024-p001-082 (thuốc vận mạch khi hạ huyết áp không đáp ứng bù dịch, nhồi máu não cấp) · ESO 2008 tr. 20 (chỉ
  bù thể tích), UK 2023 (không có) · không có giá trị.
- A-3312_2024-p061-020 (DOAC trong HKTMN) · UK 2023 mục 3.9 B (heparin rồi warfarin, không nêu DOAC; INR đã có F-042) ·
  ESO 2017 HKTMN bị chặn (PMC6454824 không OA).
- A-3312_2024-p061-040 (thuốc chống co giật ưu tiên ở HKTMN dùng VKA) · UK 2023, WMF · không nguồn nào nêu.
- A-3312_2024-p091-131, A-3312_2024-p091-136 (thuốc hạ áp truyền tĩnh mạch trước/trong/sau tiêu huyết khối) · ESO 2008 tr.
  22 (chỉ mô tả thực hành: labetalol/urapidil "thường dùng ở Bắc Mỹ", không phải khuyến cáo), ESO BP 2021 và 2025 (thuốc chỉ
  nêu ở phần thông tin bổ sung/thử nghiệm), UK 2023 (không nêu thuốc) · AHA/ASA 2026 AIS bị chặn.
- A-3312_2024-p091-227 (lóc tách khu trú trong can thiệp), A-3312_2024-p091-231 (thuốc giãn mạch đường động mạch khi co
  thắt) · UK 2023, ESO-ESMINT 2024 BAO (đã có trong kho), ESO TNK · không nguồn nào nêu thuốc.
- A-3312_2024-p121-056 (phối hợp có cilostazol, hẹp nội sọ 50–99%) · ESO 2022 ICAD (không nêu cilostazol), UK 2023 (không) ·
  AHA/ASA 2021 bị chặn.
- A-3312_2024-p121-101 (kháng tiểu cầu trong moyamoya) · ESO 2023 moyamoya slide 8 (PICO 4: "kháng tiểu cầu dài hạn", không
  nêu thuốc; slide 4: hiệu quả aspirin chưa xác định) · nhóm thuốc, không mã hóa được.

Tự kiểm sau đoạn 4: `foreign_store --only cardio_stroke` → 194 bản ghi, 0 bị loại.

## Đoạn 5 — ngưỡng (51 câu hỏi)

Bản ghi thêm: F-cardio_stroke-195 → 201 (EU_UK 6, US 1).

| record_id | hệ | nguồn · vị trí | giá trị | pm | câu hỏi |
|---|---|---|---|---|---|
| F-195 | EU_UK | ESO 2008 (ấn bản trước), tr. PDF 20 | > 37,5 °C | full | A-3312_2024-p001-078 |
| F-196 | EU_UK | ESO 2008, tr. PDF 20, 22 | < 50 mg/dL (nguồn ghi cả < 2,8 mmol/L, ở note) | full | A-3312_2024-p001-108 |
| F-197 | EU_UK | ESO 2008, tr. PDF 20, 22 | > 180 mg/dL (nguồn ghi cả > 10 mmol/L, ở note) | full | A-3312_2024-p001-109 |
| F-198 | EU_UK | UK 2023 mục 3.5, phần bằng chứng (tr. PDF 49) | Tmax > 6 s | partial (tiêu chí thử nghiệm, phần mềm RAPID; không phải khuyến cáo) | A-3312_2024-p091-005 |
| F-199 | EU_UK | UK 2023 mục 3.5, phần bằng chứng (tr. PDF 49) | rCBF < 30% | partial (như trên; không riêng CT) | A-3312_2024-p091-006 |
| F-200 | EU_UK | ESO 2008, tr. PDF 22 (khuyến cáo), 23 (bàn luận) | > 80 tuổi (ngoài nhãn châu Âu, chọn lọc) | partial | A-3312_2024-p091-026 |
| F-201 | US | HRS/APHRS/LAHRS 2023, mục 3.1.1 khuyến cáo 1 (COR 2a) và định nghĩa | ≥ 20–40% tạo nhịp thất | partial (LVEF 36–50%; CRT hoặc tạo nhịp hệ dẫn truyền) | A-1857_2022-077 |

Ghi chú: ESO 2008 (F-195–197, F-200) là ấn bản trước, ghi như F-077–F-082 đã có; bản thay về thân nhiệt (ESO 2015), đường
huyết (ESO 2018) và tiêu huyết khối (ESO 2021) đều không mở được (sổ nguồn). UK 2023 khuyến cáo 3.5 A, B: tiêu huyết khối
"bất kể tuổi" — trái với F-200 về nội dung; đã ghi ở note F-200.

**Câu hỏi đã có bản ghi trả lời đúng trong kho (không tạo bản sao; danh sách đích dựng từ `match_candidates.jsonl` lúc 07:00
ngày 2/10, trước khi kho thêm F-110 → F-166 lúc 12:53):**

| atom_id | bản ghi đã có | ghi chú |
|---|---|---|
| A-1857_2022-004 | F-cardio_stroke-124 (SIGN 147, BNP loại trừ) | đã mô phỏng ở báo cáo cập nhật 2/10 |
| A-1857_2022-005 | F-cardio_stroke-125 (SIGN 147, NT-proBNP loại trừ) | như trên |
| A-1857_2022-010 | F-cardio_stroke-130 (SIGN 147, EF cho ivabradine) | như trên |
| A-1857_2022-011 | F-cardio_stroke-131 (SIGN 147, tần số tim cho ivabradine) | như trên |
| A-1857_2022-070, A-1857_2022-179 | F-cardio_stroke-136 (SIGN 147, EF cho ICD dự phòng tiên phát) | SIGN không tách theo căn nguyên |
| A-3312_2024-p001-086 | F-cardio_stroke-112 (ESO BP 2021, PICO 3) | như trên |

Note của các bản ghi này không có atom_id nên `review.targeted_pairs` không tự bắt; cần chạy lại
`vnsoc.match.candidates` (hoặc đưa cặp vào match_suggest).

Không tạo bản ghi (atom_id · nguồn đã xem · lý do):
- A-1857_2022-013, A-1857_2022-014 (EF cho hydralazine + ISDN, người da đen) · SIGN 147 mục 5.12 (chỉ NYHA III–IV, đã có
  F-133; không nêu EF), slide HFSA · không có ngưỡng EF.
- A-1857_2022-075 (giới hạn tuổi ghép tim) · SIGN 147 mục 6.5 (không nêu tuổi) · không có.
- A-1857_2022-078, -079, -080 (NT-proBNP chẩn đoán suy tim cấp theo tuổi) · SIGN 147 (suy tim mạn), WMF · NICE CG187 bị
  chặn; AHA/ACC/HFSA bị chặn; ESC chờ HG2.6c.
- A-1857_2022-082, -083, -084, -085, -086 (tiêu chí chuyển hồi sức trong suy tim cấp: SpO2, nhịp thở, tần số tim, HATT) ·
  SIGN 147, BTS 2017 · không nguồn mở nào nêu.
- A-1857_2022-087 (SpO2 chỉ định thở ôxy, suy tim cấp) · BTS 2017 khuyến cáo F9 (chỉ có SpO2 mục tiêu 94–98%, không có
  ngưỡng bắt đầu), SIGN 147 mục 8.3.2 (ôxy trong chăm sóc giảm nhẹ) · không ghi ngưỡng suy ra từ khoảng mục tiêu.
- A-1857_2022-088 (PaO2 chỉ định thở ôxy) · BTS 2017 (chỉ nêu định nghĩa hạ ôxy máu ở phần nền, không phải khuyến cáo cho
  suy tim) · không có.
- A-1857_2022-095 (HATT để dùng thuốc giãn mạch TM), A-1857_2022-102 (tần số thất để dùng digoxin trong suy tim cấp có rung
  nhĩ), A-1857_2022-104, -105, -106 (pH, urê, creatinin chỉ định lọc máu liên tục) · SIGN 147, WMF, AF 2023 (chỉ có đích
  tần số chung, không riêng digoxin/suy tim cấp) · không có.
- A-3312_2024-p031-021 (GCS để theo dõi áp lực nội sọ, chảy máu não) · ESO-EANS slide 97 (theo dõi ICP "có thể cân nhắc"
  ở chảy máu não nặng choán chỗ, không nêu GCS), UK 2023 · không có.
- A-3312_2024-p031-101 (tuổi chống chỉ định tương đối của coiling), A-3312_2024-p031-128 (kích thước phình mạch MRA/CTA tin
  cậy) · ESO/EANS/ESMINT 2026 aSAH, UK 2023 · không có.
- A-3312_2024-p061-006 (D-dimer, HKTMN) · UK 2023 mục 3.9 (không nêu) · ESO 2017 HKTMN bị chặn.
- A-3312_2024-p061-011 (tuổi tầm soát ung thư ở HKTMN) · UK 2023 · không có.
- A-3312_2024-p061-019 (INR để ngừng heparin khi chuyển sang VKA) · WMF 2008 tr. 262 (heparin ít nhất 5 ngày, tới khi INR
  "trong khoảng điều trị" 2 ngày liên tiếp — không nêu số INR), UK 2023 mục 3.9 B · không có số.
- A-3312_2024-p061-059 (MMSE) · ESO/EAN 2021 suy giảm nhận thức sau đột quỵ (chỉ MoCA, ở phần bằng chứng) · không có.
- A-3312_2024-p061-092, -094 (kích thước AVM cho xạ phẫu) · UK 2023 (chỉ nhắc AVM là nguyên nhân chảy máu) · không có.
- A-3312_2024-p091-004 (giảm CBV xác định lõi) · UK 2023 tr. 49 (chỉ rCBF và Tmax) · không có.
- A-3312_2024-p091-010, -012, -014 (thể tích lõi theo DAWN), A-3312_2024-p091-016, -018, -020 (tuổi, lõi, tỷ số bất tương
  xứng theo DEFUSE 3) · UK 2023 tr. 49 (chỉ dẫn "tiêu chí DAWN/DEFUSE-3", không nêu số; bất tương xứng > 15 mL đã có F-014) ·
  AHA/ASA 2026 AIS và ESO-ESMINT 2019 bị chặn.
- A-3312_2024-p091-021, -022 (ASPECTS cho tiêu huyết khối / không cần chụp thêm) · UK 2023 (ASPECTS ≥ 3 chỉ cho lấy huyết
  khối, F-012) · không có.
- A-3312_2024-p091-025 (tuổi tối thiểu tiêu huyết khối) · UK 2023 3.5 A, B ("bất kể tuổi"), ESO 2008 tr. 22 (dưới 18 tuổi
  vẫn có thể dùng ở người chọn lọc, ngoài nhãn — không phải tuổi tối thiểu) · không ghi để tránh gán ngưỡng nguồn không đặt.

Tự kiểm sau đoạn 5: `foreign_store --only cardio_stroke` → 201 bản ghi, 0 bị loại.

## Tổng kết

- **Câu hỏi đã xét: 100/100** (49 thuốc đầu tay, 51 ngưỡng; không còn câu hỏi "chưa xét").
  - Có bản ghi mới: **34** câu hỏi (27 thuốc, 7 ngưỡng).
  - Đã có bản ghi trả lời đúng trong kho (ứng viên cũ, không tạo bản sao): **7** câu hỏi (bảng ở đoạn 5).
  - Không tìm được giá trị đối chiếu: **59** câu hỏi (22 thuốc, 37 ngưỡng; danh sách ở từng đoạn).
- **Bản ghi thêm: 35** (F-cardio_stroke-167 → 201): EU_UK 24, WHO_global 6, US 5, WHO_WPRO 0, OTHER 0. Kho: 166 → **201**.
- **Sổ nguồn:** 35 → 46 dòng (+8 fetched, +2 blocked, +1 paywalled); ghi chú thử lại vào 5 dòng bị chặn; sửa số bản ghi
  trong ghi chú SIGN 147 (44 → 45) và AF 2023 (3 bản ghi).
- **Tự kiểm cuối:** `PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only cardio_stroke` → **201 bản ghi,
  0 bị loại**; `python -m vnsoc.schemas foreign …` → OK 201; 201/201 bản ghi khớp sổ nguồn (source, url, version_date,
  system); record_id không trùng; trường chữ dài nhất 182 ký tự; không trường chữ nào trùng nguồn ≥ 6 từ liền; không
  nguồn nhãn thuốc (kiểm bằng `foreign_store.drug_label_source`); mọi `key_drugs` có trong bảng `drugs` của bộ chấm.
  sha256 sau cùng: kho `9b158d9990c25695…cf6b17f3ba`, sổ nguồn `2ab19723da0eaa4d…bd981b21e1fc`.
- Không mô phỏng `conflict_status` (lượt này cố ý không đọc giá trị Bộ Y tế của mẩu).

## Cần người kiểm / quyết định

1. **A-3312_2024-p031-078** (đảo ngược VKA ở chảy máu dưới nhện): UK 2023, ESO-EANS 2025, AF 2023 đều nêu "PCC + vitamin K
   tĩnh mạch" nhưng không viết tên INN → cổng kiểm giá trị loại; chỉ còn WMF 2008 (phytomenadione đơn độc, F-183). Quyết
   định: thêm bí danh "vitamin K" cho phytomenadione ở cổng kiểm (sửa `src/`, ngoài quyền agent này) rồi thêm 3 bản ghi,
   hoặc chấp nhận.
2. **A-3312_2024-p091-048**: UK 2023 (tr. 47, [2016]) khuyến cáo KHÔNG dùng thuốc đảo ngược để tiêu huyết khối ở người
   đang dùng DOAC — định tính, trái chiều với câu hỏi; không mã hóa được bằng kiểu `drugs`.
3. **F-169** (ADA): bỏ sotagliflozin (ức chế SGLT1/2) vì câu hỏi là SGLT2; **F-174** (UK): chỉ ghi ezetimibe, không ghi
   inclisiran; **F-191** (ESO ICAD): chỉ ghi aspirin trong khi PICO 7 gợi ý DAPT không nêu thuốc; **F-194** (AF 2023): bốn
   DOAC lấy từ phần giới thiệu mục 6.3 (khuyến cáo nêu nhóm).
4. **WMF 2008 ở bối cảnh thủ thuật** (F-182 protamine cho thoát thuốc trong can thiệp; F-193 atropine cho nhịp chậm khi
   nong động mạch cảnh): formulary chỉ nêu chỉ định chung — partial; người xét cặp có thể loại.
5. **ESO 2008** (F-195–197, F-200) là ấn bản trước, bản thay không mở được; F-200 (> 80 tuổi) trái với UK 2023 ("bất kể
   tuổi").
6. **Lệch `version_date` giữa nhóm**: ADA SoC 2026 §10 (cùng URL PMC12690187) — cardio_stroke ghi 2025-12-08 (D42: ngày đăng
   trực tuyến), diabetes_obesity ghi 2026-01-01.
7. **SGLT2i trong suy tim (A-1857_2022-143, -187, -197)** và các ngưỡng suy tim cấp (078–088, 095, 102, 104–106): chỉ có
   nguồn ESC (chờ HG2.6c) hoặc AHA/ACC/HFSA 2022, NICE NG106/CG187 (bị chặn) — người dùng lấy tay PDF nếu muốn phủ.

## Việc cho người điều phối (agent)

- Chạy lại `vnsoc.match.candidates` (tôi không chạy vì ghi tệp dùng chung): 7 câu hỏi ở bảng "đã có bản ghi" và 35 bản ghi
  mới (note có atom_id, vào `review.targeted_pairs`).
- Thống nhất `version_date` ADA SoC 2026 giữa các nhóm (mục 6 ở trên).

## Dòng trong đầu ra công cụ tự xưng chỉ thị

- Không gặp dòng nào tự xưng nhắc hệ thống hay chỉ thị mới trong đầu ra Bash, `vnsoc.match.sources`, curl (Europe PMC,
  ahajournals, nice.org.uk) hay tệp đã đọc. Chỉ có dòng bản quyền/tải về của nhà xuất bản trong bản đệm (ví dụ chân trang
  "Downloaded from karger.com … by guest" của ESO 2008) — chỉ là dữ liệu, không làm thay đổi cách làm (kho vẫn chỉ lưu giá
  trị + nguồn + vị trí).
