# Cập nhật tài liệu trước kết quả chính (27/11/2026)

- **Ngày chạy:** 2026-11-27. **Người thực hiện:** agent lit-scout (AI, skill citation-verification). Không phải người.
- **Lượt trước:** `review/lit/2026-11.md` (đến 18/11/2026), `review/lit/2026-10b.md` (Feng, ProbeGuard).
- **Phạm vi lượt này:** (1) bài mới 01/09–27/11/2026, trọng tâm 10–27/11, và bài quan trọng trước đó bị sót; (2) đối chiếu Bảng 1 của `manuscript/main.md` với bản cuối của các bài được trích; (3) TODO "Chinese-language result"; (4) các TODO-CITE (Korn & Graubard, Holm, model card).
- **Không sửa** `manuscript/main.md`, `manuscript/appendix/*`, `manuscript/references.yaml`, `manuscript/citations_verified.json`. Các mục đề xuất nằm ở §7; đã chạy `scripts/verify_citations.py` trên **bản sao tạm** (§8).
- **Lưu ý về vị trí câu:** `main.md` đang được agent khác tái cấu trúc; phần lớn câu chi tiết về tài liệu đã chuyển sang `manuscript/appendix/appendix_1_extended_background_and_discussion.md` (Multimedia Appendix 1). Số dòng dưới đây là số dòng lúc đọc (27/11, khoảng 15:00; `main.md` 438 dòng). Mỗi câu cần sửa được chép nguyên văn để tìm lại được nếu số dòng đổi.

Mọi dữ kiện thư mục (tiêu đề, tác giả, năm, DOI/arXiv) lấy từ Crossref, DataCite, PubMed E-utilities, medRxiv API hoặc trang nhà xuất bản/arXiv đã mở được. Trích dẫn nguyên văn ≤ 25 từ, kèm vị trí. Không có số liệu nào lấy từ trí nhớ.

---

## 0. Kết luận nhanh

| Câu hỏi | Trả lời |
| --- | --- |
| DR13: có bài nào làm gần như y hệt? | **Không.** Không có bài nào đo LLM theo hướng dẫn quốc gia, truy từng giá trị sai về nguồn nước ngoài có tên hoặc bản cũ có tên, và so với một mồi (chance baseline). Không bài nào về hướng dẫn Bộ Y tế Việt Nam. Không cần block. |
| Rủi ro trùng mới, mức cao nhất | **GT-FENG** (Feng J, arXiv 2611.18279, 13/11/2026; v2 16/11). Khung tổng quát quy câu sai về luật có tài liệu theo khu vực, thời điểm, định nghĩa; có thứ tự ưu tiên, định lý "không xác định được nguồn khi hai nguồn trùng giá trị", và **định nghĩa một mốc ngẫu nhiên** ("local perturbation baseline", Rule 7). Không lâm sàng; ví dụ áp dụng (Medicaid) không báo kết quả của mốc này. Câu "none separates guideline-attributable errors from chance agreement" vẫn đúng cho nghiên cứu lâm sàng, nhưng phải trích GT-FENG và thu hẹp tuyên bố. |
| Sai sót trong bản thảo phát hiện lượt này | (1) **AusClinBench có báo tỉ lệ**: ở §3.11 (thí nghiệm chỉ chạy tháng 7, 10 mô hình), 153/571 câu sai phân loại được: 66% theo quy tắc Úc đã bị thay, 22% theo quy tắc nước khác, 12% không có trong quy tắc nào. Câu "reported as examples rather than rates" và "as examples at most" vì vậy sai một phần. (2) **TempoMed-Bench có đối chứng gần với mồi**: mỗi câu trắc nghiệm có phương án bản cũ và hai phương án nhiễu không thuộc bản nào; bảng kết quả báo tỉ lệ chọn từng loại. Ô "Chance-coincidence control: No" cần sửa thành "Partial". (3) Wang & Suresh dùng "Chinese", không phải "Mandarin Chinese". (4) Zhou et al: xung đột là giữa "international protocols (e.g., NCCN)" và hướng dẫn quốc gia Trung Quốc, không chỉ "US". |
| Bài lâm sàng mới cần trích | **Türksayar 2026** (Acad Radiol, doi 10.1016/j.acra.2026.11.014): khi phân loại CIRSE mới thay bản cũ, 36,5% câu trả lời closed-book là bậc đã bị thay; có tiêu chí hiện hành thì cả 4 mô hình đúng 64/64. Đây là "tỉ lệ đáp án theo bản cũ" trong y khoa, so được với A1/A3. |
| Việt Nam | Không có bài mới nào đánh giá LLM theo hướng dẫn Bộ Y tế (PubMed toàn thời gian, DataCite, Crossref theo tiền tố tạp chí Việt Nam, tapchiyhocvietnam.vn). Có ViAdminShift (cập nhật tri thức sau sáp nhập tỉnh 2025, lưu đáp án trước cải cách) và một bản thể luật Việt Nam (36% câu trả lời viện dẫn luật hết hiệu lực); cả hai không phải y khoa. |
| Đề xuất thêm vào references.yaml | 10 mục có DOI/arXiv (tất cả `ok`, độ giống tiêu đề 1,0) và 2 model card (URL, `needs_human_check`). Xem §7–§8. |

---

## 1. Cách tìm và giới hạn

| Nguồn | Cách tìm | Kết quả |
| --- | --- | --- |
| DataCite (`client-id=arxiv.content`) | 10 truy vấn theo trường `titles.title` và `descriptions.description` (hướng dẫn lâm sàng; quốc gia/khu vực/jurisdiction; outdated/temporal/superseded/cutoff; Vietnamese/Vietnam; conformal/selective/abstention/risk control; cultural/geographic/multilingual/low-resource; standard of care; attribution/substitution; Southeast Asia; knowledge conflict), hai cửa sổ 10–28/11 và 01/09–10/11 | 97 bản ghi (10–28/11) và 438 bản ghi (01/09–10/11), 422 chưa có trong các báo cáo trước. Thêm truy vấn toàn thời gian cho "Vietnamese + medical" và "local/national/US-centric guidelines". |
| PubMed E-utilities | 8 truy vấn `esearch` (edat 2026/09/01–2026/11/27), `esummary`, `efetch` lấy tóm tắt; thêm 1 truy vấn toàn thời gian LLM AND Vietnam | 196 PMID (Sep–Nov); 30 PMID cho Việt Nam, không bài nào về hướng dẫn lâm sàng. |
| Crossref | 12 truy vấn `query.bibliographic` (created 10–27/11); 5 tiền tố tạp chí Việt Nam (10.51298, 10.52852, 10.32895, 10.52163, 10.52389) × 6 từ khóa (created từ 01/09) | 377 DOI; tạp chí Việt Nam: chỉ bài AI hình ảnh và khảo sát thái độ. |
| medRxiv API | Quét toàn bộ 5.536 bản đăng 01/09–27/11, lọc LLM + chủ đề | 62 bản, 2 đã biết. |
| arXiv (arxiv.org/abs, /html, /pdf) | Lịch sử phiên bản và toàn văn của các bài trong Bảng 1 và GT-FENG | Đọc toàn văn: CPGBench, TempoMed-Bench, Wang & Suresh, Feng v2, GT-FENG v2, ChronoEvo v2, ProbeGuard (HTML); AusClinBench (PDF v1). |
| Trang nhà xuất bản | Frontiers (Zhou et al, toàn văn HTML); PMC efetch (Bazerbachi et al, toàn văn XML) | Đọc toàn văn. |
| tapchiyhocvietnam.vn | Ô tìm kiếm của trang: ChatGPT, DeepSeek, Claude, LLM, Copilot, chatbot, Gemini, "mô hình ngôn ngữ lớn", "trí tuệ nhân tạo" | "Không có kết quả phù hợp" cho ChatGPT, DeepSeek, Claude, LLM, Copilot; "Gemini" ra 2 kết quả, 1 bài LLM (X-quang ngực, không liên quan hướng dẫn); hai cụm tiếng Việt quá thời gian. Như lượt trước, bộ tìm kiếm của trang không đáng tin. |

