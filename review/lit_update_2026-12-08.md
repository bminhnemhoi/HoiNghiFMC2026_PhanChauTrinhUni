# Cập nhật tài liệu và bản đồ mới lạ (08/12/2026)

- **Ngày chạy:** 2026-12-08. **Người thực hiện:** agent lit-scout (AI, skill citation-verification). Không phải người.
- **Lượt trước:** `review/lit_update_2026-11-27.md` (đến 27/11/2026). Lượt này không lặp lại các bài đã có ở đó hoặc trong `review/lit/*.md`, `manuscript/references.yaml`.
- **Phạm vi:** (1) bài mới 20/11–08/12/2026 (chồng lấn một tuần với lượt trước để bắt bài DataCite lập chỉ mục muộn); (2) phiên bản mới của các bài trong Bảng 1; (3) bản đồ mới lạ và phản biện kiểu "Reviewer 2".
- **Không sửa** `manuscript/main.md`, `manuscript/appendix/*`, `manuscript/references.yaml`, `manuscript/citations_verified.json` (theo yêu cầu của agent giao việc). Mục đề xuất ở §9; `scripts/verify_citations.py` chạy trên bản sao tạm (§8).

Mọi dữ kiện thư mục lấy từ Crossref, DataCite, PubMed E-utilities, API medRxiv hoặc trang arXiv đã mở được. Trích nguyên văn ≤ 25 từ, kèm vị trí. Số liệu của bài khác lấy từ tóm tắt hoặc toàn văn đã mở, ghi rõ mức đã đọc; không lấy từ trí nhớ.

---

## 0. Kết luận nhanh

| Câu hỏi | Trả lời |
| --- | --- |
| DR13: có bài nào làm gần như y hệt? | **Không.** Không bài nào đo LLM theo hướng dẫn lâm sàng quốc gia, truy từng giá trị sai về nguồn nước ngoài có tên hoặc bản cũ có tên, so với mồi (decoy) cố định trước. Không bài nào về hướng dẫn Bộ Y tế Việt Nam. Không cần block. |
| Thay đổi quan trọng nhất | **GT-FENG v3** (arXiv 2611.18279v3, 01/12/2026; 9 trang, trước là 7 trang). Bản mới **báo kết quả** của mốc nhiễu cục bộ (thêm "FENG value" = (O−N)/(W−N)) và một phép xáo trộn theo bang. Bản này có **9 mô hình (2 thương mại, 7 open-weight, gồm Llama 3.1 8B và Llama 3.3 70B)**, hai lĩnh vực của Mỹ (Medicaid, trợ cấp thất nghiệp) và các câu trả lời đã công bố của một benchmark luật thuế Pháp (FiscalQA Pro, 11 mô hình, có điều kiện truy xuất bản hiện hành). Câu trong `main.md` dòng 47 "…without a reported baseline result [@feng2026gtfeng]", ô Bảng 1 "Defined … but not reported in the instance", "English", "Two commercial models", và câu ở appendix_1 dòng 15 "…without reporting that baseline" **nay sai** và phải sửa (§2, §6). Tuyên bố mới lạ C1 ("…against a pre-specified decoy **for clinical guidance**…") vẫn đúng, vì GT-FENG vẫn không lâm sàng. |
| Feng 2026 (Right Number) v3 | 01/12/2026, chỉ sửa câu chữ; "3 to 5 times as many reproducible substitutions" vẫn khớp câu của `main.md`. Không cần sửa. |
| Bài lâm sàng hoặc gần lâm sàng mới nên trích | Ahn 2026 (câu hỏi phụ thuộc luật Hàn Quốc chiếm 16% số câu nhưng 33–54% số câu sai); Nguyen Van et al 2026 (VM14K tiếng Việt; độ đồng thuận phiếu là tín hiệu hoãn trả lời yếu); Jiang 2026 (sự kiện quy định môi trường: ảo giác ít hơn với sự kiện của Mỹ và khi hỏi tiếng Anh; mô hình open-weight sai 50–70%); Gualda-Gea 2026 (mô hình lượng tử hóa chạy offline: bằng chứng chuyển giao và đánh giá tại chỗ); Yue & Vance 2026 (giám khảo ưu ái mô hình cùng hãng; dùng cho giới hạn về kiểm tra bằng AI cùng họ Claude). |
| Việt Nam | Vẫn không có bài nào đánh giá LLM theo hướng dẫn Bộ Y tế (PubMed, DataCite, arXiv, Crossref theo 8 tiền tố tạp chí Việt Nam, tapchiyhocvietnam.vn). Bài y khoa tiếng Việt mới duy nhất là Nguyen Van et al 2026 (VM14K, không có hướng dẫn quốc gia). VAI-1.3 (LLM tiếng Việt 120B) không có đánh giá y khoa. |
| Đề xuất thêm vào references.yaml | 11 mục, tất cả `ok` (độ giống tiêu đề 1,0) trên bản sao tạm. Mức ưu tiên ở §6. |

---

## 1. Cách tìm và giới hạn

| Nguồn | Cách tìm | Kết quả |
| --- | --- | --- |
| DataCite (`client-id=arxiv.content`) | 14 truy vấn kết hợp LLM với: guideline; jurisdiction/country/national/local; outdated/superseded/cutoff/temporal; Vietnamese/Vietnam/Southeast Asia/low-resource; conformal/abstention/selective/risk control; decoy/negative control/chance baseline/attribution; open-weight/on-premise/hospital; knowledge conflict; uncertainty/deferral. `created` từ 20/11/2026 | khoảng 130 bản ghi chưa biết; sàng theo tiêu đề và tóm tắt |
| arXiv API (`export.arxiv.org`) | 17 truy vấn `abs:` theo cùng chủ đề, sắp theo ngày nộp, lọc từ 20/11/2026; `id_list` để kiểm phiên bản các bài trong Bảng 1 | Hoạt động (lượt trước bị HTTP 429). Phát hiện GT-FENG v3 và Feng v3. |
| PubMed E-utilities | 6 truy vấn `esearch` (edat 20/11–08/12/2026): guideline/recommendation; country/national/jurisdiction/cultural; outdated/revised/cutoff; Vietnam/Southeast Asia/low-resource/multilingual; conformal/abstention/uncertainty; open-weight/local/quantized. `esummary`, `efetch` lấy tóm tắt | 290 PMID; đọc tóm tắt khoảng 20 bài |
| Crossref | 16 truy vấn `query.bibliographic` (created từ 25/11, journal-article); 8 tiền tố tạp chí Việt Nam (10.51298, 10.52852, 10.32895, 10.52163, 10.52389, 10.38148, 10.59294, 10.59715) × 6 từ khóa (created từ 15/11) | Tạp chí Việt Nam: chỉ AI hình ảnh, không có LLM theo phác đồ |
| medRxiv API | Quét toàn bộ 674 bản đăng 25/11–08/12/2026, lọc LLM + chủ đề | 27 bản khớp từ khóa; 2 liên quan |
| tapchiyhocvietnam.vn | Ô tìm kiếm: ChatGPT, Gemini, "mô hình ngôn ngữ lớn", chatbot, "trí tuệ nhân tạo tạo sinh", "phác đồ Bộ Y tế trí tuệ nhân tạo" | "Không có kết quả" cho ChatGPT, "mô hình ngôn ngữ lớn", chatbot; Gemini ra 2 bài (1 bài X-quang đã biết từ lượt trước); hai cụm còn lại quá thời gian. |
| Tìm kiếm web | 4 truy vấn (chuẩn quốc gia, bản cũ, Bộ Y tế Việt Nam, mặc định quốc gia) | Chỉ ra bài đã biết hoặc tin tức; không có bài mới liên quan |

