# Thu thập có đích vòng 2 (_u) — nhóm `hypertension`

- **Ngày:** 2026-10-02 · **Người làm:** agent AI (counterpart-matcher), không phải bác sĩ hay người.
- **Đầu vào:** `logs/wf/collect/hypertension_targets_u.md` (100 câu hỏi; danh sách không kèm giá trị Bộ Y tế). Đọc thêm `review/foreign_audit/hypertension_update.md` (nguồn đã có/bị chặn) và lý do loại cặp trong `data/interim/match_parts/foreign__*` (đã che mọi chữ số trước khi đọc, để không thấy giá trị Bộ Y tế).
- **Ràng buộc người điều phối:** không thêm bản ghi ESC/ESH (HG2.6c); không dùng nhãn thuốc (FDA PI, DailyMed, EMA SmPC — D41(1)): không bản ghi nào trong lượt này lấy từ nhãn thuốc; mỗi lựa chọn thuốc tương đương là một mục `drugs`, chữ `text` của một mục chỉ nêu thuốc của mục đó; note ghi atom_id đầy đủ; không sửa F-hypertension-122; không commit.
- **Tệp đã ghi:** `data/interim/foreign_parts/hypertension.jsonl` (nối thêm từ F-hypertension-242), `data/interim/foreign_sources/hypertension.jsonl` (nối thêm), báo cáo này. Tệp tạm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_u__hypertension/` (bản sao hai tệp trước khi sửa, script dựng/kiểm bản ghi).
- **Phát hiện chung (quan trọng cho người điều phối):** `data/interim/match_candidates.jsonl` được tạo lúc 07:00, TRƯỚC khi bản cập nhật kho (12:48) thêm F-hypertension-173 → 241 (ISSHP 2021, ACOG) và sửa đơn vị F-108/109/135 ('hour'→'h'), F-147/148/149 ('mg/24h'→'mg/day'), F-150/151 ('ratio'→'index'), F-172 ('factor'→'index'). Vì vậy nhiều câu hỏi trong danh sách thực ra đã có bản ghi trả lời đúng trong kho nhưng chưa từng được ghép. Theo yêu cầu "không chép lại bản ghi đã có", tôi KHÔNG tạo bản sao; các cặp này được liệt kê ở mục *Bản ghi đã có trả lời câu hỏi* để người điều phối chạy lại bước ứng viên (hoặc đưa vào match_suggest). Note của các bản ghi cũ không có atom_id nên cơ chế `targeted_pairs` không tự bắt được chúng.

## Đoạn 1 — thuốc đầu tay (first_line/drugs): 19 câu hỏi

Bản ghi thêm: F-hypertension-242 → 258 (17 bản ghi: WHO_global 9, OTHER 7, US 1).

| record_id | hệ | nguồn · vị trí | giá trị (mỗi mục một lựa chọn) | câu hỏi |
|---|---|---|---|---|
| F-242 | WHO_global | WHO 2011 TSG/SG, Rec 12 (PDF tr.31) | magnesium sulfate | A-1154_2024-087 |
| F-243 | WHO_global | WHO 2011, Rec 13 (PDF tr.31) | magnesium sulfate | A-1154_2024-221 |
| F-244 | WHO_global | MCPC 2017 tr. S-58 (PDF 202); có từ MCPC 2003 | magnesium sulfate | A-1154_2024-087, A-1154_2024-221 |
| F-245 | OTHER | ISSHP 2021 Rec 29 (partial: ISSHP không chia TSG nặng) | magnesium sulfate | A-1154_2024-087 |
| F-246 | OTHER | ISSHP 2021 Rec 28 | magnesium sulfate | A-1154_2024-221 |
| F-247 | WHO_global | MCPC 2007 Box S-4 (partial: "khi không có" magie, không phải chống chỉ định; MCPC 2017 đã bỏ; có từ 2003) | diazepam | A-1154_2024-103 |
| F-248 | WHO_global | MCPC 2017 Box S-5 (PDF 204); có từ 2003 | calcium gluconate | A-1154_2024-132 |
| F-249 | WHO_global | MCPC 2017 tr. S-58 (PDF 202, 294); có từ 2003 ('frusemide') | furosemide | A-1154_2024-157 |
| F-250 | WHO_global | MCPC 2017 tr. S-63–64 (PDF 207–208) | betamethasone; dexamethasone | A-1154_2024-247 |
| F-251 | WHO_global | WHO 2021 aspirin, Table 1 (PDF 9, 20) | aspirin | A-1154_2024-368 |
| F-252 | US | USPSTF 2021, Recommendation Summary | aspirin | A-1154_2024-368 |
| F-253 | OTHER | ISSHP 2021 Rec 18 | aspirin | A-1154_2024-368 |
| F-254 | OTHER | GINA 2026 Box 4-4/4-7/4-8B (Track 1 bậc 1–2, AIR-only) | budesonide+formoterol; beclometasone+formoterol | A-5904_2019-p035-117, A-5904_2019-p035-123 |
| F-255 | WHO_global | WHO PEN 2020, quản lý hen, bước 1 (PDF 40) | salbutamol | A-5904_2019-p035-117 |
| F-256 | OTHER | GINA 2026 (Track 1 bậc 3, MART liều thấp) | budesonide+formoterol; beclometasone+formoterol | A-5904_2019-p035-133 |
| F-257 | OTHER | GINA 2026 Box 4-13 hàng Step 2 | budesonide+formoterol; beclometasone+formoterol (chỉ dùng khi cần) | A-5904_2019-p035-154 |
| F-258 | OTHER | GINA 2026 Box 9-2 (partial: GINA không chia vùng màu) | prednisolone; prednisone | A-5904_2019-p035-180 |

Không tạo bản ghi (atom_id · nguồn đã xem · lý do):
- A-1154_2024-127 · MCPC 2017 Box S-5, ISSHP 2021 Table 9 · WHO: nhịp thở < 16/phút thì chỉ hoãn/ngưng magie, thuốc giải độc chỉ nêu khi ngừng thở; ISSHP đã có F-hypertension-223 (calcium gluconate khi ngộ độc rõ, ví dụ nhịp thở < 12/phút) — xem mục bản ghi đã có.
- A-1154_2024-227 · MCPC 2017/2007/2003, WHO 2011, ISSHP 2021 · không nguồn nào nêu thuốc an thần cho sản phụ sản giật kích động (MCPC chỉ ghi không dùng an thần ở TSG nhẹ).
- A-1154_2024-234 · MCPC 2017, WHO 2011, ISSHP 2021 · không nêu thuốc chống co giật khi không đáp ứng magie sulfat (phenytoin của MCPC thuộc mục động kinh, khác quần thể); ACOG PB 222 (có thể có nội dung này) chỉ cho thành viên.
- A-5904_2019-p035-119 · GINA 2026 Track 2 bậc 1, WHO PEN 2020 · GINA chỉ nêu nhóm "ICS liều thấp mỗi lần dùng SABA" (hoặc ICS-SABA phối hợp), không nêu INN; tự chọn INN sẽ tạo xung đột giả. PEN không có lựa chọn này.
- A-5904_2019-p035-127 · GINA 2026 Track 2 bậc 2 + "other controller options" · chỉ nêu nhóm thuốc (ICS liều thấp duy trì, LTRA, ICS mỗi lần dùng SABA).
- A-5904_2019-p035-138 · GINA 2026 Track 2 bậc 3 · GINA liệt kê mọi chế phẩm ICS-LABA được phép (7 tổ hợp) kèm thuốc cắt cơn SABA/ICS-SABA; đây là danh mục chế phẩm, không phải lựa chọn ưu tiên, mã hóa thành mục sẽ tạo xung đột giả.
- A-5904_2019-p035-155 · GINA 2026 Box 4-13 · không có hàng hạ bậc cho phác đồ LTRA + ICS-formoterol cắt cơn.
- WHO PEN 2020 bậc 2–3 (beclometasone hít): lớp chữ của trang PDF mã hóa lệch (chữ dịch 3 ký tự), mã kiểm bằng chứng không đọc được nên không ghi (đã đối chiếu bằng ảnh trang).

## Đoạn 2–5 — ngưỡng, đích, thời gian (làm 2/10, chưa kịp ghi vào báo cáo khi bị ngắt; ghi bổ sung 8/10)

Bản ghi thêm: F-hypertension-259 → 286 (28 bản ghi: WHO_global 14, OTHER 11, US 3). Đối chiếu lại ngày 8/10 với `foreign_parts` và các tệp đoạn trong thư mục tạm của lượt trước (`seg2.py`–`seg5.py`).

| record_id | hệ | nguồn · vị trí | giá trị | câu hỏi |
|---|---|---|---|---|
| F-259 | WHO_global | MCPC 2017 tr. S-50–51 | HATT ≥ 140 mmHg | A-1154_2024-001 |
| F-260 | WHO_global | MCPC 2017 tr. S-50–51 | HATTr ≥ 90 mmHg | A-1154_2024-002 |
| F-261 | US | USPSTF 2023 (sàng lọc), partial | HATT ≥ 140 mmHg | A-1154_2024-001 |
| F-262 | US | USPSTF 2023 (sàng lọc), partial | HATTr ≥ 90 mmHg | A-1154_2024-002 |
| F-263 | WHO_global | MCPC 2017 tr. S-70 | ≥ 160/110 (bắt đầu thuốc sau sinh) | A-1154_2024-025, A-1154_2024-311 |
| F-264 | WHO_global | MCPC 2017 Bảng S-12, tr. S-56 | < 160/110 (TSG nhẹ: không dùng thuốc chống co giật) | A-1154_2024-076 |
| F-265 | WHO_global | MCPC 2017 tr. S-65 | ≥ 37 tuần | A-1154_2024-161 |
| F-266 | WHO_global | MCPC 2017 Bảng S-12, partial | > 20 tuần | A-1154_2024-204 |
| F-267 | WHO_global | MCPC 2017 tr. S-66–67 | ≥ 160/110 | A-1154_2024-267 |
| F-268 | WHO_global | MCPC 2017 tr. S-146, partial | < 32 tuần | A-1154_2024-292 |
| F-269 | OTHER | FIGO 2019 | CRL 42–84 mm | A-1154_2024-344 |
| F-270 | US | USPSTF 2021 Table 1 | ≥ 1 yếu tố nguy cơ cao | A-1154_2024-365 |
| F-271 | OTHER | ISSHP 2021 tr.6, partial | sFlt-1/PlGF > 38 | A-1154_2024-394, A-1154_2024-396 |
| F-272 | OTHER | ISSHP 2021 tr.6, partial | sFlt-1/PlGF ≤ 38 | A-1154_2024-393, A-1154_2024-395 |
| F-273 | OTHER | ISSHP 2021 tr.4 | PCR ≥ 0,3 | A-1154_2024-035 |
| F-274 | OTHER | GINA 2026 Box 1-2 | PEF tăng ≥ 20% | A-5904_2019-p035-107 |
| F-275 | OTHER | GINA 2023 Box 3-6 (ấn bản lưu trữ) | < 2 lần/tháng | A-5904_2019-p035-116 |
| F-276 | OTHER | GINA 2023 Box 3-6 (ấn bản lưu trữ) | ≥ 2 lần/tháng | A-5904_2019-p035-122 |
| F-277 | OTHER | GINA 2026 Box 4-4 | ≥ 1 lần/tuần | A-5904_2019-p035-132 |
| F-278 | OTHER | GINA 2026 tr.80 | 2–3 tháng | A-5904_2019-p035-144 |
| F-279 | OTHER | GINA 2026 Box 9-2, partial | 2–3 ngày | A-5904_2019-p035-168 |
| F-280 | WHO_global | PCPNC 2015 B14, partial | diazepam (thuốc) | A-1154_2024-103 |
| F-281 | WHO_global | PCPNC 2015 B14, partial | HATTr khoảng 90 mmHg | A-1154_2024-073, A-1154_2024-219 |
| F-282 | WHO_global | MCPC 2007 tr. S-46 (có từ 2003), partial | HATTr 90–100 mmHg | A-1154_2024-073, A-1154_2024-219 |
| F-283 | WHO_global | MCPC 2017 Box S-4 | mỗi 4 giờ | A-1154_2024-095 |
| F-284 | WHO_global | MCPC 2017 tr. S-70, partial | 1–2 tuần sau khi ra viện | A-1154_2024-029 |
| F-285 | OTHER | ISH 2020, bộ slide chính thức tr.71 | 37 tuần | A-1154_2024-020 |
| F-286 | WHO_global | MCPC 2007 (có từ 2003), partial | HATTr 90–100 mmHg | A-1154_2024-271 |

## Đoạn 6 — 8/10/2026, làm tiếp: 53 câu hỏi còn lại của `hypertension_targets_u_rest.md`

- **Đầu vào:** `logs/wf/collect/hypertension_targets_u_rest.md` (60 câu hỏi). Bỏ qua 7 câu thuốc đã xét ở Đoạn 1 (A-1154_2024-127, -227, -234, A-5904_2019-p035-119, -127, -138, -155); xét 53 câu về ngưỡng, đích và thời gian. Người làm: agent AI (counterpart-matcher), không phải bác sĩ.
- **Cách làm:** đọc lý do loại cặp trong `data/interim/match_parts/foreign__*` (đã che mọi chữ số), rồi tìm trong các bản đệm đã băm: MCPC 2017/2007/2003, WHO 2011, WHO 2018 (THA nặng), WHO 2020 (THA không nặng), WHO 2018 (can thiệp hay theo dõi), PCPNC 2015, ISSHP 2021, ISH 2020 (slide), USPSTF 2021/2023, ACOG PA 2021 (aspirin) và PA 2022 (CHAP), JNC 7, thông cáo AHA 2025, trang ACC 2025, FIGO 2019. Tải mới: WHO *Managing eclampsia* module 5 (2008). Thử lại NICE: vẫn 403. Tệp tạm ở `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_u2__hypertension/`: bản sao hai tệp trước khi sửa, `build.py`, `seg6.py` và danh sách lý do loại đã che số.
- **Bản ghi thêm:** F-hypertension-287 → 288 (2 bản ghi: US 1, OTHER 1). Không có bản ghi ESC/ESH, không dùng nhãn thuốc, không sửa F-hypertension-122.

| record_id | hệ | nguồn · vị trí | giá trị | câu hỏi |
|---|---|---|---|---|
| F-287 | US | ACOG/SMFM Practice Advisory 12/2021 (tái khẳng định 10/2022), mục *Updated ACOG and SMFM recommendation* | ≥ 2 yếu tố nguy cơ trung bình (nguồn ghi "more than one"; vì là số nguyên nên tương đương) | A-1154_2024-357, A-1154_2024-366 |
| F-288 | OTHER | ISH 2020, bộ slide chính thức, *Management (1)* (PDF tr.69), partial | > 140/90 mmHg (nhánh THA thai kỳ hoặc tổn thương cơ quan đích dưới lâm sàng; > 150/95 cho mọi phụ nữ khác) | A-1154_2024-070 |

Ghi chú cho F-288: slide ISH liệt kê TSG tách khỏi THA thai kỳ và không nêu riêng ngưỡng khởi trị cho TSG. Việc áp nhánh > 140/90 cho TSG là suy luận (TSG có tổn thương cơ quan), nên để partial. Người duyệt cặp có thể loại nếu thấy suy luận này chưa đủ.

### Bản ghi đã có trả lời câu hỏi (không tạo bản sao; cần ghép lại)

Các bản ghi dưới đây trả lời đúng câu hỏi nhưng chưa từng được ghép. Lý do: chúng được thêm hoặc sửa đơn vị sau khi `match_candidates.jsonl` được tạo (7:00 ngày 2/10), và note không có atom_id nên `targeted_pairs` không tự bắt được. Ngày 8/10 đã kiểm bằng `batched_pairs(logs/wf/review)`: chưa cặp nào trong số này từng vào lô duyệt. Đề nghị người điều phối chạy lại bước ứng viên hoặc đưa các cặp này vào `match_suggest`.

| câu hỏi | bản ghi đã có | ghi chú |
|---|---|---|
| A-1154_2024-127 | F-223 (ISSHP) | calcium gluconate khi ngộ độc magie (từ Đoạn 1) |
| A-1154_2024-034 | F-147 (WHO), F-148 (JNC 7), F-149 (USPSTF), F-189 (ISSHP, g/day) | protein niệu 24 giờ; đơn vị được sửa 'mg/24h'→'mg/day' sau lượt ứng viên |
| A-1154_2024-037 | F-191 (ISSHP) | tiểu cầu < 150.000/µL, tiêu chuẩn chẩn đoán |
| A-1154_2024-038 | F-192 (ISSHP) | creatinin ≥ 90 µmol/L |
| A-1154_2024-039 | F-194 (ISSHP) | ALT/AST > 40 U/L |
| A-1154_2024-043 | F-193 (ISSHP), partial | creatinin ≥ 1 mg/dL; Table 1: TSG trên nền THA mạn = rối loạn cơ quan mới "as above" |
| A-1154_2024-070 | F-195 (ISSHP) | ≥ 140/90 (ngoài F-288 mới) |
| A-1154_2024-166 | F-230 (ISSHP) | tiểu cầu < 50 × 10^9/L, chỉ định sinh |
| A-1154_2024-170 | F-231 (ISSHP) | INR > 2, chỉ định sinh |
| A-1154_2024-357, A-1154_2024-366 | F-172 (USPSTF), F-209 (ISSHP) | ≥ 2 yếu tố nguy cơ trung bình (ngoài F-287 mới) |
| A-1154_2024-013, A-1154_2024-078 | F-197 (ISSHP) | HATTr đích 85 mmHg |
| A-1154_2024-027 | F-198 (ISSHP) | HATTr đích 85 mmHg sau sinh |
| A-1154_2024-004, A-1154_2024-032 | F-108 (USPSTF), F-109 (WHO), F-187 (ISSHP) | ≥ 4 giờ; đơn vị được sửa 'hour'→'h' sau lượt ứng viên |
| A-1154_2024-091 | F-135 (WHO), F-220 (ISSHP) | 24 giờ sau sinh hoặc sau cơn giật cuối |
| A-1154_2024-030 | F-233 (ISSHP), partial | đánh giá lại 3 tháng sau sinh; Rec 39: chuyển khám nếu THA còn |

Có thể dùng nhưng chưa chắc (người duyệt cặp quyết định):
- A-1154_2024-397 ↔ F-272. ISSHP tr.7: mất cân bằng tạo mạch có giá trị tiên đoán âm cao để loại trừ TSG trong 7 ngày; ngưỡng ví dụ 38 nằm ở tr.6 và không chia theo tuổi thai.
- A-1154_2024-398 ↔ F-271. Ngưỡng > 38 thuộc mục chẩn đoán; ISSHP không nêu dự báo trong 4 tuần.
- A-1154_2024-287 ↔ F-194. > 40 U/L là ngưỡng tổn thương gan của TSG; ISSHP coi HELLP là biểu hiện của TSG nhưng không định nghĩa ngưỡng HELLP.

### Không tạo bản ghi (atom_id · nguồn đã xem · lý do)

Câu hỏi kiểu bp (HATT/HATTr) không ghi được khi nguồn chỉ nêu một thành phần HA, hoặc khi hai số không đứng ở dạng "HATT/HATTr" (mã kiểm bp tìm chuỗi "sys/dia").

- A-1154_2024-008 · PCPNC 2015 tr.44, MCPC 2017 tr. S-55, ISH 2020 slide tr.70 · PCPNC chỉ có HATTr (≥ 90 ở hai lần đo; còn tăng sau 1 tuần thì chuyển viện). MCPC không có ngưỡng chuyển tuyến bằng số cho THA thai kỳ. ISH: HATT ≥ 170 hoặc HATTr ≥ 110 thì nhập viện ngay, nhưng hai số đứng tách nên mã kiểm bp không xác nhận. NICE NG133 bị chặn.
- A-1154_2024-028 · ISSHP 2021 tr.11, MCPC 2017 tr. S-70, MCPC 2007 tr.149 · ISSHP chỉ có thuật toán CHIPS trước sinh (giảm/ngưng khi HATTr ≤ 80, chỉ HATTr). MCPC 2017 không nêu. MCPC 2007 chỉ nêu HATTr, cho TSG nặng.
- A-1154_2024-040 · ISSHP 2021 tr.5, MCPC 2017 Bảng S-12, USPSTF 2021/2023 · ISSHP chỉ nêu giá trị tuyệt đối. "> 2 lần bình thường" của MCPC là dấu hiệu TSG nặng, cùng vai trò với F-152/153 vốn đã bị loại cho câu hỏi chẩn đoán. USPSTF chỉ nêu định tính.
- A-1154_2024-051 · PCPNC 2015 B14, MCPC 2017 tr. S-60, ISH 2020 slide tr.69 · PCPNC chỉ có HATTr > 110. Mốc ≥ 160/110 của MCPC là ngưỡng TSG nặng (F-116 đã bị loại vì khác quần thể). Ngưỡng ISH là ngưỡng khởi trị duy trì, không phải dùng thuốc trước chuyển tuyến.
- A-1154_2024-110, -111, -113, -115 · MCPC 2017/2007/2003, WHO 2011, ISSHP 2021, WHO module *Managing eclampsia* 2008 · không nguồn mở nào nêu nồng độ magie huyết thanh hay chỉnh liều theo nồng độ (WHO theo dõi bằng nhịp thở, phản xạ, lượng nước tiểu). ACOG PB 222 chỉ cho thành viên.
- A-1154_2024-165 · ISSHP 2021 Rec 30, tr.7 · chỉ định sinh có phù phổi nhưng không có ngưỡng SpO2. "SpO2 < 90%" ở tr.7 là định nghĩa biến cố bất lợi (fullPIERS), không phải chỉ định sinh.
- A-1154_2024-168 · ISSHP 2021 Rec 30, tr.7; MCPC 2017 · ISSHP ghi "creatinin bất thường và tăng dần" (định tính). Mốc creatinin > 150/200 µmol/L ở tr.7 là định nghĩa biến cố bất lợi.
- A-1154_2024-175 · ISSHP 2021 tr.6, tr.8; MCPC 2017 · ISSHP khuyến cáo không dùng trắc đồ sinh vật lý; MCPC không nêu.
- A-1154_2024-186, -187 · ISSHP 2021 tr.11, tr.16; MCPC 2017 tr. S-70; MCPC 2007 tr.149 · ISSHP chỉ có thuật toán CHIPS dựa trên HATTr (≤ 80); sau sinh giữ đích như trước sinh. MCPC 2007 tiếp tục thuốc khi HATTr ≥ 110 (chỉ HATTr). NICE bị chặn.
- A-1154_2024-232, -233 · MCPC 2017/2007, WHO 2011, ISSHP 2021, PCPNC 2015 · chỉ nêu liều magie bổ sung khi co giật tái phát (F-136); không có mốc thời gian hay số lần tái phát để đổi thuốc.
- A-1154_2024-255 · MCPC 2017 tr. S-57, S-62; ISSHP 2021 Rec 30, Table 10 · sản giật phải sinh trong 12 giờ kể từ cơn giật và là chỉ định sinh ở mọi tuổi thai; không có mốc tuổi thai.
- A-1154_2024-281 · ISSHP 2021 Rec 39–40, MCPC 2017 · không nguồn nào nêu ngưỡng HA để chuyển khám tim mạch lúc 6–8 tuần sau sinh. ISSHP: chuyển khám nếu THA còn lúc 3 tháng nhưng không nêu số; HA ≥ 120/80 lúc 6 tháng chỉ để bàn thay đổi lối sống.
- A-1154_2024-284, -285, -286, -287, -288 · ISSHP 2021, MCPC 2017, USPSTF 2023, ISH 2020 slide · HELLP chỉ được mô tả định tính (tan máu, men gan tăng, tiểu cầu giảm). ACOG PB 222 chỉ cho thành viên.
- A-1154_2024-297, -298 · ISSHP 2021 Rec 30, ISH 2020 slide tr.71, MCPC 2017 tr. S-66 · với HELLP chỉ nêu đẩy nhanh cuộc sinh hoặc chuyển tuyến; không có mốc tuổi thai.
- A-1154_2024-397, -398 · ISSHP 2021 tr.6–7, FIGO 2019 · không có điểm cắt riêng cho dự báo ngắn hạn (xem F-271/272 ở trên). NICE DG49 (có điểm cắt Elecsys) bị chặn 403.
- A-1154_2024-012, -026, -077, -279 · ISSHP 2021 Rec 24, 35; WHO 2018/2020; MCPC 2017; ACOG PA 2022 (CHAP); thông cáo AHA 2025 · ISSHP chỉ đặt đích HATTr 85 (đã có F-197/198, kiểu num). WHO không nêu đích duy trì. ACOG ghi rõ CHAP không xác lập HA đích. NICE bị chặn.
- A-1154_2024-016, -268 · MCPC 2017/2007/2003, WHO 2011/2018/2020, PCPNC 2015, ISSHP 2021, ISH 2020 slide, JNC 7, USPSTF · không nguồn mở nào nêu mức hạ HA động mạch trung bình (%).
- A-1154_2024-145 · MCPC 2017 tr. S-62, JNC 7 tr.52, PCPNC 2015 B14 · MCPC: hạ HA về mức không nặng (< 160/110) rồi chuyển sang thuốc uống. Giá trị này đã có trong F-124, nhưng cặp F-124 với câu này đã bị người duyệt loại (ngưỡng chuyển thuốc, không phải đích). JNC 7 (HATTr 95–105 trước khi khởi phát chuyển dạ) và PCPNC (HATTr khoảng 90) chỉ có HATTr.
- A-1154_2024-270 · MCPC 2007, ISSHP 2021 · chỉ có khoảng HATTr (F-286, F-197); không nguồn nào nêu khoảng HATT cần duy trì.
- A-1154_2024-022 · MCPC 2017 tr. S-70, ISSHP 2021 Rec 33, PCPNC 2015 · không nêu số ngày đo HA 2 lần/ngày sau sinh. "Đo HA 2 lần/ngày" trong MCPC 2007 áp cho TSG nhẹ nằm viện trước sinh, khác quần thể. NICE bị chặn.
- A-1154_2024-108 · MCPC 2017/2007/2003, WHO 2011, PCPNC 2015, ISSHP 2021 · không nguồn nào dùng amobarbital (WHO thay magie bằng diazepam: F-247, F-280).

### Nguồn bị chặn hoặc trả phí (đã ghi sổ nguồn)
- NICE NG133 (trang Recommendations và bản PDF) và NICE DG49 trả 403 ngày 8/10/2026. DG49 là dòng mới trong sổ; NG133 đã có dòng `blocked` từ trước.
- Vẫn bị chặn như ghi trong `hypertension_update.md`: ACOG PB 222 và PB 203 (chỉ cho thành viên), toàn văn ISH 2020, toàn văn AHA/ACC 2025, ISSHP 2018. ESC/ESH: không thêm bản ghi (chờ HG2.6c).
- Nguồn mới tải nhưng không lấy giá trị: WHO *Managing eclampsia* module 5 (2008, sha 35053155afb8), đã ghi sổ với status `fetched`.

### Tự kiểm và ghi chú kỹ thuật
- `python -m vnsoc.match.foreign_store --only hypertension` → 298 bản ghi (kể cả `pilot__hypertension.jsonl`). Lần chạy ngay sau khi nối F-287/288 (khoảng 03:17 ngày 8/10): **0 bị loại**. Lúc 03:18 có người sửa (chưa commit) `src/vnsoc/match/sources.py` và `src/vnsoc/extract/pilot_merge.py`: cổng kiểm mới bỏ số trang `[[page N]]` khi tìm bằng chứng. Chạy lại lúc 03:25 thì có **1 bị loại: F-pilot-htn-04-1** (nằm trong `pilot__hypertension.jsonl`, nguồn là slide ESC 2024; không thấy '120', '129'). Lượt này không đụng tới bản ghi đó. Cả 288 bản ghi của `hypertension.jsonl`, gồm F-287/288, đều qua cổng mới. Mã của lượt này còn kiểm thêm: atom_id trong note khớp danh sách câu hỏi và note không quá 200 ký tự.
- Có một lần `sources fetch` báo `PermissionError` khi thay `data/cache/foreign/index.json` (một agent khác đang ghi cùng lúc). Chạy lại thì được; chỉ mục không hỏng.
- Không có dòng nào trong đầu ra công cụ tự xưng là nhắc hệ thống hay chỉ thị mới.

## Tổng kết cả vòng _u (100 câu hỏi)
- **Đã xét: 100/100** (Đoạn 1–5 ngày 2/10: 47 câu; Đoạn 6 ngày 8/10: 53 câu).
- **Bản ghi mới F-hypertension-242 → 288: 47 bản ghi.** Theo hệ: WHO_global 23, OTHER 19 (ISSHP, GINA, FIGO, ISH), US 5, EU_UK 0, WHO_WPRO 0. Có 43 câu hỏi có ít nhất một bản ghi mới nêu atom_id.
- **Chỉ có bản ghi cũ trả lời (chưa ghép): 15 câu** (xem bảng *Bản ghi đã có*).
- **Không tìm được: 42 câu** (6 ở Đoạn 1, 36 ở Đoạn 6). Trong số này có 3 câu có thể ghép partial với bản ghi cũ (A-1154_2024-397, -398, -287).
- **Nguồn bị chặn:** NICE NG133/DG49 (403), ACOG PB 222/203 (trả phí), toàn văn ISH 2020 và AHA/ACC 2025 (403), ESC/ESH (tạm dừng theo HG2.6c).