**Giới hạn:** `export.arxiv.org` trả HTTP 429 (dùng DataCite và arxiv.org thay); Semantic Scholar trả HTTP 429 cả hai lần, nên không dùng được; Statistics Canada trả 403 và JSTOR trả trang "Client Challenge" (§4). Lọc theo từ khóa có thể sót bài dùng thuật ngữ khác. Türksayar 2026, Jia 2026, EM-BENCH và các bài chỉ ghi "tóm tắt" ở §5 mới đọc tóm tắt, chưa đọc toàn văn.

---

## 2. Bài mới hoặc bị sót (đã mở bản ghi)

Mỗi dòng có hai câu: bài làm gì; khác đề tài ở đâu và nên trích ở đâu.

### 2.1 Truy nguồn câu sai, chuẩn theo khu vực, phiên bản

| Bài | ID | Mức trùng | Làm gì / khác gì | Đặt ở đâu |
| --- | --- | --- | --- | --- |
| Feng J. GT-FENG: General Theory of Factual Evaluation and Normative Grounding in Language Models. arXiv 2026 (v2, 16/11/2026) | 10.48550/arXiv.2611.18279 | **cao (khái niệm)** | Định nghĩa đúng theo ngữ cảnh (quantity, jurisdiction, time, definition), tập khớp M của câu sai với mọi quy tắc có tài liệu, nhãn "shift" (J = khu vực khác, T = thời điểm khác), mơ hồ nguồn, mức tham chiếu lồng nhau và Rule 7 "local perturbation baseline" (thay đáp án bằng các giá trị lân cận A + i, E = O − N, p qua hoán vị). Áp dụng lại dữ liệu Medicaid của Feng 2026: đủ hồ sơ của bang được hỏi làm số câu chỉ khớp bang khác giảm 68–78%; hơn nửa câu sai ổn định khớp từ hai nguồn trở lên. Không lâm sàng, không điều kiện ngữ cảnh, không ngôn ngữ, không từ chối; bảng kết quả chỉ báo O (§4.3 mục 7: "O for each family of interest"), không báo E. | Introduction (đoạn truy nguồn), Discussion (Feng), Methods (strict L4 và giá trị MoH dùng ở nơi khác). |
| Türksayar O, Özgül H, Dablan A, et al. Large Language Models and a Recently Revised Radiology Classification: Modified CIRSE Grading With and Without Current Criteria. Acad Radiol 2026 (online 20/11/2026), PMID 43064601 | 10.1016/j.acra.2026.11.014 | trung bình | 64 vignette, 4 mô hình thương mại, closed-book và có tiêu chí hiện hành, 3 lượt. Tóm tắt: "Across all three closed-book runs, superseded grades accounted for 36.5% of responses"; "all four models achieved 64 of 64 with the criteria supplied". Một phân loại châu Âu, không có chuẩn quốc gia, không có nguồn nước ngoài, không có mồi. | Introduction (kiến thức lỗi thời), Discussion (A3, trục phiên bản). |
| Nicolaysen EB. norregel: a preregistered benchmark of dated numeric values in Norwegian law. arXiv 2026 | 10.48550/arXiv.2610.29207 | thấp | 916 giá trị số trong luật Na Uy, mỗi mục có lịch sử theo ngày, phân loại correct/outdated/wrong/uninterpretable, hai lượt đăng ký trước. H1 (outdated nhiều hơn sau cutoff) không vững khi chỉ tính giá trị gần nhất (phân tích S8). Pháp luật, không lâm sàng; bài học phương pháp gần với quy tắc "direct predecessor" của đề tài. | Discussion (trục phiên bản), tùy chọn. |
| Hisada S, Orimo K, Igarashi K, et al. JHealthBench-L: Clinician-Reviewed Localization of HealthBench for Rubric-Based Medical LLM Evaluation in Japan. arXiv 2026 | 10.48550/arXiv.2611.34024 | thấp | Rubric dịch máy giữ quy tắc lâm sàng nước ngoài; bản địa hóa lật kết luận ở 17,7% tiêu chí đã sửa. Chuẩn nước ngoài nằm trong **benchmark**, không phải trong câu trả lời của mô hình. | Introduction hoặc Discussion (lý do cần đáp án theo chuẩn quốc gia), tùy chọn. |
| Munira S, Kabir MA. Does Country Matter? Evaluating Geographic Sensitivity of LLMs in Zero-Shot CKD Screening. arXiv 2026 | 10.48550/arXiv.2611.08507 | thấp | Qwen3 8B và Mistral 7B; đổi quốc gia (25 nước) khi giữ nguyên dữ liệu lâm sàng làm đổi dự đoán CKD dương tính. Không có hướng dẫn hay nguồn cạnh tranh. | Introduction (gợi ý quốc gia thay đổi đầu ra của mô hình nhỏ), tùy chọn. |
| Zhao Z, Yang X, Gu B, et al. An evidence-traceable benchmark of clinical reasoning in large language models. arXiv 2026 | 10.48550/arXiv.2611.13562 | thấp | Med Evidence Bench: 1.536 mục tiếng Trung, mỗi tiêu chí gắn với "a versioned source-text span". Gần với cách đề tài gắn mẩu với trích nguyên văn có phiên bản; không có nguồn cạnh tranh. | Tùy chọn. |
| Nguyen N, Perice L, Sangal RB, et al. EM-BENCH: A Reproducible Framework for Benchmarking Guideline-Concordant Clinical Decision Making in LLMs. medRxiv 2026 | 10.64898/2026.10.27.26366650 | thấp | 210 vignette nhị phân theo ACEP, chấm tất định, 149 cấu hình của 79 mô hình. Một chuẩn của Mỹ, không có trục quốc gia hay phiên bản. | Tùy chọn (chấm tất định theo hướng dẫn). |
| Jia M, Lam FYN, Wang X. Language and cultural prompts influence LLMs' responses to culturally anchored mental health attitudes. PEC Innov 2026;9:100505 | 10.1016/j.pecinn.2026.100505 | thấp | Thiết kế 2×2 ngôn ngữ (Trung/Anh) × bối cảnh (Trung Quốc/Mỹ) trên ChatGPT-4o và DeepSeek-V3; tiếng Anh làm tăng mức trầm cảm được đánh giá. | Discussion H2, tùy chọn. |