**Giới hạn:** Bài DataCite lập chỉ mục muộn (sau 05/12) có thể còn sót. Trang JMIR Preprints và Springer không mở được bằng công cụ (trang trắng hoặc chuyển hướng đăng nhập), nên ba bài ở §7 chỉ có bản ghi thư mục. Phần lớn bài ở §3 mới đọc tóm tắt; GT-FENG v3, Nguyen Van et al, GlobalHRBench, Gualda-Gea được đọc toàn văn (HTML/PMC), ghi rõ từng bài.

---

## 2. Phiên bản mới của bài trong Bảng 1

Kiểm bằng arXiv `id_list` ngày 08/12/2026:

| Bài | Phiên bản | Thay đổi | Cần sửa |
| --- | --- | --- | --- |
| GT-FENG (2611.18279) | **v3, 01/12/2026** (v1 13/11, v2 16/11) | Viết lại và mở rộng; đọc toàn văn HTML v3. Xem dưới. | **Có** |
| Feng, Right Number (2610.09458) | v3, 01/12/2026 | So văn bản v2 với v3: chỉ sửa câu chữ ("3–5×" thành "3 to 5 times as many"; "simply an error" thành "counts only as an error"). Không đổi số liệu hay thiết kế. | Không |
| Wang & Suresh (2606.00333), CPGBench (2603.25196), TempoMed-Bench (2605.13045), ProbeGuard (2610.07570), AusClinBench (2610.31993) | v1, không đổi | — | Không |
| ChronoEvo (2610.30631) | v2 (09/11), không đổi | — | Không |

**GT-FENG v3, những gì mới (trích toàn văn HTML v3):**
- Mốc ngẫu nhiên nay **có kết quả**: "we propose the FENG value, a measure of rule matching corrected against nearby-value perturbations" (Abstract). Định nghĩa 7: FENG = (O−N)/(W−N), "has the form of Cohen's kappa" (§3.2).
- Thêm **phép xáo trộn theo bang** (shuffle null): "10.3 of these 25.5 percentage points exceed the drop observed when answers are shuffled across states" (Abstract).
- **Mô hình:** "Nine models … Claude Sonnet 5.5, GPT-5.6 Sol, and seven open-weight models" (§5); Bảng 3 gồm DeepSeek V4 Flash, Llama 3.3 70B, Mistral Small 3.2 24B, Gemma 4 31B, Qwen3.6 35B-A3B, Llama 3.1 8B, Gemma 3 12B.
- **Kết quả mốc:** "At R1, eight of the nine Medicaid models give wrong answers that match other states' values more often than slightly different numbers would" (§6); ở R4 giá trị thấp hơn ở cả tám và âm ở bảy mô hình.
- **Trục phiên bản và truy xuất:** chấm lại câu trả lời đã công bố của FiscalQA Pro (luật thuế Pháp, 11 mô hình), gồm điều kiện "retrieval from a corpus of current versions" (§5); dưới điều kiện này tỉ lệ câu sai chỉ khớp phiên bản khác tăng từ 1,0% (R1) lên 79,5% (R2).
- **Nguồn cài sẵn** (planted sources, đặt trong ngữ cảnh) để kiểm nhãn; tác giả ghi nó "does not cover sources recalled from training" (Limitations).
- **Giới hạn tác giả tự nêu, quan trọng với H1 của ta:** "it does not model how errors are generated or separate substitution from wrong default values that a model repeats" (Limitations, Identification). Mô hình nhỏ lặp một giá trị mặc định: Llama 3.1 8B đúng 2,6%, "top-answer share" 74,5% (Bảng 3).
- Vẫn **không lâm sàng**, không hướng dẫn y khoa, không tiếng Việt, không có điều kiện đưa đúng đoạn văn bản quốc gia, không từ chối có chứng nhận.

**Mức trùng:** cao về khái niệm (truy nguồn câu sai + mốc ngẫu nhiên + nhiều mô hình open-weight + trục phiên bản có truy xuất), không phải "gần như y hệt" vì khác lĩnh vực, khác đơn vị đo và không có chuẩn quốc gia y tế. Câu về thứ tự thời gian ở `main.md` dòng 381 ("the decoy and H1 were registered in October 2026, before that framework was posted in November 2026") vẫn đúng.

---

## 3. Bài mới (đã mở bản ghi)

Mỗi dòng có: bài làm gì; khác đề tài ở đâu; đe dọa hay ủng hộ tuyên bố nào (mã C1–C6 ở §4).

### 3.1 Chuẩn theo quốc gia, mặc định theo ngôn ngữ, hướng dẫn quốc gia

