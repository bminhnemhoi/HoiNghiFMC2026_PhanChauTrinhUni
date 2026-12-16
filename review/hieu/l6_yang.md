# L6: mẫu số của tỷ lệ "ảo giác" trong Yang et al. 2026 (`yang2026nccnesmo`)

- **Ngày làm:** 16/12/2026. **Hỗ trợ AI:** có. Claude Code (AI) đọc **tóm tắt** của bài (PubMed, PMID 43110181) và thử mở toàn văn.
- **Kết quả chính: chưa trả lời được L6.** Toàn văn bị chặn (ScienceDirect trả HTTP 403; Europe PMC cũng 403 với công cụ của AI). Tóm tắt **không nêu** mẫu số của tỷ lệ ảo giác. AI không đoán. Câu hỏi này cần **Hiếu tự mở toàn văn** (qua thư viện trường nếu cần).
- Phần "Tự đọc nguồn gốc" của việc 2 chỉ có giá trị khi Hiếu làm. Phần xác nhận ở cuối tệp để trống.

## Bài nào

Yang N, Li K, Zhang Y, Jiang A, Qi C, Gan W, Zhu L, Mou W, Zeng D, Tang B, Chu G, Wong HZH, Zhang L, Cheng Q, Chen W, Lin A, Zhou J, Luo P. *Large language models for detecting discrepancies between NCCN and ESMO breast cancer guidelines: performance and preference agreement.* Journal of Biomedical Informatics 2026 (tập 185, số bài 105133; Crossref ghi ngày phát hành 01/2027, trực tuyến 28/11/2026 theo danh mục của kho). DOI 10.1016/j.jbi.2026.105133. Tiêu đề và 18 tác giả khớp Crossref.

## Câu của bài mình cần kiểm

> "LLMs asked to find discrepancies between two guideline systems have hallucinated about a quarter to nearly a third of them [@yang2026nccnesmo]." (Limitations, `main.md`)

"Them" có hai cách đọc: (a) các khác biệt **mô hình báo ra**; (b) các khác biệt **thật** (72 khác biệt tham chiếu).

## Những gì tóm tắt (PubMed) nói, chép nguyên văn

- "Seventy-two substantial discrepancies covering the full disease course were confirmed."
- "LLMs achieved median recalls of 65.3 %-83.3 %" (recall tính trên **72 khác biệt tham chiếu**).
- "Failure mode analysis showed that hallucinations (rates: 24.4 %-30.2 %) predominantly involved reasoning-induced overextension (22.4 %-38.1 %), citation mismatch (20.5 %-24.3 %), and concept confusion (15.5 %-32.9 %), whereas factual fabrication was infrequent (9.2 %-15.5 %)."
- Bốn mô hình: GPT-5, Claude 4, Gemini 2.5 Pro, DeepSeek R1; ba bác sĩ ung thư làm chuẩn so sánh.

Khoảng 24,4–30,2% khớp với "a quarter to nearly a third" về con số. Cái chưa rõ là **tử số và mẫu số**.

## Suy luận (chưa kiểm, không dùng làm bằng chứng)

Recall được tính theo 72 khác biệt thật, nên "ảo giác" nhiều khả năng là phần các khác biệt **mô hình báo ra** mà không khớp tham chiếu (cách đọc (a)). Một phần "failure mode" phân loại chính các ảo giác (suy luận quá đà, trích dẫn lệch, lẫn khái niệm, bịa dữ kiện), điều này cũng hợp với cách đọc (a). Nhưng tóm tắt không viết vậy, nên đây là **suy luận của AI**, không phải trích dẫn.

## Việc Hiếu cần làm

1. Mở toàn văn (ScienceDirect hoặc thư viện). Tìm trong Methods định nghĩa "hallucination" và "hallucination rate" (tử số, mẫu số). Tìm trong Results câu nêu 24,4–30,2%.
2. Chép nguyên văn câu định nghĩa và câu kết quả, kèm số trang hoặc mục: `____`
3. Chọn một trong hai:
   - Nếu mẫu số là các khác biệt **mô hình báo ra** → đề xuất của english_review_2 L6 đúng: "when LLMs were asked to find discrepancies between two guideline systems, a quarter to nearly a third of the discrepancies they reported were hallucinated [@yang2026nccnesmo]."
   - Nếu mẫu số khác (ví dụ tính trên số câu trả lời, trên số mô hình hoặc trên số khác biệt thật) → báo lại, tác giả viết lại câu.

## Ghi chú cho tác giả (mức Hỏi tác giả; không sửa `main.md`)

- Câu hiện tại của bài có thêm nghĩa "hallucinated them" (đối tượng "them" = các khác biệt) mà tóm tắt không xác nhận. Cho tới khi Hiếu đọc toàn văn, an toàn nhất là dùng đúng chữ của tóm tắt: "hallucination rates of 24.4% to 30.2%", hoặc giữ câu hiện tại và thêm "(rates)" nếu tác giả đồng ý.
- Bản ghi của kho ghi "đọc tóm tắt PubMed" và `checked_by_human: false`; bài này vẫn chưa được người đọc toàn văn.

## Xác nhận của người

- [ ] Hiếu đã tự mở toàn văn và đọc phần định nghĩa tỷ lệ ảo giác, ngày: ____ . Mẫu số là: ____ . Số trang/mục: ____ .