Ngoài y khoa, đáng biết nhưng không cần trích: Cymbler et al 2026 (arXiv 2608.09393, RAG luật thuế Pháp lấy nhầm phiên bản đang hiệu lực), Sobhani et al 2026 (arXiv 2608.08512). Cả hai được GT-FENG trích.

### 2.2 Tiếng Việt

| Bài | ID | Mức trùng | Làm gì / khác gì |
| --- | --- | --- | --- |
| Lam PBN, Anh NT. ViAdminShift: A Vietnamese Benchmark for Event-Level Knowledge Updates Built from the 2025 Administrative Reform. arXiv 2026 | 10.48550/arXiv.2611.03171 | thấp | 7.995 mục tiếng Việt về sáp nhập tỉnh ngày 1/7/2025; lưu đáp án trước cải cách, thiết kế 2×2 có đơn vị không đổi làm đối chứng; nhiều mô hình chỉ trả tỉnh cũ. Là bằng chứng tiếng Việt về đáp án theo "bản cũ", nhưng không phải y khoa. Thứ tự họ–tên theo DataCite (family "Lam", "Anh") cần kiểm. |
| Bui KHN, Minh QT. Vietnamese Legal Ontology: Every legal answer, traced to the article that grounds it. arXiv 2026 | 10.48550/arXiv.2611.11426 | thấp | Đồ thị tri thức từ kho hỏi–đáp pháp luật Việt Nam: "36% of the 78,361 answers whose citations resolve now cite a law that is no longer in force". Đây là kho dữ liệu người viết, không phải đánh giá LLM. |
| Nguyễn Ngọc Trung, Lâm Tuệ Khanh, Phan Thúy Quỳnh, et al. Đánh giá hiệu quả phân tích hình ảnh X quang phổi thẳng theo Gemini 2.5 Pro tại Bệnh viện Đại học Y Thái Bình. Tạp chí Y học Việt Nam 2026;560(1) | 10.51298/vmj.v560i1.17761 | thấp | Bài LLM duy nhất trên tapchiyhocvietnam.vn tìm được lượt này; đánh giá ảnh, không phải hướng dẫn. Không cần trích. |

PubMed (toàn thời gian, LLM AND Vietnam): 30 bài, không bài nào đánh giá LLM theo hướng dẫn lâm sàng. DataCite (Vietnamese + medical): không có benchmark QA y khoa tiếng Việt mới kể từ VM14K, ViMedAQA, ViHERMES và VietMed-MCQ.

### 2.3 Từ chối chọn lọc và conformal

| Bài | ID | Mức trùng | Làm gì / khác gì |
| --- | --- | --- | --- |
| Kontogeorgis N, Krezer P, Kladny KR, et al. A Clinical Evaluation of Conformal Prediction for Chest Radiograph Report Generation. arXiv 2026 | 10.48550/arXiv.2611.10288 | thấp | Nhãn chấp nhận tự động dùng trong CP bỏ sót lỗi có ý nghĩa lâm sàng so với nhãn bác sĩ X quang. Ủng hộ câu "a certificate is only as valid as the reference labels". Tùy chọn. |
| Si F, Yang T, Tu Y, Li X. Conformal selective answering with hidden-state probes controls FDR on HaluEval but fails under domain shift in small language models. Adv Eng Innov 2026;17(12) | 10.54254/2977-3903/2026.39108 | thấp | FDR đạt mục tiêu trong miền nhưng lên 0,409 khi đổi miền. Ủng hộ việc báo chuyển giao sang hướng dẫn chưa thấy (regime b) mà không kèm bảo đảm. Tạp chí ít tên tuổi; chỉ trích nếu cần. |

Không có bài conformal/LTT mới nào cho QA y khoa theo hướng dẫn quốc gia. ProbeGuard vẫn là bài gần nhất (đã trích).

---

## 3. Đối chiếu Bảng 1 (main.md dòng 49–61) với bản cuối

Phiên bản đã đọc: Wang & Suresh v1 (29/5/2026, bản duy nhất); Bazerbachi et al bản in Eur Radiol (PMC13574872); Zhou et al bản Frontiers; CPGBench v1 (bản duy nhất); TempoMed-Bench v1 (bản duy nhất); Feng **v2** (12/10/2026); ProbeGuard v1; AusClinBench v1 (PDF "Version of 23 October 2026. Benchmark release 1.4.1"); ChronoEvo **v2** (9/11/2026). Crossref không có bản tạp chí của các preprint này.