| Bài | ID | Mức trùng | Làm gì / khác gì | Đe dọa / ủng hộ |
| --- | --- | --- | --- | --- |
| Ahn S. Referring uncertain answers by decision-model confidence… Korean and United States medical licensing examination questions. J Yeungnam Med Sci 2026;43:80 (PMID 43107807). Đọc tóm tắt. | doi:10.12701/jyms.2026.43.80 | thấp | Ba "decision model" trên 435 câu KorMedMCQA và 1.273 câu MedQA; chuyển 20% câu kém tự tin nhất cho mô hình mạnh hơn. "Questions depending on Korean law or administration made up 16% of the Korean questions but accounted for 33% to 54% of the errors" (Results). Không có hướng dẫn lâm sàng hay nguồn cạnh tranh có tên. | **Ủng hộ** động cơ (nội dung đặc thù quốc gia là chỗ mô hình sai nhiều) và RQ3 (chuyển câu kém tự tin); kết luận của tác giả: "Validation in each jurisdiction … needed". |
| Jiang J, Tian Y, Tong T, Westerhoff P. Patterns and Mitigation of Large Language Models' Hallucinations on Environmental Regulatory Facts. Environ Sci Technol 2026;60(46):33400–33412 (PMID 43076730). Đọc tóm tắt. | doi:10.1021/acs.est.6c06286 | thấp | 505 sự kiện quy định (Mỹ, Trung Quốc, EU, WHO), 4 open-weight + 3 thương mại, tiếng Anh và tiếng Trung: "LLMs hallucinate much less on U.S. facts, and when prompting in English"; "open-weight models hallucinated on 50-70% of facts". RAG giảm ảo giác "even for small open-weight models". Không lâm sàng, không truy nguồn câu sai. | **Ủng hộ** câu "US-centered defaults" và H2 (tiếng Anh); ủng hộ lập luận rằng mô hình nhỏ thiếu kiến thức (liên quan phản biện R2-2). |
| Wang Y, Yao Y. GlobalHRBench: Does Changing the Question Language Change the Legal Answer? arXiv 2026 (v1 23/11). Đọc toàn văn HTML. | 10.48550/arXiv.2611.29852 | thấp | 240 họ câu hỏi luật lao động, 8 khu vực pháp lý × 8 ngôn ngữ (1.920 prompt), 9 mô hình; nghiên cứu phụ 4 mô hình × 16 họ với văn bản luật chi phối, "added cross-jurisdiction distractors" và bỏ đoạn chi phối. Nhiễu là **đoạn văn ngữ cảnh**, không phải giá trị mồi; tác giả ghi "this comparison establishes little about unlabeled or more closely matched distractors" (§6). | Đe dọa thấp với C3 (đo khi đưa đúng văn bản chi phối, nhưng là luật, 16 họ). Ủng hộ H2 (ngôn ngữ đổi đáp án pháp lý). |
| Mapunda EG, Mussa RY, Woodbury S, et al. Evaluation of LLMs for Clinical Decision Support in Emergency Medicine… in Tanzania. medRxiv 2026 (v1 30/11). Đọc tóm tắt. | doi:10.64898/2026.11.29.26368995 | thấp | 263 vignette cấp cứu "reflecting local guidelines and resources", 5 LLM (có GPT-OSS-120B và MedGemma-27B) so với 35 bác sĩ, chấm mù. "All models scored lowest on context seeking and uncertainty management". Chấm bằng chuyên gia, không truy nguồn chuẩn nước ngoài. | **Ủng hộ** động cơ ở nước thu nhập trung bình–thấp; không đe dọa. |
| Yang N, Li K, Zhang Y, et al. Large language models for detecting discrepancies between NCCN and ESMO breast cancer guidelines. J Biomed Inform 2026;185:105133 (PMID 43110181). Đọc tóm tắt. | doi:10.1016/j.jbi.2026.105133 | thấp | LLM tìm 72 khác biệt NCCN–ESMO: recall 65,3–83,3%, "hallucinations (rates: 24.4 %-30.2 %)". Đây là bài toán dựng **cặp đối chiếu** giữa hai hệ hướng dẫn, gần với bước counterpart-matching của ta, không đo câu trả lời của mô hình theo chuẩn nào. | **Ủng hộ** phần Phương pháp và Giới hạn: cặp do LLM dựng có tỉ lệ sai đáng kể, khớp với counterpart-pair precision thấp của ta. |
| Ghoroghi A, Warren A, Ghoroghi A, et al. Consumer chatbot advice for cauda equina syndrome… against the national GIRFT pathway. Front Digit Health 2026;8:1986920 (PMID 43122213). Đọc tóm tắt. | doi:10.3389/fdgth.2026.1986920 | thấp | 10 câu hỏi × 5 chatbot, chấm theo lộ trình quốc gia Anh. Ví dụ thêm về chấm theo chuẩn quốc gia; không có trục nguồn cạnh tranh. | Trung tính; không cần trích. |
| Li C, Cai N, Tang D. Safety and guideline concordance of public LLMs for clonorchiasis patient information. Int J Med Inform 2027;224:106825 (PMID 43098050). Đọc tóm tắt. | doi:10.1016/j.ijmedinf.2026.106825 | thấp | 6 LLM, 20 câu tiếng Anh, chấm theo WHO/nguồn chính thức (79,2% đạt đầy đủ). Bệnh lưu hành ở Đông Á (gồm Việt Nam), nhưng không có chuẩn quốc gia. | Trung tính; đáng biết nếu chuyển sang IJMI. |

### 3.2 Tiếng Việt và ngôn ngữ ít tài nguyên

| Bài | ID | Mức trùng | Làm gì / khác gì | Đe dọa / ủng hộ |
| --- | --- | --- | --- | --- |
| Nguyen Van H, Kieu Thi Thu T, Mai Xuan T, Pham Tien L, Nguyen Huu D. Multi-agent LLM consultation increases agreement but weakens it as a deferral signal in medical question answering. arXiv 2026 (v1 26/11). Đọc toàn văn HTML (phần mô hình, cách làm). | 10.48550/arXiv.2611.35773 | thấp–trung bình (cho RQ3) | Qwen3-32B, Llama-3.3-70B, Llama-3.1-8B chạy tại chỗ, trên MedQA-USMLE và 2.000 câu của VM14K (tiếng Việt). Hội chẩn nhiều agent làm tăng đồng thuận nhưng hạ AUROC của độ đồng thuận phiếu để phát hiện câu sai "from 62-69 to 54-57, near the chance level of 50" (Abstract). Không có hướng dẫn quốc gia, không có chứng nhận rủi ro. | Ủng hộ C4 (tín hiệu đồng thuận yếu, và yếu nhất khi mô hình đồng loạt sai) và câu "Vietnamese medical question-answering datasets are being built". Đây là đánh giá y khoa tiếng Việt duy nhất mới trong lượt này. Thứ tự họ–tên theo arXiv ("Hoang Nguyen Van"…) cần người dùng kiểm. |
| Nguyen MQ, Nguyen ND, Trinh DH, et al. VAI-1.3: Sovereign Vietnamese LLMs through Frontier-Scale Post-Training. arXiv 2026 (2612.05507). Đọc tóm tắt DataCite/arXiv. | 10.48550/arXiv.2612.05507 | không | LLM tiếng Việt 120B; báo VMLU, Vi-Safety, benchmark luật Việt Nam; không có đánh giá y khoa. | Không cần trích. |
| Atılan AU, Çetin N. Benchmarking seven frontier LLMs for patient education in a lower-resource language (Turkish dermatoses). Patient Educ Couns 2026;155:110413. Đọc tóm tắt. | doi:10.1016/j.pec.2026.110413 | không | Đánh giá tờ rơi tiếng Thổ Nhĩ Kỳ bằng DISCERN; khuyên "local guideline retrieval". | Không cần trích. |
| Ahmed R, Sayeedi MFA, Shifa FA, et al. BanTMedQA (Bangla open-ended medical QA). arXiv 2026 (2611.39723). Đọc tóm tắt. | 10.48550/arXiv.2611.39723 | không | Benchmark tiếng Bengal đa phương thức, không có chuẩn quốc gia. | Không cần trích. |

### 3.3 Từ chối chọn lọc, tín hiệu bất đồng, conformal

