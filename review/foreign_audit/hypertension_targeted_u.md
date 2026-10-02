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