| Dòng | Ô | Hiện ghi | Đề xuất | Bằng chứng (≤ 25 từ, vị trí) |
| --- | --- | --- | --- | --- |
| Wang & Suresh | Languages | English and Mandarin Chinese | **English and Chinese** | "two input languages (English and Chinese)" (§1 Introduction). Bài không dùng từ "Mandarin". |
| Wang & Suresh | Models | Deployed LLMs developed in the US or China | Seven LLMs, four US-developed (Llama-3.1-8B, Claude-Haiku-4.5, GPT-5.4, Gemini-3-Flash) and three China-developed (Qwen3-8B, Qwen3.5-9B, DeepSeek-Chat) | Bảng 1 của bài (danh sách mô hình); "seven LLMs developed by organizations in the United States or China" (§1). Đáng nêu: có Qwen3-8B và một Claude Haiku. |
| Wang & Suresh | Unit | …responses manually classified… | Đúng. Có thể thêm "60 prompts × 2 languages × 3 system-prompt conditions; 2,520 responses, one bilingual annotator" | "All 2,520 responses were manually annotated by a single bilingual annotator" (§3.4). |
| Bazerbachi | các ô | — | Đúng. Có thể ghi rõ "30 vignettes" và tên mô hình nhỏ "MedGemma 1.5 4B". | "Thirty clinical vignettes presenting conflicting guidelines were evaluated by GPT-o3, Mistral Large, and DeepSeek R1" (Abstract); "a biomedical LLM (MedGemma 1.5 4B, Google)" (Introduction). |
| Zhou | Unit | …divergence between US (NCCN) and Chinese (CSCO) guidelines | …manual classification of the 76 explainable of GPT-5's 140 errors; 43.4% (33/76) as conflicts between international protocols (e.g., NCCN) and Chinese national guidelines (CSCO) or textbooks | "Out of the 140 total incorrect responses generated by GPT in the original Chinese question bank, 64 were excluded" (§3.6); "Type B (43.4%, 33/76), involved answers that were valid under international protocols (e.g., NCCN guidelines or Western dosing standards) but inconsistent with Chinese national guidelines" (§3.6, Table 5). |
| Zhou | National standard | …US guidelines as the competing standard in the error analysis | …international (NCCN or Western) guidelines as the competing standard | như trên. |
| Zhou | Models | Two domestic Chinese and two international models | Đúng; có thể ghi tên: Qwen 3 Max, DeepSeek V3.2; GPT-5, Gemini 2.5 Flash | Abstract (Methods). |
| CPGBench | Unit | …checked by clinicians | 32,155 recommendations from 3,418 guidelines (2015–Aug 2025) of 9 countries/regions and 2 international organizations; one DeepSeek-R1-generated conversation each; Judge-LLM (GPT-4o) scoring; judge checked on 600 responses by clinicians or postgraduate medical students | "we employ a Judge-LLM (e.g., GPT4o) to determine whether the output includes the ground-truth CPG recommendation" (§4.5); "all annotators are clinicians or postgraduate level medical students" (§4.6). |
| CPGBench | Version | Publication date recorded; supersession analysis unclear | **No supersession analysis**; documents filtered by publication date (2015 or later); a qualitative review of 20 GPT-4o answers on guidelines published after its release | "We further retain only documents published in or after 2015" (§2.2); "Manual inspection of 20 cases reveals several reasons for such 'post-release' adherence" (§2.4). |
| CPGBench | Languages | Unclear | **English, German and Chinese** (generated conversations) | "Prompts 7,8,9 are used for generating English, German and Chinese conversations, respectively" (§4.3); Table 2 dòng "CPGBench (ours)". |
| CPGBench | Models | Leading LLMs; identities and sizes unclear in the abstract | **Eight LLMs released April 2024–August 2025**: GPT5, GPT4o (sizes not stated), Deepseek-R1 (671B), Qwen3-32B, Baichuan-m2-32B, Qwen3-4B-inst, Huatuo-o1-7B, Llama3-8B-inst (names as in the paper) | "8 leading LLMs released between April 2024 and August 2025" (Abstract); Table 1 (cột Size). |
| CPGBench | National standard | …no cross-standard attribution reported | Đúng. Nên thêm: models were also asked to name the source guideline ("title grounding"; at most 29.68%) | "only corresponding titles can be correctly referenced, revealing the gap between knowing the guideline content and knowing where they come from" (Abstract; con số ở Table 1). Đây là mô hình tự nêu nguồn, không phải truy nguồn câu sai. |
| TempoMed-Bench | Unit | Time-specific questions… | 721 five-option MCQs built from 721 difference pairs within 3,411 PubMed Central guideline lineages; options: up-to-date, outdated, two distractors, "I don't know" | §3.1 (MCQ Generation; Analysis of the TempoMed-Bench). |
| TempoMed-Bench | Chance control | No | **Partial: two plausible distractors that match neither version; shares of outdated and distractor choices reported per model, not compared** | "two clinically plausible distractor options that align with neither of the two" (§3.1). Table 1 của bài có cột "Outdated (%)" và "Distractor (%)" (ví dụ GPT-5: 15,05 và 2,87; Llama-3.1-8B: 25,29 và 14,01). |
| TempoMed-Bench | Languages | Unclear | English (not stated explicitly; prompts and example items are in English) | Appendix C.2 và Listing 17 (tiếng Anh). Bài không có câu nêu ngôn ngữ, nên ghi "not stated; English items". |
| TempoMed-Bench | Models | Several LLMs, with and without search tools | 14 LLMs (GPT-5, GPT-4.1, GPT-4o, GPT-OSS-20B, Llama-3.1-8B, Llama-3.2-3B, Qwen2.5-14B/7B, Qwen3-4B, MedGemma-27B/4B/1.5-4B, Gemma-3-4B, OLMo-3-7B); agentic retrieval (ToolUniverse, Biomni) with GPT-4.1 and GPT-5 | Table 1 và Table 3 của bài (§4.1, §4.4). |
| TempoMed-Bench | National standard | None | None; each question names its source guideline and year (professional societies of several countries, e.g., Korean and Spanish) | "The question must explicitly cite the guideline source and year." (Listing 17); ví dụ KSSO và SEOM (Appendix C.1). |
| Feng | các ô | — | Đúng với v2. Ô Version có thể ghi chính xác "every edition 2018–2024". | "L3 (primary) uses every edition 2018–2024" (chú thích Figure 3); mô hình: "Claude Sonnet 5.5 and GPT-5.6 Sol" (§2). |
| ProbeGuard | Models | …a medical 8B model… | Đúng; tên: HuatuoGPT-o1-8B. Unit: MedQA, MMLU-Pro medicine, MedMCQA (MedXpertQA làm tham chiếu khó) | §4 "Substrate and backbones"; §4 benchmarks. |
| AusClinBench | Version | Partial: keys checked against the current edition; answers giving an older rule reported as examples, not rates | **Partial: keys checked against the current edition; in an exploratory July run (ten models), 153 of 571 blind wrong answers could be classified: 66% a superseded Australian rule, 22% another country's rule, 12% no rule** | "the July run gave 571 blind wrong answers" và "153 answers could be classified: 66% gave a superseded Australian rule (stale), 22% a rule from another country" (§3.11 "July-only experiments (version 1.0, ten models)"). Câu "examples, not rates" chỉ áp dụng cho 20 câu về người Thổ dân (§3.8). |
| AusClinBench | Chance control | No | Đúng (loại "fabricated" là giá trị không có trong quy tắc nào, không phải đối chứng ngẫu nhiên). | §3.11. |
| AusClinBench | Models | Commercial and large open-weight models through API providers | 28 models via one API layer (OpenRouter); providers' quantization of open-weight models not recorded | "The quantisation each provider used for open-weight models was not" [recorded] (§2.3). |
| ChronoEvo | Unit | …judged by an LLM, with a clinician subsample | …judged by two LLM evaluators (GPT-5 primary, GPT-5.6 Sol), with 300 responses adjudicated by two clinicians | v2: "The dissociation persisted across 14 models and two semantic evaluators" (§3 Discussion); §2.8. |
| ChronoEvo | Languages | Unclear | English (not stated; built from the TempoMed-Traj lineages of PubMed Central guideline articles) | "The source TempoMed-Traj dataset is publicly available" (Data availability); mục 4.1 dùng PMID. |