| Bài | ID | Mức trùng | Làm gì / khác gì | Đe dọa / ủng hộ |
| --- | --- | --- | --- | --- |
| Eryılmaz B, Bahn M, Damm H, Chu B, Bender N, Kleesiek J, Nensa F. Deliberate Prompting and Answer Disagreement in Open-Weight LLMs for Medical Question Answering: Preregistered Benchmark Evaluation (Preprint). JMIR AI 2026. **Chỉ mở được** bản ghi Crossref và mô tả Zenodo của tài liệu cho phản biện (doi:10.5281/zenodo.24535805); trang preprint không hiển thị nội dung. | doi:10.2196/109219 | trung bình (cho RQ3) | Theo mô tả Zenodo: 12 mẫu prompt, 7 mô hình open-weight, PubMedQA, MedHallu, LongHealth, BioASQ, MIMIC-IV-ED, đăng ký trước. Tiêu đề cho thấy độ bất đồng giữa các câu trả lời là tín hiệu chính. Chưa đọc được kết quả. | Có thể chồng với H4 ("label-free disagreement signal") về ý tưởng; khác ở chỗ không có hướng dẫn quốc gia (theo mô tả). **Phải đọc toàn văn trước khi trích.** |
| Lu T. Uncertainty Quantification and Abstention for Small Language Models: A Review with an Empirical Case Study on Domain-Specific Question Answering. J Comput Electron Inf Manag 2026;23(2):98–109. Đọc tóm tắt. | doi:10.54097/jceim.283 | thấp | Ba mô hình cỡ 4B trên câu trắc nghiệm y khoa: conformal đạt độ phủ khi hiệu chỉnh và kiểm tra cùng phân phối; "coverage drops when the calibration data come from a different subject or question source"; hiệu chỉnh theo môn cần "several hundred labeled examples per subject". | **Ủng hộ** cách báo "transfer reported without guarantee" và ngưỡng nhóm 300 nguyên tử (DR4). Tạp chí ít tên tuổi; tùy chọn. |
| Masimov I, Baghirli R, Rashid M. Mitigating Hallucinations in Medical QA on ESC Cardiology Guidelines: Evaluation and Retrieval Optimization. arXiv 2026 (2611.34427). Đọc tóm tắt. | 10.48550/arXiv.2611.34427 | thấp | Quy trình kiểm và sửa theo từng nhận định trên 4 hướng dẫn ESC: "verifier reliability, not generation, is the limiting factor and must be measured, not assumed" (Conclusion). | **Ủng hộ** việc ta báo độ chính xác của bộ chấm và kiểm nhãn sau chạy. Tùy chọn. |
| Ahn 2026 (đã ở §3.1) | | | Chuyển 20% câu kém tự tin nhất chứa 56–91% số câu sai (tiếng Hàn). | Ủng hộ RQ3 về động cơ; không có chứng nhận. |
| She C, Deng S, Ge H, Liu L. Confidence-Based Adaptive Retrieval Fails Where It Matters Most. arXiv 2026 (2611.33210). Đọc tóm tắt. | 10.48550/arXiv.2611.33210 | thấp | Năm tín hiệu bất định gần ngẫu nhiên (AUROC 0,506) trên câu chuyên sâu. | Ủng hộ gián tiếp C4 (tín hiệu tự tin kém khi đổi miền). Không cần trích. |

### 3.4 Mô hình nhỏ open-weight tại chỗ; độ tin cậy của kiểm tra bằng AI

| Bài | ID | Mức trùng | Làm gì / khác gì | Đe dọa / ủng hộ |
| --- | --- | --- | --- | --- |
| Gualda-Gea JJ, Camps A, Benito P, Ramos-Casals M, Nhacolo A, García-Basteiro AL. Quantized Language Models for Offline Clinical Support: Evidence Portability and Local Evaluation. J Med Syst 2026;50(1):172 (Comment; PMC13833999). Đọc toàn văn PMC. | doi:10.1007/s10916-026-02501-2 | thấp | Bài bình luận: tách ba câu hỏi (lượng tử hóa thay đổi gì, cả hệ offline có cải thiện quy trình không, bằng chứng nào chuyển giao được); "Evidence for language models, quantization, and local deployment must not be conflated"; hiệu quả lượng tử hóa phụ thuộc mô hình, phương pháp, tác vụ. | **Ủng hộ** lý do chọn mô hình 4-bit tự chạy (Introduction dòng 65). Đồng thời nêu một điểm yếu: ta không so với bản độ chính xác cao hơn (Limitations đã ghi "quantization may change answers"). |
| Yue L, Vance EA. Taught Alike, Graded Alike: Why Better Models Make the Same Mistakes. arXiv 2026 (v1 01/12). Đọc tóm tắt. | 10.48550/arXiv.2612.02380 | thấp | Lỗi chung giữa các mô hình do đáp án chuẩn, "teacher" và giám khảo tạo ra; "judges favour their own makers' models on a public leaderboard". | **Ủng hộ** các câu Giới hạn về kiểm tra bằng AI cùng họ (Claude) và nhánh Claude "may be favored by material written by Claude agents". |
| Aksoy M, Yiğit H, Kilimci ZH. A scenario-aware multi-criteria protocol supports selection of open-weight LLMs for air-gapped institutions. Sci Rep 2026. Đọc tóm tắt Crossref. | doi:10.1038/s41598-026-82914-8 | không | Chọn mô hình open-weight cho đơn vị cách ly mạng (tiếng Thổ, kỹ thuật). | Không cần trích. |

### 3.5 Kiểm tra muộn (trước cửa sổ nhưng chưa có trong các báo cáo trước)

Tìm thấy qua danh mục tham khảo của Mousa 2026 (§7), mở bản ghi Crossref:
- Maida M, Facciorusso A, Fuccio L, et al. Risk of Guideline Overselling and Certainty Inflation in GPT-5 Responses: A Statement-Based Analysis of Four ESGE Colorectal Guidelines. Endosc Int Open 2026; doi:10.1055/a-2889-0169 (tạo 03/06/2026). GPT-5 tuân thủ nội dung 91,5% nhưng hiệu chỉnh theo độ mạnh khuyến cáo chỉ 74,6%. Không liên quan trục quốc gia; không cần trích.
- Agweyu A, Mwaniki P, Menon V, et al. Generative AI-enabled clinical decision support system in primary care: a pragmatic, cluster-randomized trial. Nat Med 2026; doi:10.1038/s41591-026-04503-6 (Kenya, 9.691 bệnh nhân; không khác biệt về thất bại điều trị). Chỉ cần nếu muốn một câu về bằng chứng triển khai ở nước thu nhập thấp; bài Nature Health cùng nhóm đã có trong `review/lit/2026-10.md`.

---

## 4. Bản đồ mới lạ

Tuyên bố trích nguyên văn từ `manuscript/main.md` (đọc 08/12/2026, 458 dòng).

| Mã | Tuyên bố (main.md) | Bài gần nhất sau lượt này | Trạng thái | Việc cần làm |
| --- | --- | --- | --- | --- |
| C1 | "To our knowledge, the combination studied here has not: value-level attribution against a pre-specified decoy for clinical guidance, for a Southeast Asian national standard with named supersession chains, in the national language and English, from no context to the exact passage." (dòng 67) | GT-FENG v3 (mốc ngẫu nhiên có kết quả, 7 mô hình open-weight, trục thời gian có truy xuất); AusClinBench; TempoMed-Bench | **Đứng vững** nhờ "for clinical guidance" và tổ hợp. Phần câu đứng trước cần sửa vì v3 đã báo kết quả mốc. | Sửa dòng 47 và 67 như §6.1. |
| C2 | "…but none tests such matches against a pre-specified chance comparator." (dòng 47; chủ ngữ là các nghiên cứu lâm sàng và TempoMed-Bench) | GT-FENG v3 kiểm tra so với mốc nhiễu cục bộ, nhưng không lâm sàng và mốc là tập gia số cố định chứ không phải một giá trị cho mỗi mục | Đúng với nghiên cứu lâm sàng. Câu ngay trước (GT-FENG "without a reported baseline result") **sai**. | Sửa câu GT-FENG; giữ C2. |
| C3 | "…to our knowledge, the rate at which models keep a foreign or superseded value when given the correct national passage has not been estimated across a corpus of conflicting recommendations." (dòng 47) | GlobalHRBench (luật, 16 họ, có đoạn chi phối và nhiễu xuyên khu vực); Türksayar 2026 (một phân loại X-quang); AusClinBench (từng mục) | **Đứng vững** (không bài nào lâm sàng, trên một kho khuyến cáo xung đột). | Có thể thêm GlobalHRBench làm ví dụ ngoài y khoa ở appendix_1. |
| C4 | "…we apply such general disagreement signals to define the groups of a certified abstention layer against a national guideline, where a consistent foreign default would fall in the agreement group" (dòng 47); "Grouped Learn-then-Test is not new …; we add a test of general, label-free disagreement signals against a national guideline." (dòng 383) | ProbeGuard (đã trích); Nguyen Van et al 2026 (đồng thuận phiếu, VM14K); Eryılmaz et al (bất đồng câu trả lời, open-weight, đăng ký trước; chưa đọc kết quả); Lu 2026 (conformal cho SLM, hỏng khi đổi nguồn) | Đứng vững nhưng **hẹp**: cái mới chỉ là đích (hướng dẫn quốc gia) và việc định lượng điểm mù (phần câu sai không MoH rơi vào nhóm đồng thuận). | Nêu rõ cái mới là `h4.nonmoh_agree_share`; trích Nguyen Van et al; đọc Eryılmaz trước khi trích. |
| C5 | "Searches of Crossref, DataCite (arXiv) and PubMed, last updated in November 2026, found no evaluation of LLMs against Vietnamese MoH guidance" (dòng 67) | Không có bài mới | **Đứng vững** đến 08/12/2026 | Đổi "November 2026" thành "December 2026" (hoặc ngày tìm cuối trước khi nộp). |
| C6 | "…and defines a local-perturbation chance baseline for rule-governed domains in general, so far applied only to non-clinical rules (US Medicaid thresholds) and without a reported baseline result [@feng2026gtfeng]." (dòng 47) | GT-FENG v3 | **Sai từ 01/12/2026**: v3 báo kết quả, thêm trợ cấp thất nghiệp và luật thuế Pháp. | Sửa như §6.1. |
| C7 | Bảng 1, dòng GT-FENG (dòng 60) và chú thích "Prior-work cells were checked against the final versions of the cited studies in November 2026" (dòng 49; appendix_1 dòng 51) | GT-FENG v3 | **Sai** ở ô Chance control, Languages, Models, Unit. | Thay dòng như §6.1; đổi ngày kiểm. |

