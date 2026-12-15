# Kiểm độ mới: "khả năng lái theo khu vực" (Addendum 6), 16/12/2026

Người viết: agent AI. **Kết luận:** không thấy nghiên cứu lâm sàng nào trùng thiết kế, nhưng **ý chính của (3) đã có ở miền kiến thức chung (LocQA, ACL 2026)**, và số liệu gần nhất không ủng hộ ngưỡng "<10 điểm" của (1). Nên trích LocQA trong Addendum 6 trước khi nộp.

[T] = đọc phần phương pháp, kết quả liên quan trong toàn văn; [A] = chỉ tóm tắt; (*) = tôi tính từ số trong bài; **+** = chưa có trong `references.yaml`.

| # | Công trình | Họ làm gì | Trùng | Còn lại cho ta |
|---|---|---|---|---|
| 1 | Bazerbachi 2026, Eur Radiol, 10.1007/s00330-026-12634-0 [T] | 30 ca xung đột; không gợi ý so với nêu đích danh hướng dẫn. Nêu đích danh: đúng 77–87% (Mỹ), 30–37% (ngoài Mỹ) | (1), (2) | Liều/ngưỡng; chuẩn Việt Nam; tách "cơ quan" với "văn bản"; mồi; thang cỡ |
| 2 | Mor-Lan 2026, LocQA, arXiv 2604.19292 [T] **+** | 32 mô hình, *nêu rõ* địa phương: tỉ lệ câu sai mang đáp án Mỹ tăng theo độ chính xác (r = 0,49; nhóm >70%: 0,64) | **(3), gần như cùng phát hiện** | Lâm sàng; thang cỡ trong họ khi có gợi ý; khớp đúng giá trị (họ tính cả câu chỉ *nhắc* đáp án Mỹ); mồi |
| 3 | Arora 2026, DiSCo, arXiv 2609.10253 [T] **+** | 6 mô hình, 12 nền văn hóa: gợi ý làm rộng thêm khoảng cách giữa văn hóa nhiều và ít tài nguyên | (2) | Câu có đáp án chuẩn; lâm sàng |
| 4 | Bergamaschi 2026, arXiv 2611.27007 [T] **+** | 731 cặp ca Mỹ/Quốc tế, prompt nêu vùng, 7 mô hình Gemini: bản Mỹ cao hơn 11,1 điểm | (2) | Không có nhánh không nêu vùng; không quy nguồn câu sai |
| 5 | Arif 2026, CultureLens, arXiv 2610.27202 [T] **+** | 75 nước, 3 mô hình: nêu nước tăng 15,6–24,4 điểm (ngoài khối Anh ngữ), 2,5–7,2 (Anh ngữ) | (1), (2), **ngược chiều** | Chuẩn lâm sàng thay cho chuẩn ứng xử |
| 6 | Ngoc Nguyen 2025, J Antimicrob Chemother, 10.1093/jac/dkaf077 [T] | 24 ca, 6 LLM, nêu nước: đúng liều/thời gian 0–75% (Mỹ), 0–17% (Na Uy) | (2) | Câu không nêu nước chỉ chấm theo chuẩn Mỹ, nên không đo được tác dụng gợi ý |
| 7 | Feng 2026, GT-FENG v3, arXiv 2611.18279 [T] | Quy câu sai về bang khác. Llama 8B→70B: 67%→69% chỉ khớp bang khác (kho hẹp), **57%→38%** (kho đủ) (*) | (3), cảnh báo đo lường | Không kiểm định theo cỡ; không lâm sàng |
| 8 | Kim 2025, ICML, arXiv 2506.07962 [T] **+**; Goel 2025, arXiv 2502.04313 [A] **+** | Mô hình mạnh hơn có lỗi giống nhau hơn | (3) | Không nói lỗi hội tụ về *đâu* |
| 9 | Yue & Vance 2026, arXiv 2612.02380 [T] | Một phần lỗi chung của mô hình mạnh là do đáp án chuẩn sai | (3), giải thích thay thế | Phải chứng minh giá trị Bộ Y tế trích đúng |
| 10 | Lin 2021, TruthfulQA, arXiv 2109.07958 [A] **+** | Mô hình lớn nhất thường kém trung thực nhất | (3), cơ chế | Không có trục khu vực |

## Phán quyết

**(1) Nêu cơ quan quốc gia chỉ tăng <10 điểm: đã có một phần.** Tác dụng của gợi ý đã được đo; ngưỡng <10 điểm và so sánh "Bộ Y tế" với "đích danh văn bản" thì không tìm thấy. Nêu đích danh hướng dẫn ngoài Mỹ (giống ô MD, không phải A1) tăng ít nhất 20–27 điểm ở ba mô hình lớn, +3 điểm ở MedGemma 4B tiếng Anh (bài 1) (*). Nêu tên nước cũng tăng trên 10 điểm (bài 5). E2 vì vậy có thể không được ủng hộ, nhất là ở mô hình lớn.
> "Naming a non-US guideline only partly restores concordance [1]. We estimate how much a generic reference to the national authority, and the exact national document, each change concordance with Vietnamese guideline values."

**(2) Nêu nguồn nước ngoài tác động mạnh hơn, và tăng theo năng lực: đã có một phần.**
- *Mức đúng sau gợi ý:* đã có (bài 1, 3, 4).
- *Mức thay đổi so với không gợi ý (định nghĩa của E3):* trái chiều. Bài 3 ủng hộ; bài 5 ngược lại; ở bài 1 gợi ý Mỹ không tăng thêm (90% → 77–87%) vì đã gần trần. E3 có thể gặp cùng hiệu ứng trần, nên báo kèm mức A0 của cả hai vế.
- *Tăng theo năng lực:* không tìm thấy; bài 1 không cho thấy xu hướng (47 điểm ở 4B, 40–57 ở mô hình lớn) (*). **E3 trong `extension.py` chỉ kiểm định chênh lệch gộp**, nên bỏ vế này hoặc ghi là khám phá.
> "Models follow named US guidelines better than named non-US ones [1]. We test whether, relative to no cue, naming a foreign document shifts answers toward its value more than naming the national document does."

**(3) Câu sai của mô hình lớn hơn ngày càng là giá trị nước ngoài: đã có phần lớn ngoài y khoa; không tìm thấy trong y khoa.** Không viết "first to show". Bài 7 cho thấy chiều kết quả có thể đảo khi kho tham chiếu đủ hơn, nên giữ nhãn chặt `foreign_s` và báo tỉ lệ trùng mồi theo cỡ.
> "In general-knowledge questions, the residual errors of more capable models are increasingly US answers, even when the locale is stated [2]. We test whether this extends to clinical guideline values, within two model families, with exact value matching and a chance comparator."

## Giới hạn
- Nguồn: DataCite, arXiv, PubMed, Crossref, tìm web; bài trích dẫn bài 1 và 2 qua Semantic Scholar (chỉ xem tiêu đề). Không dùng Google Scholar. Truy vấn ghép trên DataCite và arXiv hay trả về 0, nên viết "we found no…" kèm ngày tìm, không viết "none exists".
- Tài chính: không thấy bài tương tự. Luật: bài 7 và Wang & Suresh (arXiv 2606.00333, đã có trong kho).
- **Chưa rõ:** số theo từng mô hình ở bài 4 (bộ theo vùng) và bài 2 (Hình 5, 7), vì chỉ có trong hình; toàn văn Veselovsky 2025 (arXiv 2504.10191) không mở được.
- Các bài **+** phải thêm vào `references.yaml` và qua `verify_citations.py` trước khi trích.
