# L6: mẫu số của tỷ lệ "ảo giác" trong Yang et al. 2026 (`yang2026nccnesmo`)

- **Ngày làm:** 16/12/2026. **Hỗ trợ AI:** có. Claude Code (AI) đọc **tóm tắt** của bài (PubMed, PMID 43110181) và thử mở toàn văn.
- **Kết quả chính: chưa trả lời được L6.** Toàn văn bị chặn (ScienceDirect trả HTTP 403; Europe PMC cũng 403 với công cụ của AI). Tóm tắt **không nêu** mẫu số của tỷ lệ ảo giác. AI không đoán. Câu hỏi này cần **Hiếu tự mở toàn văn** (qua thư viện trường nếu cần).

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

## Bằng chứng còn thiếu

L6 vẫn mở. Cần toàn văn qua thư viện để chép định nghĩa tỷ lệ trong Methods và kết quả 24,4–30,2%, kèm trang hoặc mục.

## Ghi chú cho tác giả (mức Hỏi tác giả; không sửa `main.md`)

- Đề xuất cho Minh khi chưa có toàn văn: “In a study of LLMs asked to identify discrepancies between two guideline systems, hallucination rates ranged from 24.4% to 30.2% [@yang2026nccnesmo].” Câu này giữ số liệu của tóm tắt và tránh gán mẫu số.
- Bản ghi của kho ghi "đọc tóm tắt PubMed" và `checked_by_human: false`; bài này vẫn chưa được người đọc toàn văn.

## Kết quả đối chiếu (Hiếu phụ trách)

- **18/12/2026 — không truy cập được** toàn văn. ScienceDirect trả HTTP 403, Europe PMC ghi cần thuê bao và phiên làm việc chưa có quyền truy cập qua thư viện hoặc VPN trường. Tóm tắt ghi tỷ lệ 24,4–30,2% nhưng không định nghĩa mẫu số. Chưa xác định được tỷ lệ tính trên các khác biệt mô hình báo ra hay các khác biệt thật, nên chưa có câu gốc hoặc số trang/mục để ghi. [DOI](https://doi.org/10.1016/j.jbi.2026.105133) · [PubMed](https://pubmed.ncbi.nlm.nih.gov/43110181/)