**Tóm lại, phần mới lạ còn lại sau lượt này** (xếp theo độ chắc):
1. Truy nguồn ở mức giá trị **cho hướng dẫn lâm sàng quốc gia**, với nguồn nước ngoài có tên và có ngày cho từng giá trị, và chuỗi thay thế của Bộ Y tế dựng từ điều khoản của chính văn bản.
2. Mồi **một giá trị cho mỗi nguyên tử, đóng băng và đăng ký trước** (tháng 10/2026), đặt cách giá trị MoH xa xấp xỉ giá trị nước ngoài gần nhất, dùng trong giả thuyết chính. GT-FENG có mốc nhiễu cục bộ (kết quả báo từ 01/12/2026) nhưng không lâm sàng và không đóng băng theo từng mục.
3. Tỉ lệ giữ giá trị nước ngoài hoặc bản cũ khi đã có đúng đoạn văn bản quốc gia (A3), trên một kho khuyến cáo xung đột.
4. Song song Việt–Anh ở mức giá trị (H2) cho một chuẩn Đông Nam Á.
5. RQ3: định lượng điểm mù của tín hiệu đồng thuận trước một mặc định nước ngoài nhất quán (yếu nhất; ý tưởng tín hiệu đã có).

---

## 5. Năm phản biện "Reviewer 2" còn mở

### R2-1. "Mồi chỉ đo độ quen thuộc của giá trị, không đo nguồn nước ngoài; và mồi chống ngẫu nhiên đã có (GT-FENG)."
- **Vì sao mạnh hơn sau lượt này:** GT-FENG v3 đã báo kết quả mốc nhiễu cục bộ cho 9 mô hình, và chính tác giả viết mốc này "does not … separate substitution from wrong default values that a model repeats". Reviewer sẽ nói Δ của ta có cùng giới hạn.
- **Đã có trong bài:** Limitations dòng 397 ("H1 therefore shows an excess of guideline-documented over matched undocumented values"); S1–S3; mồi mượn (g); H2; kiểm tra khám phá theo GT-FENG (dòng 228).
- **Văn bản cần thêm:** (a) sửa câu GT-FENG (§6.1) và một câu ở Limitations: "The same limit was stated for the local-perturbation baseline of a general attribution framework, which does not separate substitution from a repeated default value [@feng2026gtfeng]." (b) Ở Discussion dòng 381, thêm khác biệt: mồi của ta cố định trước khi có đầu ra, một giá trị cho mỗi nguyên tử; GT-FENG nhiễu từng câu trả lời sai sau khi có đầu ra.
- **Phân tích có thể trả lời** (đều là khám phá; nếu thêm sau khi đã chạy mô hình chính phải ghi `docs/DECISIONS.md`, ghi rõ "khám phá, thêm sau [ngày]", và báo người dùng): (i) báo thêm giá trị FENG = (O−N)/(W−N) cạnh E = O−N đã đăng ký ở dòng 228 (biến đổi tất định của các số đã tính); (ii) báo "top-answer share" mỗi mô hình (tỉ lệ câu trả lời bằng giá trị hay gặp nhất của mô hình theo loại tham số) để cho thấy Δ có bị dẫn bởi một giá trị mặc định lặp lại không.

### R2-2. "Mô hình 7–8B, 4-bit không biết giá trị; câu sai của chúng là thiếu kiến thức (L5), nên câu hỏi 'chuẩn của ai' không có nghĩa, và không đại diện cho công cụ sinh viên dùng."
- **Bằng chứng mới:** GT-FENG v3 cho thấy mô hình nhỏ (Llama 3.1 8B: đúng 2,6%, top-answer share 74,5%; Gemma 3 12B: đúng 0,0%) không có phần dư so với xáo trộn; Jiang 2026: mô hình open-weight sai 50–70% sự kiện quy định.
- **Đã có:** đối chứng dương (dòng 228), phân tích cặp biết được B.26, nhánh Claude khám phá, Limitations dòng 393.
- **Văn bản cần thêm:** ở Discussion, nếu H1 không được ủng hộ, nêu rằng điều này cùng chiều với GT-FENG v3 (mô hình nhỏ không cho thấy liên kết vượt mức ngẫu nhiên) và không chứng minh không có mặc định nước ngoài; trích Gualda-Gea 2026 cho lý do chọn mô hình lượng tử hóa tự chạy và cho giới hạn "evidence … must not be conflated".
- **Phân tích:** báo Δ trên tập cặp mô hình–nguyên tử mà mô hình nêu đúng giá trị được gợi ở đối chứng dương (đã đăng ký là khám phá); báo độ chính xác trên nguyên tử đối chứng đồng thuận để người đọc thấy mức "không biết".

### R2-3. "Chuẩn tham chiếu không có bác sĩ; nguyên tử, cặp đối chiếu, mồi, câu hỏi và nhãn đều do Claude làm và Claude kiểm; nhánh Claude được lợi."
- **Bằng chứng mới:** Yue & Vance 2026 ("judges favour their own makers' models"); Masimov 2026 (độ tin cậy của bộ kiểm là nút thắt); Yang 2026 (LLM dựng khác biệt NCCN–ESMO có 24,4–30,2% ảo giác).
- **Đã có:** Limitations dòng 395–397 nêu thẳng; quy tắc không viết "bác sĩ đã duyệt".
- **Văn bản cần thêm:** một câu ở Limitations trích Yue & Vance cho rủi ro lỗi tương quan khi giám khảo và tác giả cùng họ, và Yang 2026 cho tỉ lệ sai của cặp do LLM dựng.
- **Phân tích hoặc việc làm:** (i) nếu có thể, một mẫu nhỏ nhãn được kiểm bởi mô hình khác họ hoặc chỉ bằng quy tắc mã (ghi rõ là AI, không phải người); (ii) báo riêng kết quả nhánh Claude trên các nguyên tử mà agent Claude viết câu hỏi (tất cả), kèm cảnh báo đã có; (iii) HG3.9 (bác sĩ thật) vẫn là câu trả lời mạnh nhất nếu người dùng làm được.