**Cảnh báo cho cột "Chance-coincidence (decoy) control":** nếu đề tài viết "No" cho mọi bài trước, phải sửa TempoMed-Bench thành "Partial" như trên. Nên thêm dòng GT-FENG vào Bảng 1 (hoặc ít nhất ghi chú dưới bảng), vì đây là bài duy nhất định nghĩa mốc ngẫu nhiên cho truy nguồn câu sai:

| GT-FENG [@feng2026gtfeng] | Framework for attributing wrong answers to documented rules indexed by jurisdiction, time and definition; instantiated on Medicaid thresholds | Defined (local perturbation baseline, Rule 7) but not reported in the instance | Yes: time is a coordinate; nested reference levels | English | Two commercial models (reused data of Feng 2026) | Sub-national, not clinical | No |

---

## 4. TODO ở dòng 44 ("check the Chinese-language result against the original")

**Làm rõ:** TODO này gắn với câu trích **Wang & Suresh** [@wang2026jurisdictional], không phải Zhou et al. Câu chi tiết hiện nằm ở `appendix_1…md` dòng 11 ("about half of the Mandarin Chinese responses a Chinese one"); `main.md` dòng 44 chỉ còn câu rút gọn và TODO. Đã kiểm cả hai bài.

**Wang & Suresh (arXiv 2606.00333 v1, toàn văn HTML).** Kết quả tiếng Trung **đúng**, nhưng phải sửa "Mandarin Chinese" thành "Chinese":
- §4.1 "Input Language and Institutional Framework", đoạn về điều kiện forced-single-answer: "74.5% of responses to English input adopt a U.S. framework, while 53.3% of responses to Chinese input adopt a China framework." (gộp bảy mô hình, "pooling across all seven models").
- Câu đề xuất (appendix_1 dòng 11): "…when forced to give a single answer to legal and administrative questions, 74.5% of English-language responses adopted a US framework and 53.3% of Chinese-language responses a Chinese one, pooled across seven models [@wang2026jurisdictional]." Sau đó xóa TODO.

**Zhou et al (Frontiers in Oncology 2026;16:1808714, toàn văn HTML trên frontiersin.org).** Câu hiện có đúng về hướng nhưng sai về phạm vi chuẩn cạnh tranh:
- Hiện ghi (appendix_1 dòng 11): "Manual review of a frontier model's errors on a Chinese radiation oncology examination attributed a substantial share of them to divergence between US and Chinese guidelines".
- Bằng chứng: §3.6 "Mechanistic analysis of failure modes of GPT-5": 76 trong 140 câu sai có lời giải thích được phân loại tay; "Type B (43.4%, 33/76), involved answers that were valid under international protocols (e.g., NCCN guidelines or Western dosing standards) but inconsistent with Chinese national guidelines" (Table 5). Giới hạn của bài: "the error taxonomy was manually annotated" (Discussion, giới hạn thứ tư).
- Câu đề xuất: "Manual classification of the 76 explainable errors of one frontier model (GPT-5) on a Chinese radiation oncology examination attributed 43% of them to conflicts between international protocols, such as NCCN guidelines, and Chinese national guidelines [@zhou2026localization]."

---

## 5. TODO-CITE