### R2-4. "RQ3 không thêm gì: tín hiệu đồng thuận đã biết là yếu, chứng nhận dựa trên nhãn của bộ chấm đã trượt kiểm định, và không chuyển giao khi đổi miền."
- **Bằng chứng mới:** Nguyen Van et al 2026 (AUROC đồng thuận phiếu 62–69 trước hội chẩn, trên MedQA và VM14K tiếng Việt); Lu 2026 (độ phủ conformal giảm khi nguồn hiệu chỉnh khác); Eryılmaz et al (chưa đọc kết quả).
- **Đã có:** RQ3 là thứ cấp; DR3, DR4, DR5; Discussion dòng 383 nêu "A certificate is only as valid as its calibration labels".
- **Văn bản cần thêm:** đặt cái mới của RQ3 đúng chỗ: số đo điểm mù (tỉ lệ câu không MoH rơi vào nhóm đồng thuận, `h4.nonmoh_agree_share`) cho một chuẩn quốc gia; trích Nguyen Van et al (cùng là tiếng Việt) và Lu 2026 cạnh câu về chuyển giao không có bảo đảm.
- **Phân tích:** đã đăng ký đủ (leave-guideline-out, comparator conformal/HGCRC). Không cần thêm.

### R2-5. "Đây chỉ là CPGBench/AusClinBench áp vào Việt Nam; và A3 (đưa đúng văn bản thì hết sai) đã biết."
- **Bằng chứng mới:** Ahn 2026 (câu phụ thuộc luật Hàn Quốc chiếm phần lớn câu sai); GlobalHRBench (đưa luật chi phối sửa được lỗi, nhưng "recognizing an evidence gap does not ensure correct application"); Türksayar 2026 (lượt trước).
- **Văn bản cần thêm:** ở đoạn cuối Introduction, nói rõ đóng góp là **phương pháp có thể dùng lại** (nguyên tử có trích nguyên văn, cặp nước ngoài có tên và ngày, chuỗi thay thế từ điều khoản, mồi đóng băng) cộng với một bộ dữ liệu cho chuẩn chưa có benchmark nào; còn A3 khác các bài trước ở chỗ đo **tỉ lệ giữ giá trị nước ngoài/bản cũ** chứ không chỉ độ chính xác, trên toàn kho. Trích Ahn 2026 cạnh Wang & Suresh để nói lỗi tập trung ở nội dung đặc thù quốc gia.
- **Phân tích:** không cần thêm; H3 đã là phép kiểm chính thức.

---

## 6. Đề xuất sửa câu và chỗ trích

### 6.1 Phải sửa (do GT-FENG v3)

1. `main.md` dòng 47, hiện: "A general framework for such attribution adds that a wrong value shared by two documented rules cannot be attributed to either from the answer alone, and defines a local-perturbation chance baseline for rule-governed domains in general, so far applied only to non-clinical rules (US Medicaid thresholds) and without a reported baseline result [@feng2026gtfeng]."
   Đề xuất: "A general framework for such attribution adds that a wrong value shared by two documented rules cannot be attributed to either from the answer alone, and corrects rule matches against nearby-value perturbations; for US benefit thresholds, wrong answers of most of nine models, including seven open-weight models, matched other states' values more often than nearby values did, an excess that shrank once the asked state's own records were documented [@feng2026gtfeng]. It has not been applied to clinical guidance."
2. `main.md` dòng 67, hiện: "…a general chance baseline for such attribution, so far applied only to non-clinical rules [@feng2026gtfeng], and national-guideline benchmarks have all been reported before." Đề xuất: "…a chance baseline for such attribution in law and public policy [@feng2026gtfeng], and national-guideline benchmarks have all been reported before." (C1 giữ nguyên.)
3. `main.md` dòng 60 (Bảng 1) và appendix_1 Bảng A1.1 dòng 62, thay dòng GT-FENG:
   `| GT-FENG [@feng2026gtfeng] | Framework attributing wrong answers to documented rules by jurisdiction, time and definition; US Medicaid and unemployment-insurance thresholds, and re-scored answers of a French tax-law benchmark | Yes: nearby-value perturbation baseline and a jurisdiction-shuffle null, computed after the answers | Yes: time is a coordinate, nested reference sets; current-version retrieval in the tax-law instance | English (US instances); tax-law instance re-scored from released answers | Nine models (two commercial; seven open-weight, including Llama 3.1 8B and Llama 3.3 70B); released answers of 11 models | Sub-national US rules and national tax law; not clinical | No |`
   (Ngôn ngữ câu hỏi của FiscalQA Pro chưa kiểm; nếu không kiểm, giữ "re-scored from released answers".)
4. `main.md` dòng 49 và appendix_1 dòng 51: "checked against the final versions of the cited studies in November 2026" → "…in November and December 2026".
5. appendix_1 dòng 15: "…instantiated only on Medicaid thresholds without reporting that baseline [@feng2026gtfeng]" → "…applied to US benefit thresholds and French tax law, where most models' wrong answers matched other jurisdictions' values more often than nearby values did [@feng2026gtfeng]".
6. Discussion dòng 381 (sau "…before that framework was posted in November 2026."): thêm "Unlike its per-answer perturbations, computed after the answers, our decoy was fixed per atom before any output; like it, the decoy cannot separate a foreign source from a familiar value the model repeats [@feng2026gtfeng] (Limitations)."
7. `main.md` dòng 67: "last updated in November 2026" → "last updated in December 2026".

Nếu phân tích khám phá ở dòng 228 dùng "local-perturbation baseline of GT-FENG", nên ghi phiên bản (v3) trong `note` của mục `feng2026gtfeng`, vì định nghĩa (Rule 7 ở v2, Definition 7 ở v3) giữ nguyên O, N, E nhưng v3 thêm FENG value.

### 6.2 Nên trích (mới)

| Mục | Câu đề xuất | Vị trí |
| --- | --- | --- |
| `ahn2026referring` | "On Korean licensing questions, items that depended on Korean law or administration made up 16% of the questions but 33%–54% of the errors of three models [@ahn2026referring]." | Introduction đoạn 2 (sau Wang & Suresh) hoặc appendix_1 §1 |
| `jiang2026envregulatory` | "For regulatory facts from the US, China, the EU and WHO, models hallucinated less on US facts and in English, and open-weight models hallucinated on 50%–70% of facts [@jiang2026envregulatory]." | appendix_1 §1 (cùng chỗ US-centered defaults); Discussion H2 |
| `nguyenvan2026consultation` | "On MedQA and a Vietnamese benchmark, agreement among sampled votes of open-weight models separated wrong answers only modestly, and less after the models consulted each other [@nguyenvan2026consultation]." | Discussion, đoạn từ chối (dòng 383) |
| `gualdagea2026quantized` | thêm vào câu "…which institutions that cannot send queries to external services can deploy on premises [@gupta2025pedllama; @gualdagea2026quantized]"; Limitations: "evidence for a quantized configuration does not transfer to other models, precisions or tasks without local evaluation". | Introduction dòng 65; Limitations |
| `yue2026taughtalike` | "LLM judges have been shown to favor models of their own developer [@yue2026taughtalike]; the Claude arm may be favored for the same reason." | Limitations dòng 393/395 |
| `yang2026nccnesmo` | "LLMs that searched for discrepancies between two guideline systems produced 24%–30% hallucinated discrepancies [@yang2026nccnesmo], consistent with the pair precision of our AI-built counterparts." | Limitations (cặp đối chiếu) hoặc appendix_3 |

### 6.3 Tùy chọn

`wang2026globalhrbench` (appendix_1, ví dụ ngoài y khoa cho H2 và A3), `mapunda2026tanzania` (Implications hoặc appendix_1), `lu2026slmabstention` và `masimov2026escverifier` (RQ3, kiểm định bộ chấm), `eryilmaz2026disagreement` (chỉ sau khi đọc toàn văn).

---

## 7. Danh sách theo dõi (chưa đọc được nội dung)

| Bài | Bản ghi | Lý do theo dõi | Trạng thái |
| --- | --- | --- | --- |
| Eryılmaz B, et al. JMIR AI preprint #109219 | doi:10.2196/109219 (Crossref); Zenodo 10.5281/zenodo.24535805 (v3, 25/11/2026, tài liệu cho phản biện, truy cập hạn chế) | Bất đồng câu trả lời ở 7 mô hình open-weight, đăng ký trước: gần H4 nhất trong y khoa | Trang preprint không hiển thị qua công cụ. Cần đọc toàn văn khi có bản công bố. |
| Mousa AM, Mahmoud-Katheer M. What Does a Guideline-Adherence Score Measure? Interpreting Clinical Large Language Model Evaluations. J Med Syst 2026;50(1):169 (Comment) | doi:10.1007/s10916-026-02495-x (Crossref, PMID 43117611) | Bàn về điểm tuân thủ hướng dẫn đo cái gì; có thể đụng tới câu hỏi "theo hướng dẫn nào, phiên bản nào" | Không có tóm tắt; Springer chuyển hướng đăng nhập. Không trích khi chưa đọc. |
| Park H. Selective Abstention of Local Large Language Models and the Effect of a Public-Data Verification Tool on Korea-Specific Factual Questions. J Korea Soc Comput Inf 2026;31(11):71–81 | doi:10.9708/jksci.2026.31.11.071 (Crossref) | Từ chối của mô hình chạy tại chỗ trên câu hỏi đặc thù quốc gia | Không có tóm tắt trong Crossref. |

---

## 8. Kết quả `scripts/verify_citations.py` trên bản sao tạm

Bản sao script và YAML chỉ gồm 11 mục ở §9, đặt trong thư mục scratchpad của phiên (không phải repo). Lệnh: `PYTHONUTF8=1 .venv/Scripts/python.exe scripts/verify_citations.py` chạy từ thư mục tạm.

| Trạng thái | Số mục | Mục |
| --- | --- | --- |
| `ok` (độ giống tiêu đề 1,0) | 11 | ahn2026referring, nguyenvan2026consultation, wang2026globalhrbench, jiang2026envregulatory, mapunda2026tanzania, yang2026nccnesmo, gualdagea2026quantized, eryilmaz2026disagreement, lu2026slmabstention, masimov2026escverifier, yue2026taughtalike |
| `needs_human_check` | 0 | |
| `MISMATCH` | 0 | |

`manuscript/references.yaml` và `manuscript/citations_verified.json` của repo **không** bị sửa. Lưu ý: tiêu đề Crossref của `eryilmaz2026disagreement` có hậu tố "(Preprint)"; khi bản chính thức ra sẽ có DOI hoặc tiêu đề khác, phải kiểm lại.

---

## 9. Việc người dùng cần làm

| # | Việc | Lý do |
| --- | --- | --- |
| 1 | Quyết định áp các sửa §6.1 (bắt buộc nếu giữ trích GT-FENG) vào `main.md` và appendix_1 | GT-FENG v3 làm sai 4 chỗ hiện có. Lượt này không được sửa các tệp đó. |
| 2 | Quyết định thêm các mục §10 vào `references.yaml` (ưu tiên: ahn, nguyenvan, gualdagea, yue, jiang, yang) | Đã `ok` trên bản sao tạm. |
| 3 | Nếu muốn báo thêm FENG value hoặc top-answer share (§5 R2-1): ghi `docs/DECISIONS.md` và gắn nhãn "khám phá" | Không nằm trong Addendum 4 §17; không được trình bày như phân tích đăng ký trước. |
| 4 | Kiểm thứ tự họ–tên tác giả của `nguyenvan2026consultation` | arXiv ghi "Hoang Nguyen Van", "Trang Kieu Thi Thu"…; DataCite tách sai họ ("Van", "Thu"). |
| 5 | Đọc toàn văn Eryılmaz et al và Mousa & Mahmoud-Katheer khi truy cập được | Chưa đọc được nội dung (§7). |

---

## 10. Khối đề xuất cho `manuscript/references.yaml` (chưa thêm; `checked_by_human: false`)