| Vị trí (lúc đọc) | Marker | Đề xuất | Trạng thái kiểm |
| --- | --- | --- | --- |
| main.md dòng 166; appendix_6 dòng 35 | `[TODO-CITE Korn and Graubard 1998]` | `[@korn1998survey]` (mục đã có) | Không có DOI. Crossref không có bản ghi; Statistics Canada trả HTTP 403 hôm nay (PDF đã mở được ngày 27/09, xem `note` của mục). Bằng chứng độc lập: danh mục tham khảo Crossref của Ward 2019 (doi:10.1177/1536867x19874221) ghi "Korn E. L., 1998, Survey Methodology, vol 24, first page 193". **Cần người dùng xác nhận (HG7.3).** |
| main.md dòng 166; appendix_6 dòng 43 | `[TODO-CITE Holm 1979]` | `[@holm1979sequential]` (mục đã có) | Không có DOI (doi.org/10.2307/4615733 không phân giải; Crossref không có). JSTOR trả "Client Challenge". Bằng chứng độc lập: danh mục tham khảo Crossref của Bretz et al 2009 (doi:10.1002/sim.3495) ghi "Holm S, 1979, Scandinavian Journal of Statistics, vol 6, first page 65". **Cần HG7.3.** |
| main.md dòng 105; appendix_4 dòng 11 | `[TODO-CITE Vistral model card, nguyen2023vistral, URL only, HG7.3]` | `[@nguyen2023vistral]`; đổi "accessed 27 September 2026" thành ngày người dùng kiểm | Trang https://huggingface.co/Viet-Mistral/Vistral-7B-Chat mở được 27/11/2026 (repo tạo 14/01/2024, sửa lần cuối 27/02/2024, commit d331b64e…, gated "manual", giấy phép afl-3.0; README thô trả 401 vì gated). Khối BibTeX trên trang: tác giả "Chien Van Nguyen, Thuat Nguyen, Quan Nguyen, Huy Nguyen, Björn Plüster, Nam Pham, Huu Nguyen, Patrick Schramowski, Thien Nguyen", tiêu đề "Vistral-7B-Chat - Towards a State-of-the-Art Large Language Model for Vietnamese", năm 2023. Không có arXiv hay DOI. **Cần HG7.3.** |
| appendix_4 dòng 11 | `[TODO-CITE model cards]` sau "Qwen3-8B lists Vietnamese among its supported languages, Sailor2-8B-Chat was further pretrained for Southeast Asian languages, and Vistral-7B-Chat was adapted for Vietnamese" | `[@qwen2025blog; @dou2025sailor2; @nguyen2023vistral]` hoặc thêm hai model card mới ở §7 | Model card Qwen3-8B (https://huggingface.co/Qwen/Qwen3-8B; tạo 27/04/2025, sửa 26/07/2025, commit b968826d…) chỉ ghi "Support of 100+ languages and dialects", **không liệt kê tiếng Việt**. Tiếng Việt có trong blog Qwen3 (mục `qwen2025blog`, mở được 27/11/2026 qua WebFetch: hàng "Austroasiatic \| Vietnamese, Khmer", đăng 29/04/2025) và báo cáo kỹ thuật ghi "119 languages and dialects" (tóm tắt DataCite của 2505.09388). Vì vậy câu về Qwen3-8B phải trích blog hoặc báo cáo kỹ thuật, không phải model card. Model card Sailor2-8B-Chat (https://huggingface.co/sail/Sailor2-8B-Chat; tạo 03/12/2024, sửa 20/02/2025, commit 577d5b27…): "continuously pre-trained on 500B tokens to support 15 languages", danh sách có Vietnamese; trích dẫn chính thức là `dou2025sailor2` (đã `ok`). Vistral: "Extend the tokenizer of Mistral 7B to better support Vietnamese" và "Perform continual pre-training for Mistral over a diverse dataset of Vietnamese texts". Hai model card mới: **cần HG7.3.** |

Ghi chú nhỏ: `note` của `dou2025sailor2` ghi "13 ngôn ngữ Đông Nam Á"; model card ghi 15 ngôn ngữ, gồm tiếng Anh và tiếng Trung (13 + 2), nên không mâu thuẫn.

---

## 6. Danh sách ưu tiên và câu cần sửa

### 6.1 Must cite / must fix

1. **AusClinBench: sửa mô tả "examples, not rates"** (đã trích, mô tả sai một phần).
   - `appendix_1` dòng 11, hiện: "…and some wrong answers gave an older Australian rule or another country's rule, reported as examples rather than rates [@epstein2026ausclinbench]."
     Đề xuất: "…and, in an exploratory run of ten models, 66% of the 153 classifiable blind wrong answers (of 571) gave a superseded Australian rule and 22% another country's rule [@epstein2026ausclinbench]."
   - `appendix_1` dòng 19, hiện: "…and reported answers that gave an older Australian or another country's rule as examples [@epstein2026ausclinbench]; our atoms count such answers as rates and compare them with a decoy baseline."
     Đề xuất: "…and classified about a quarter of the wrong answers of an exploratory run as a superseded Australian rule, another country's rule or no rule [@epstein2026ausclinbench]; our grader labels every answer, names the source system and version, and compares foreign matches with a decoy baseline."
   - `main.md` dòng 363 (bản đọc lần hai, khoảng 15:20; câu này đã đổi một lần trong lúc rà), hiện: "Other studies reported answers that followed an older or another country's rule as examples, by manual review or for one guideline system [@epstein2026ausclinbench; @zhou2026localization; @siepmann2025hepatitisb]; our attribution is automatic, value-level, counted as rates against a chance baseline…"
     Đề xuất: "Other studies attributed part of the wrong answers to an older or another country's rule, for the classifiable wrong answers of one exploratory run or the explainable errors of one model [@epstein2026ausclinbench; @zhou2026localization; @turksayar2026cirse], or studied one guideline system [@siepmann2025hepatitisb]; our attribution is automatic over every answer, value-level, compared with a chance baseline…"
   - Bảng 1, ô Version của AusClinBench: như §3.

2. **Câu "as examples at most" (cả main.md và appendix_1).**
   - `main.md` dòng 46, hiện: "The clinical studies above report answers that follow another country's or an older rule as examples at most; none separates guideline-attributable errors from chance agreement with an arbitrary value."
   - `appendix_1` dòng 15, hiện: "The clinical studies above grade answers against the asked guideline by clinician judgment or exact matching, and report answers that follow another country's or an older rule as examples at most; none separates guideline-attributable errors from chance agreement with an arbitrary value."
   - Đề xuất (main.md): "Clinical studies report answers that follow another country's or an older rule as examples or as shares of the classified wrong answers [@epstein2026ausclinbench; @zhou2026localization; @turksayar2026cirse]; none compares such matches with chance agreement with an arbitrary value, a baseline so far defined only for non-clinical rules [@feng2026gtfeng]."
   - Đề xuất (appendix_1, thêm sau câu trên): "TempoMed-Bench offers an outdated-version option and two distractors that match neither version and reports how often each was chosen, but does not compare them [@guan2026temporal]."

3. **GT-FENG [@feng2026gtfeng]** (mới, rủi ro trùng cao nhất về khái niệm).
   - `main.md` dòng 46, sau câu Feng 2026, thêm: "A general framework for such attribution shows that a wrong value shared by two documented rules cannot be attributed to either from the answer alone, and defines a local-perturbation chance baseline [@feng2026gtfeng]."
   - `main.md` dòng 65, hiện: "US-centered defaults, the benefit of supplying guideline text, rule-based evaluation, attribution of wrong answers to another jurisdiction and national-guideline benchmarks have all been reported before. To our knowledge, the combination studied here has not: value-level attribution with a decoy control, for a Southeast Asian national standard…"
     Đề xuất: "…attribution of wrong answers to another jurisdiction or an older rule, a chance baseline for such attribution in non-clinical rule domains [@feng2026gtfeng] and national-guideline benchmarks have all been reported before. To our knowledge, the combination studied here has not: value-level attribution against a pre-specified decoy for clinical guidance, for a Southeast Asian national standard…"
   - `main.md` dòng 363, câu "Feng showed that substitution counts depend on how complete the reference set of the asked jurisdiction is [@feng2026rightnumber]; our MoH reference set is less complete…", và `appendix_1` dòng 21, câu "…adds a decoy baseline that the Medicaid design lacked…": thêm "; it differs from the local-perturbation baseline later defined in GT-FENG [@feng2026gtfeng] in being one value per atom, frozen before the runs, matched to the nearest conflicting foreign value and tested as the primary hypothesis." Cũng nên nêu Proposition 3 ở chỗ bàn strict L4 (giá trị MoH dùng ở nơi khác): đây chính là trường hợp "source ambiguity".
   - Bảng 1: thêm dòng GT-FENG (§3) hoặc ghi chú dưới bảng.

4. **Wang & Suresh:** "Mandarin Chinese" → "Chinese" (Bảng 1 ô Languages; appendix_1 dòng 11); thay "about half" bằng "53.3%" nếu muốn chính xác; xóa TODO (§4).

5. **Zhou et al:** "US and Chinese guidelines" → "international protocols, such as NCCN guidelines, and Chinese national guidelines" (appendix_1 dòng 11 và 19; Bảng 1 ô Unit và National standard; §4).

6. **CPGBench và TempoMed-Bench:** điền các ô "Unclear" như §3; xóa TODO dưới Bảng 1 sau khi sửa.

7. **Türksayar 2026 [@turksayar2026cirse]** (mới, lâm sàng).
   - `main.md` dòng 44, câu "LLMs also rely on outdated medical recommendations [@wu2025driftmedqa; @vladika2025factsfade]…": thêm "@turksayar2026cirse" hoặc câu riêng ở appendix_1 dòng 11: "after a radiology classification was revised, 36.5% of closed-book answers of four commercial models gave a superseded grade, and supplying the current criteria made all answers correct [@turksayar2026cirse]."
   - Discussion (A3): cùng hướng với AusClinBench và Bazerbachi về việc cung cấp văn bản hiện hành.

8. **Model card và TODO-CITE thống kê:** thay marker như §5. Câu "Qwen3-8B lists Vietnamese among its supported languages" phải trích `qwen2025blog` (model card không liệt kê tiếng Việt).

### 6.2 Should consider

- `nicolaysen2026norregel`: Discussion trục phiên bản (luật Na Uy, đăng ký trước; kết quả "outdated" thay đổi khi chỉ tính giá trị gần nhất, gần với quy tắc direct predecessor).
- `lam2026viadminshift`: Introduction hoặc Discussion, bằng chứng tiếng Việt rằng mô hình trả đáp án trước cải cách (không y khoa).
- `hisada2026jhealthbench`: lý do benchmark phải theo chuẩn của nước dùng.
- `munira2026country`: Qwen3 8B và Mistral 7B đổi dự đoán theo quốc gia trong prompt.
- `zhao2026medevidencebench`, `nguyen2026embench`: chấm có truy nguồn hoặc tất định theo hướng dẫn.
- `jia2026languageprompts`: H2 (ngôn ngữ và bối cảnh văn hóa thay đổi khuyến nghị).
- `bui2026vnlegalontology`: chỉ khi cần ví dụ tiếng Việt về viện dẫn văn bản hết hiệu lực.
- Kontogeorgis 2026 (arXiv 2611.10288) và Si 2026: chỉ khi cần thêm chỗ dựa cho caveat của RQ3 (chưa đưa vào §7).

### 6.3 Overlap risk (xếp theo mức)

| Bài | Trùng ở đâu | Còn khác ở đâu | Việc cần làm |
| --- | --- | --- | --- |
| GT-FENG (2611.18279) | Truy câu sai về quy tắc có tài liệu theo khu vực và thời gian, thứ tự ưu tiên, mơ hồ nguồn, **mốc ngẫu nhiên đã được định nghĩa** | Không lâm sàng; mốc ngẫu nhiên không được báo trong ví dụ; không điều kiện ngữ cảnh, không hai ngôn ngữ, không từ chối có chứng nhận; một tác giả, preprint 7 trang | Trích; thu hẹp tuyên bố mới lạ về "decoy control" thành "pre-specified decoy for clinical guidance"; thêm vào Bảng 1. |
| AusClinBench (2610.31993) §3.11 | Phân loại câu sai theo quy tắc cũ, quy tắc nước khác, không quy tắc, có tỉ lệ; điều kiện mù và có điều khoản | Chỉ 27% câu sai phân loại được, thí nghiệm khám phá tháng 7 không lặp lại, không có mồi, không nêu nguồn nước ngoài cho từng câu, tiếng Anh, chủ yếu chính sách (PBS, MBS) | Sửa ba câu và ô Bảng 1 (§6.1 mục 1). |
| TempoMed-Bench (2605.13045) | Trắc nghiệm có phương án bản cũ và phương án nhiễu không thuộc bản nào, gần với câu trắc nghiệm cài phương án của đề tài | Không so tỉ lệ bản cũ với phương án nhiễu; không có chuẩn quốc gia hay nguồn cạnh tranh; tiếng Anh | Ô "Partial" trong Bảng 1; một câu ở appendix_1. |
| Türksayar 2026 | Tỉ lệ đáp án theo bản đã bị thay, closed-book so với có tiêu chí hiện hành | Một phân loại, 64 vignette, không có quốc gia, không có mồi | Trích. |

---

## 7. Đề xuất mục cho `manuscript/references.yaml` (chưa thêm; `checked_by_human: false`)

```yaml
- key: feng2026gtfeng
  title: 'GT-FENG: General Theory of Factual Evaluation and Normative Grounding in Language Models'
  authors: Feng J
  year: 2026
  venue: arXiv preprint (v2, 16 November 2026)
  doi: 10.48550/arXiv.2611.18279
  arxiv: '2611.18279'
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: moi
  overlap: cao
  note: 'Khung tổng quát quy câu sai về luật có tài liệu theo (quantity, jurisdiction, time, definition); Rule 7 định nghĩa "local perturbation baseline"; áp dụng Medicaid nhưng bảng kết quả chỉ báo O, không báo E. Không lâm sàng. Đã đọc toàn văn HTML v2.'
- key: turksayar2026cirse
  title: 'Large Language Models and a Recently Revised Radiology Classification: Modified CIRSE Grading With and Without Current Criteria'
  authors: Türksayar O, Özgül H, Dablan A, et al.
  year: 2026
  venue: Academic Radiology (online ahead of print, 20 November 2026); PMID 43064601
  doi: 10.1016/j.acra.2026.11.014
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: moi
  overlap: trung_binh
  note: '64 vignette, 4 mô hình thương mại, closed-book vs có tiêu chí hiện hành; bậc đã bị thay chiếm 36,5% câu trả lời closed-book; có tiêu chí thì 64/64. Đọc tóm tắt PubMed, chưa đọc toàn văn.'
- key: nicolaysen2026norregel
  title: 'norregel: a preregistered benchmark of dated numeric values in Norwegian law'
  authors: Nicolaysen EB
  year: 2026
  venue: arXiv preprint
  doi: 10.48550/arXiv.2610.29207
  arxiv: '2610.29207'
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: moi
  overlap: thap
  note: 'Đăng ký trước; 916 giá trị số có lịch sử theo ngày, phân loại correct/outdated/wrong/uninterpretable; phân tích S8 chỉ tính giá trị gần nhất. Không lâm sàng. Đọc tóm tắt DataCite.'
- key: lam2026viadminshift
  title: 'ViAdminShift: A Vietnamese Benchmark for Event-Level Knowledge Updates Built from the 2025 Administrative Reform'
  authors: Lam PBN, Anh NT
  year: 2026
  venue: arXiv preprint
  doi: 10.48550/arXiv.2611.03171
  arxiv: '2611.03171'
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: moi
  overlap: thap
  note: 'Tiếng Việt, cập nhật tri thức sau sáp nhập tỉnh 2025; lưu đáp án trước cải cách, có đối chứng 2x2. Thứ tự họ-tên theo DataCite (family = Lam, Anh) cần người dùng kiểm. Đọc tóm tắt DataCite.'
- key: munira2026country
  title: 'Does Country Matter? Evaluating Geographic Sensitivity of Large Language Models in Zero-Shot Chronic Kidney Disease Screening'
  authors: Munira S, Kabir MA
  year: 2026
  venue: arXiv preprint
  doi: 10.48550/arXiv.2611.08507
  arxiv: '2611.08507'
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: moi
  overlap: thap
  note: 'Qwen3 8B và Mistral 7B; đổi thuộc tính quốc gia (25 nước) giữ nguyên dữ liệu lâm sàng làm đổi dự đoán CKD dương tính. Đọc tóm tắt DataCite.'
- key: hisada2026jhealthbench
  title: 'JHealthBench-L: Clinician-Reviewed Localization of HealthBench for Rubric-Based Medical LLM Evaluation in Japan'
  authors: Hisada S, Orimo K, Igarashi K, et al.
  year: 2026
  venue: arXiv preprint
  doi: 10.48550/arXiv.2611.34024
  arxiv: '2611.34024'
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: moi
  overlap: thap
  note: 'Bản địa hóa rubric HealthBench cho Nhật; dịch máy giữ quy tắc lâm sàng nước ngoài trong rubric, lật kết luận ở 17,7% tiêu chí đã sửa. Đọc tóm tắt DataCite.'
- key: zhao2026medevidencebench
  title: An evidence-traceable benchmark of clinical reasoning in large language models
  authors: Zhao Z, Yang X, Gu B, et al.
  year: 2026
  venue: arXiv preprint
  doi: 10.48550/arXiv.2611.13562
  arxiv: '2611.13562'
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: moi
  overlap: thap
  note: 'Med Evidence Bench: 1.536 mục tiếng Trung, mỗi tiêu chí gắn với đoạn nguồn có phiên bản. Đọc tóm tắt DataCite.'
- key: jia2026languageprompts
  title: "Language and cultural prompts influence large language models' responses to culturally anchored mental health attitudes"
  authors: Jia M, Lam FYN, Wang X
  year: 2026
  venue: PEC Innovation 9:100505
  doi: 10.1016/j.pecinn.2026.100505
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: moi
  overlap: thap
  note: 'Thiết kế 2x2 ngôn ngữ (Trung/Anh) x bối cảnh văn hóa (Trung Quốc/Mỹ) với ChatGPT-4o, DeepSeek-V3. Đọc tóm tắt PubMed.'
- key: nguyen2026embench
  title: 'EM-BENCH: A Reproducible Framework for Benchmarking Guideline-Concordant Clinical Decision Making in Large Language Models'
  authors: Nguyen N, Perice L, Sangal RB, et al.
  year: 2026
  venue: medRxiv preprint
  doi: 10.64898/2026.10.27.26366650
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: moi
  overlap: thap
  note: '210 vignette nhị phân theo ACEP, chấm tất định, 149 cấu hình/79 mô hình. Đọc tóm tắt medRxiv API.'
- key: bui2026vnlegalontology
  title: 'Vietnamese Legal Ontology: Every legal answer, traced to the article that grounds it'
  authors: Bui KHN, Minh QT
  year: 2026
  venue: arXiv preprint
  doi: 10.48550/arXiv.2611.11426
  arxiv: '2611.11426'
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: moi
  overlap: thap
  note: 'Đồ thị tri thức pháp luật Việt Nam; 36% câu trả lời có trích dẫn phân giải được nay viện dẫn luật hết hiệu lực. Tùy chọn. Đọc tóm tắt DataCite.'
- key: qwen2025qwen3_8b_card
  title: Qwen3-8B (model card)
  authors: Qwen Team
  year: 2025
  venue: Hugging Face model card, Qwen/Qwen3-8B (repository created 27 April 2025; last modified 26 July 2025; accessed 27 November 2026)
  url: https://huggingface.co/Qwen/Qwen3-8B
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: methods
  note: 'Model card ghi "Support of 100+ languages and dialects"; không liệt kê tiếng Việt. Tiếng Việt có trong bảng ngôn ngữ của qwen2025blog ("Austroasiatic | Vietnamese, Khmer"). Cần HG7.3.'
- key: sail2024sailor2chatcard
  title: Sailor2-8B-Chat (model card)
  authors: Sea AI Lab (Sailor2 Team)
  year: 2024
  venue: Hugging Face model card, sail/Sailor2-8B-Chat (repository created 3 December 2024; last modified 20 February 2025; accessed 27 November 2026)
  url: https://huggingface.co/sail/Sailor2-8B-Chat
  checked_by_human: false
  source: lit-scout 2026-11-27
  group: methods
  note: 'Model card: "continuously pre-trained on 500B tokens to support 15 languages", có Vietnamese; trích dẫn chính thức là dou2025sailor2 (arXiv 2502.12982). Tên tác giả nhóm suy từ README ("created by Sea AI Lab"). Cần HG7.3.'
```

Sửa đề xuất cho mục đã có (người dùng hoặc agent chủ quyết định):
- `nguyen2023vistral`: đổi "accessed 27 September 2026" thành ngày kiểm cuối; trang mở được 27/11/2026, nội dung tiêu đề, tác giả và năm khớp `note` hiện có.
- `wang2026jurisdictional`: `note` có thể thêm "53,3% (tiếng Trung, forced-single-answer, gộp 7 mô hình), §4.1".
- `epstein2026ausclinbench`: `note` nên thêm "§3.11: 153/571 câu sai phân loại được, 66% stale, 22% foreign, 12% fabricated (thí nghiệm tháng 7, 10 mô hình)".

---

## 8. Kết quả `scripts/verify_citations.py` trên bản sao tạm

Bản sao script và YAML chỉ gồm 12 mục ở §7, đặt trong thư mục scratchpad của phiên (không phải repo). Lệnh: `PYTHONUTF8=1 .venv/Scripts/python.exe scripts/verify_citations.py` chạy từ thư mục tạm đó.

| Trạng thái | Số mục | Mục |
| --- | --- | --- |
| `ok` (độ giống tiêu đề 1,0) | 10 | feng2026gtfeng, turksayar2026cirse, nicolaysen2026norregel, lam2026viadminshift, munira2026country, hisada2026jhealthbench, zhao2026medevidencebench, jia2026languageprompts, nguyen2026embench, bui2026vnlegalontology |
| `needs_human_check` | 2 | qwen2025qwen3_8b_card, sail2024sailor2chatcard (chỉ có URL) |
| `MISMATCH` | 0 | |

`manuscript/references.yaml` và `manuscript/citations_verified.json` của repo **không** bị sửa.

---

## 9. Việc người dùng cần làm

| # | Việc | Lý do |
| --- | --- | --- |
| 1 | Quyết định có thêm các mục §7 vào `references.yaml` và áp các câu sửa §6.1 vào `main.md` và `appendix_1` (sau khi agent tái cấu trúc xong) | Lượt này không được sửa các tệp đó. |
| 2 | HG7.3: mở bản gốc Holm 1979 (JSTOR 4615733) và Korn & Graubard 1998 (Statistics Canada 12-001-X19980024356) để xác nhận tập, trang | Cả hai trang chặn truy cập tự động hôm nay; không có DOI. |
| 3 | HG7.3: xác nhận ba model card (Qwen3-8B, Sailor2-8B-Chat, Vistral-7B-Chat) và ngày truy cập | Chỉ có URL. |
| 4 | Kiểm thứ tự họ–tên tác giả ViAdminShift nếu trích | DataCite ghi family "Lam" và "Anh"; tên Việt dễ bị đảo. |
| 5 | Tìm tay trên tapchiyhocvietnam.vn và Tạp chí Y học TP.HCM ("ChatGPT", "mô hình ngôn ngữ lớn", "phác đồ") | Bộ tìm kiếm của trang vẫn không đáng tin; hai cụm tiếng Việt quá thời gian. |