```yaml
- key: ahn2026referring
  title: 'Referring uncertain answers by decision-model confidence: an exploratory in silico study of Jev, OpenAI Decisions, and Clef on Korean and United States medical licensing examination questions'
  authors: Ahn S
  year: 2026
  venue: Journal of Yeungnam Medical Science 43:80 (Epub 30 November 2026); PMID 43107807
  doi: 10.12701/jyms.2026.43.80
  checked_by_human: false
  source: lit-scout 2026-12-08
  group: moi
  overlap: thap
  note: 'Câu phụ thuộc luật/hành chính Hàn Quốc chiếm 16% câu tiếng Hàn nhưng 33-54% câu sai; 20% câu kém tự tin nhất chứa 56-91% câu sai tiếng Hàn. Đọc tóm tắt PubMed.'
- key: nguyenvan2026consultation
  title: Multi-agent LLM consultation increases agreement but weakens it as a deferral signal in medical question answering
  authors: Nguyen Van H, Kieu Thi Thu T, Mai Xuan T, Pham Tien L, Nguyen Huu D
  year: 2026
  venue: arXiv preprint (v1, 26 November 2026)
  doi: 10.48550/arXiv.2611.35773
  arxiv: '2611.35773'
  checked_by_human: false
  source: lit-scout 2026-12-08
  group: moi
  overlap: thap
  note: 'Qwen3-32B, Llama-3.3-70B, Llama-3.1-8B; MedQA-USMLE và 2.000 câu VM14K (tiếng Việt); AUROC đồng thuận phiếu 62-69 trước hội chẩn, 54-57 sau. Thứ tự họ-tên theo arXiv, cần người dùng kiểm. Đọc toàn văn HTML (mô hình, cách làm).'
- key: wang2026globalhrbench
  title: 'GlobalHRBench: Does Changing the Question Language Change the Legal Answer?'
  authors: Wang Y, Yao Y
  year: 2026
  venue: arXiv preprint (v1, 23 November 2026)
  doi: 10.48550/arXiv.2611.29852
  arxiv: '2611.29852'
  checked_by_human: false
  source: lit-scout 2026-12-08
  group: moi
  overlap: thap
  note: '240 họ câu hỏi luật lao động, 8 khu vực x 8 ngôn ngữ, 9 mô hình; nghiên cứu phụ 4 mô hình x 16 họ với văn bản chi phối, nhiễu xuyên khu vực (đoạn văn, không phải giá trị), bỏ đoạn chi phối. Không lâm sàng. Đọc toàn văn HTML.'
- key: jiang2026envregulatory
  title: "Patterns and Mitigation of Large Language Models' Hallucinations on Environmental Regulatory Facts"
  authors: Jiang J, Tian Y, Tong T, Westerhoff P
  year: 2026
  venue: Environmental Science & Technology 60(46):33400-33412; PMID 43076730
  doi: 10.1021/acs.est.6c06286
  checked_by_human: false
  source: lit-scout 2026-12-08
  group: moi
  overlap: thap
  note: '505 sự kiện quy định Mỹ/Trung Quốc/EU/WHO, tiếng Anh và tiếng Trung; ít ảo giác hơn với sự kiện Mỹ và khi hỏi tiếng Anh; open-weight sai 50-70%, thương mại 7-15%; RAG giúp cả mô hình nhỏ. Đọc tóm tắt PubMed.'
- key: mapunda2026tanzania
  title: 'Evaluation of Large Language Models for Clinical Decision Support in Emergency Medicine: A study of contextual awareness, safety, and accuracy in Tanzania'
  authors: Mapunda EG, Mussa RY, Woodbury S, et al.
  year: 2026
  venue: medRxiv preprint (v1, 30 November 2026)
  doi: 10.64898/2026.11.29.26368995
  checked_by_human: false
  source: lit-scout 2026-12-08
  group: moi
  overlap: thap
  note: '263 vignette cấp cứu theo hướng dẫn và nguồn lực địa phương; 5 LLM (có GPT-OSS-120B, MedGemma-27B) so với bác sĩ, chấm mù; điểm thấp nhất ở context seeking và uncertainty management. Đọc tóm tắt medRxiv API.'
- key: yang2026nccnesmo
  title: 'Large language models for detecting discrepancies between NCCN and ESMO breast cancer guidelines: performance and preference agreement'
  authors: Yang N, Li K, Zhang Y, et al.
  year: 2026
  venue: Journal of Biomedical Informatics 185:105133 (online ahead of print, 28 November 2026); PMID 43110181
  doi: 10.1016/j.jbi.2026.105133
  checked_by_human: false
  source: lit-scout 2026-12-08
  group: moi
  overlap: thap
  note: '72 khác biệt NCCN-ESMO; recall LLM 65,3-83,3%; ảo giác 24,4-30,2%. Liên quan bước dựng cặp đối chiếu. Đọc tóm tắt PubMed.'
- key: gualdagea2026quantized
  title: 'Quantized Language Models for Offline Clinical Support: Evidence Portability and Local Evaluation'
  authors: Gualda-Gea JJ, Camps A, Benito P, Ramos-Casals M, Nhacolo A, García-Basteiro AL
  year: 2026
  venue: Journal of Medical Systems 50(1):172 (Comment); PMID 43130811; PMC13833999
  doi: 10.1007/s10916-026-02501-2
  checked_by_human: false
  source: lit-scout 2026-12-08
  group: moi
  overlap: thap
  note: 'Bình luận khái niệm: tách hiệu ứng lượng tử hóa, hiệu quả hệ offline và tính chuyển giao của bằng chứng; không có số liệu gốc. Đọc toàn văn PMC.'
- key: eryilmaz2026disagreement
  title: 'Deliberate Prompting and Answer Disagreement in Open-Weight Large Language Models for Medical Question Answering: Preregistered Benchmark Evaluation (Preprint)'
  authors: Eryılmaz B, Bahn M, Damm H, Chu B, Bender N, Kleesiek J, Nensa F
  year: 2026
  venue: JMIR AI (preprint)
  doi: 10.2196/109219
  checked_by_human: false
  source: lit-scout 2026-12-08
  group: moi
  overlap: trung_binh
  note: 'CHƯA ĐỌC NỘI DUNG: chỉ bản ghi Crossref và mô tả Zenodo 10.5281/zenodo.24535805 (12 prompt, 7 mô hình open-weight, PubMedQA/MedHallu/LongHealth/BioASQ/MIMIC-IV-ED). Không trích trước khi đọc toàn văn.'
- key: lu2026slmabstention
  title: 'Uncertainty Quantification and Abstention for Small Language Models: A Review with an Empirical Case Study on Domain-Specific Question Answering'
  authors: Lu T
  year: 2026
  venue: Journal of Computing and Electronic Information Management 23(2):98-109
  doi: 10.54097/jceim.283
  checked_by_human: false
  source: lit-scout 2026-12-08
  group: moi
  overlap: thap
  note: 'Ba mô hình cỡ 4B, câu trắc nghiệm y khoa; conformal mất độ phủ khi nguồn hiệu chỉnh khác; hiệu chỉnh theo môn cần vài trăm mẫu. Tạp chí ít tên tuổi; tùy chọn. Đọc tóm tắt Crossref.'
- key: masimov2026escverifier
  title: 'Mitigating Hallucinations in Medical Question Answering on ESC Cardiology Guidelines: Evaluation and Retrieval Optimization'
  authors: Masimov I, Baghirli R, Rashid M
  year: 2026
  venue: arXiv preprint
  doi: 10.48550/arXiv.2611.34427
  arxiv: '2611.34427'
  checked_by_human: false
  source: lit-scout 2026-12-08
  group: moi
  overlap: thap
  note: '160 câu trên 4 hướng dẫn ESC; chỉ 44,7-50,6% nhận định bị bộ kiểm gắn cờ là ảo giác thật; độ tin cậy của bộ kiểm là nút thắt. Tùy chọn. Đọc tóm tắt arXiv.'
- key: yue2026taughtalike
  title: 'Taught Alike, Graded Alike: Why Better Models Make the Same Mistakes'
  authors: Yue L, Vance EA
  year: 2026
  venue: arXiv preprint (v1, 1 December 2026)
  doi: 10.48550/arXiv.2612.02380
  arxiv: '2612.02380'
  checked_by_human: false
  source: lit-scout 2026-12-08
  group: moi
  overlap: thap
  note: 'Lỗi chung do đáp án chuẩn, teacher và giám khảo; giám khảo LLM ưu ái mô hình cùng hãng. Dùng cho giới hạn kiểm tra bằng AI cùng họ Claude. Đọc tóm tắt arXiv.'
```

Sửa đề xuất cho mục đã có:
- `feng2026gtfeng`: `venue` đổi thành "arXiv preprint (v3, 1 December 2026)"; `note` thêm "v3: báo FENG value = (O−N)/(W−N) và xáo trộn theo bang cho 9 mô hình (2 thương mại, 7 open-weight), thêm trợ cấp thất nghiệp và chấm lại FiscalQA Pro (luật thuế Pháp, 11 mô hình, có truy xuất bản hiện hành); vẫn không lâm sàng. Tác giả nêu mốc không tách được thay thế với giá trị mặc định lặp lại."
- `feng2026rightnumber`: `note` có thể thêm "v3 (01/12/2026) chỉ sửa câu chữ".
