# Issue #5: Nâng độ mới và chất lượng bài

- **Ngày làm:** 09/12/2026. **Người phụ trách:** Hiếu (`yuutosolonely`).
- **Mức độc lập, nói rõ:** tra cứu, tải nguồn và tóm tắt do Claude Code (AI) chạy trên máy của Hiếu. Mọi kết luận dựa trên nguồn đã mở thật (link ở từng mục), không dựa vào trí nhớ. Những việc issue ghi là **chỉ người thật làm được** (tìm tay trên Google Scholar, đọc toàn văn qua tài khoản thư viện, góc nhìn phản biện của người ngoài nhóm, giới thiệu bác sĩ) được tách riêng ở mỗi mục, kèm ô để Hiếu tự điền. Chưa điền nghĩa là chưa làm.
- **So với:** `manuscript/main.md` tại commit `fe5db69`. Không sửa bản thảo, `references.yaml`, `{{...}}`, `data/frozen/`, `prereg/`; không mở `data/runs/`.

## Kết luận nhanh

| Mục | Kết quả |
| --- | --- |
| 1. Tạp chí y học Việt Nam | **Không tìm thấy bài nào đánh giá LLM/chatbot theo hướng dẫn của Bộ Y tế.** Đã tra bản ghi Crossref của 7 tạp chí y học Việt Nam (đều có DOI) và web; tìm được 5 bài cho LLM/chatbot trả lời câu hỏi y khoa hoặc đọc phim, không bài nào đối chiếu giá trị với văn bản Bộ Y tế. Còn **Google Scholar, kỷ yếu FMC/Tạp chí Gặp gỡ Y khoa và ô tìm kiếm của từng trang tạp chí** là phần Hiếu phải tự tìm (ô tìm kiếm của các trang không dùng được với máy, xem §1.3). |
| 2. Hai bài máy chưa mở được | **Eryılmaz et al.:** đọc được tóm tắt đầy đủ (OpenAlex), chưa có toàn văn. Bài này không làm điều bài mình làm, nhưng là chỗ dựa tốt cho lập luận RQ3. **Mousa & Mahmoud-Katheer:** là bài bình luận (Comment), không có tóm tắt công khai, toàn văn cần trả phí. Chỉ đọc được thông tin xuất bản và danh mục tham khảo, nên **chưa kết luận được nội dung; không nên trích khi chưa đọc**. |
| 3. Thứ tự họ–tên arXiv 2611.35773 | **Đúng: họ là Nguyễn, tên là Hoàng** ("Văn" là tên đệm), theo byline arXiv, trang tác giả trong PDF và hồ sơ ORCID của chính tác giả đầu. Cách ghi hiện trong `references.yaml` (`Nguyen Van H, Kieu Thi Thu T, …`) nhất quán và nên giữ; DataCite tách sai cả 5 tên. |
| 4. Reviewer 2 | Ba phản bác do AI soạn nháp (§4). **Issue cần góc nhìn của Hiếu**; Hiếu nên viết lại bằng nhận định của mình hoặc thay bằng phản bác khác. |
| 5. Bác sĩ/giảng viên y | Chỉ Hiếu làm được (§5). |

---

## 1. Tìm trong tạp chí y học Việt Nam

### 1.1 Đã tìm ở đâu, bằng gì (09/12/2026)

**(a) Crossref, theo tiền tố DOI của từng tạp chí.** Các tạp chí y học chính của Việt Nam hiện **đều có DOI** qua Crossref. Vì ô tìm kiếm trên trang của các tạp chí không dùng được với máy (§1.3), tôi tra API Crossref `prefixes/<tiền tố>/works?query.bibliographic=<truy vấn>` (tối đa 100 bản ghi liên quan nhất mỗi truy vấn), rồi lọc theo tiêu đề có chứa ChatGPT, GPT, chatbot, trí tuệ nhân tạo, ngôn ngữ lớn, language model, Gemini, LLM, AI hoặc artificial intelligence.

| Tạp chí (tiền tố DOI) | ChatGPT | GPT | chatbot | trí tuệ nhân tạo | mô hình ngôn ngữ lớn | large language model | Gemini | phác đồ Bộ Y tế trí tuệ nhân tạo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tạp chí Y học Việt Nam (10.51298) | 1 | 1 | 0 | 5103 | 2235 | 7 | 1 | 6099 |
| Tạp chí Nghiên cứu Y học (10.52852) | 0 | 0 | 0 | 769 | 397 | 15 | 0 | 947 |
| Tạp chí Y Dược học, ĐH Y Dược Huế (10.34071) | 0 | 0 | 0 | 164 | 97 | 14 | 0 | 197 |
| Y học TP. Hồ Chí Minh, ISSN 1859-1779 (10.32895) | 0 | 0 | 0 | 233 | 126 | 6 | 0 | 278 |
| Tạp chí Y Dược học Cần Thơ (10.58490) | 0 | 0 | 0 | 612 | 406 | 4 | 0 | 748 |
| Tạp chí Y học Cộng đồng (10.52163) | 1 | 0 | 1 | 1421 | 513 | 23 | 0 | 1834 |
| Tạp chí Y Dược học Quân sự, HV Quân y (10.56535) | 1 | 0 | 0 | 367 | 140 | 5 | 0 | 431 |

Số trong bảng là `total-results` Crossref báo cho từng truy vấn. Truy vấn một từ (ChatGPT, GPT, chatbot, Gemini) cho rất ít bản ghi và đã được đọc hết. Truy vấn nhiều từ tiếng Việt khớp lỏng (từng chữ), nên chỉ 100 bản ghi liên quan nhất mỗi truy vấn được lọc theo tiêu đề. Sau khi lọc: **75 bản ghi có tiêu đề liên quan AI**; phần lớn là AI đọc ảnh, dự báo, hoặc khảo sát thái độ.

**(b) Tìm web** (công cụ tìm kiếm của Claude Code), 6 truy vấn tiếng Việt và tiếng Anh: "ChatGPT đánh giá độ chính xác theo hướng dẫn chẩn đoán và điều trị của Bộ Y tế"; "mô hình ngôn ngữ lớn phác đồ Bộ Y tế đánh giá chatbot tạp chí y học"; "ChatGPT trí tuệ nhân tạo hướng dẫn điều trị" (giới hạn tapchiyhocvietnam.vn); "ChatGPT hướng dẫn chẩn đoán điều trị Bộ Y tế" (giới hạn vjol.info.vn); "large language model Vietnamese Ministry of Health guideline adherence evaluation ChatGPT Vietnam"; "\"Gặp gỡ Y khoa\" ChatGPT OR \"trí tuệ nhân tạo\" OR \"mô hình ngôn ngữ\"". Thêm một lượt trên VJOL (Vietnam Journals Online, ô tìm kiếm chung, "ChatGPT": 25 kết quả trang đầu, chủ yếu giáo dục và ngôn ngữ).

### 1.2 Bài tìm được có LLM/chatbot trả lời câu hỏi y khoa (không bài nào theo hướng dẫn Bộ Y tế)

Tóm tắt viết từ phần tóm tắt trên Crossref (tác giả nộp), **chưa đọc toàn văn**.

| # | Bài | DOI | Làm gì (1–2 câu) | Có đánh giá theo hướng dẫn Bộ Y tế? |
| --- | --- | --- | --- | --- |
| V1 | Trịnh Hữu Tùng, Trương Việt Dũng, Nguyễn Thị Ngọc Phượng, Phan Thành Thọ, Trần Văn Hưng, Trần Tuấn Kiệt. *Đánh giá chất lượng câu trả lời của các nền tảng trí tuệ nhân tạo đối với câu hỏi của phụ huynh trẻ mắc bệnh tim bẩm sinh.* Tạp chí Y học Cộng đồng, 04/12/2026 | [10.52163/yhc.v67icd10.5869](https://doi.org/10.52163/yhc.v67icd10.5869) | 86 câu hỏi thật của phụ huynh hỏi ChatGPT Go, Gemini Pro, Copilot; hai bác sĩ tim mạch nhi chấm Likert 1–5 theo 5 tiêu chí; điểm trung bình 4,38–4,76, không khác biệt giữa ba chatbot. | **Không.** Chấm theo ý kiến bác sĩ, không đối chiếu giá trị hay văn bản nào. **Bài gần nhất về hình thức và mới nhất** (cùng tuần với lượt tìm này). |
| V2 | Đào Nguyên Hùng, Lê Thị Thanh Nga, Đỗ Minh Trung, Nguyễn Hoàng Đạt, Đoàn Mạnh Hùng. *Kết quả bước đầu ứng dụng ChatGPT trong tiên lượng cuộc đẻ tại Bệnh viện Quân y 103.* Tạp chí Y Dược học Quân sự 2026;51(5):74–83 | [10.56535/jmpm.v51i5.1967](https://doi.org/10.56535/jmpm.v51i5.1967) | 500 sản phụ; ChatGPT dự đoán phương thức sinh từ dữ liệu nhập viện: đúng 90,2% (bác sĩ 94,4%), độ nhạy cho mổ lấy thai 58,9%. | **Không.** Dự đoán kết cục, không phải giá trị khuyến cáo. |
| V3 | Kiên Trần Bá. *Chatbot dược sĩ ảo tích hợp cơ sở dữ liệu thuốc để hỗ trợ quản lý bệnh nhân đái tháo đường.* Tạp chí Y học Cộng đồng, 24/10/2025 | [10.52163/yhc.v66icd18.3486](https://doi.org/10.52163/yhc.v66icd18.3486) | Xây chatbot (Rasa/Dialogflow + Gemini API) trên cơ sở tri thức **dựa trên hướng dẫn Bộ Y tế (2017, 2021) và ADA/EASD**; trả lời đúng/đủ 94% trên 200 kịch bản do nhóm soạn. | **Không theo nghĩa của bài mình:** đây là xây một công cụ có nạp sẵn hướng dẫn rồi tự chấm trên kịch bản của mình, không đo mô hình lệch khỏi Bộ Y tế hay lệch sang chuẩn nào. Đáng chú ý vì trộn sẵn Bộ Y tế với ADA/EASD. |
| V4 | Sáng Phạm Ánh, Hà Trần Thị Ngọc, Huyền Nguyễn Thị Thu, Tuấn Nguyễn Anh, Giang Đoàn Thị Thu. *Đánh giá hiệu quả của nền tảng Google Sheets kết hợp ChatGPT trong kiểm tra tương tác thuốc và chống chỉ định trên đơn thuốc ngoại trú tại Bệnh viện Giao thông vận tải.* Tạp chí Y học Cộng đồng, 18/09/2025 | [10.52163/yhc.v66icd14.3071](https://doi.org/10.52163/yhc.v66icd14.3071) | Trước–sau can thiệp trên 1.476 đơn thuốc: tỷ lệ phát hiện tương tác chống chỉ định tăng từ 0,41% lên 0,75%. | **Không.** Đánh giá quy trình, không đối chiếu hướng dẫn. |
| V5 | Nguyễn Ngọc Trung và cộng sự. *Đánh giá hiệu quả phân tích hình ảnh X quang phổi thẳng theo Gemini 2.5 Pro tại Bệnh viện Đại học Y Thái Bình.* Tạp chí Y học Việt Nam 2026;560(1); và bài cùng nhóm về ChatGPT-4o chọn thông số tia X, 2025;549(3) | [10.51298/vmj.v560i1.17761](https://doi.org/10.51298/vmj.v560i1.17761); [10.51298/vmj.v549i3.13988](https://doi.org/10.51298/vmj.v549i3.13988) | 922 phim X-quang phổi: đồng thuận với bác sĩ chẩn đoán hình ảnh rất thấp (κ = 0,04), độ chính xác 56,55%. | **Không.** Đọc ảnh. |

**Bài bổ sung cho câu mở đầu Introduction (sinh viên y Việt Nam dùng ChatGPT), không phải bài trùng hướng:**
- Nguyễn Thị Phương Thảo, Bùi Mạnh Hùng, Nguyễn Thị Anh Phương, et al. *Thực trạng sử dụng ChatGPT của sinh viên Y - Dược Huế và một số yếu tố liên quan.* TNU Journal of Science and Technology 2024;229(03):403–410. [10.34238/tnu-jst.9788](https://doi.org/10.34238/tnu-jst.9788). 1.101 sinh viên (11/2023–01/2024): **75,4% biết ChatGPT; trong số đó 25,4% đã từng dùng.** Lưu ý: tóm tắt của công cụ tìm kiếm web ghi sai thành "75,4% đã sử dụng"; số đúng lấy từ tóm tắt trên Crossref. Bài này cùng loại với `bui2026kap` và Kieu et al. 2025 (bài 11 trong `lit_survey.md`).

### 1.3 Chưa làm được bằng máy (Hiếu tự làm, khoảng 30–45 phút)

| Nguồn | Địa chỉ (đã kiểm 10/12/2026: mở được) | Ghi chú |
| --- | --- | --- |
| **Google Scholar** | https://scholar.google.com | Không có API; tự động thu thập vi phạm điều khoản, nên phải tìm tay. Lọc từ 2023. Truy vấn: `"ChatGPT" "Bộ Y tế" "hướng dẫn chẩn đoán"`; `"mô hình ngôn ngữ lớn" "phác đồ"`; `"trí tuệ nhân tạo" "hướng dẫn chẩn đoán và điều trị" chatbot`; `LLM Vietnamese "Ministry of Health" guideline`. |
| **Tạp chí Y học Việt Nam** | https://tapchiyhocvietnam.vn/index.php/vmj/search/search | Ô tìm kiếm trả "Không có kết quả phù hợp" cho "ChatGPT" khi máy gọi, trong khi trang có bài ChatGPT-4o (V5); thử lại trên trình duyệt. |
| **Tạp chí Nghiên cứu Y học** | https://tapchinghiencuuyhoc.vn/index.php/tcncyh/search/search | Địa chỉ đúng lấy từ Crossref; địa chỉ cũ `tcncyh.vn` không phản hồi. |
| **Tạp chí Y Dược học (ĐH Y Dược Huế)** | https://huejmp.vn/index.php/journal/search/search | |
| **Y học TP. Hồ Chí Minh** | https://tapchiyhoctphcm.vn | Không phải trang OJS; dùng ô tìm kiếm trên trang chủ. |
| **Tạp chí Y học Cộng đồng** | https://tapchiyhcd.vn/index.php/yhcd/search/search | Đã có V1, V3, V4 từ Crossref; tìm thêm cho chắc. |
| **Tạp chí Y Dược học Cần Thơ** | https://tapchi.ctump.edu.vn | |
| **Tạp chí Y Dược học Quân sự** | https://jmpm.vn/index.php/jmpm/search/search | Đã có V2. |
| **Kỷ yếu FMC các năm trước / Tạp chí Gặp gỡ Y khoa** | (không có trang trực tuyến tìm được) | Không có DOI, ISSN hay chỉ mục trực tuyến (bản thảo cũng ghi vậy ở mục Prior presentation). Xem bản PDF hoặc bản giấy nếu Trường ĐH Phan Châu Trinh hoặc Bình Minh có. |

**Kết quả tìm tay của Hiếu** (Hiếu tự điền; chưa điền nghĩa là chưa tìm):

| Nguồn | Ngày | Từ khóa | Số kết quả xem | Bài liên quan (tên, tác giả, năm, nơi đăng, link, 1–2 câu) |
| --- | --- | --- | --- | --- |
| Google Scholar | | | | |
| Tạp chí Y học Việt Nam | | | | |
| Tạp chí Nghiên cứu Y học | | | | |
| Tạp chí Y Dược học (Huế) | | | | |
| Y học TP.HCM | | | | |
| Tạp chí Y học Cộng đồng | | | | |
| Tạp chí Y Dược học Cần Thơ | | | | |
| Tạp chí Y Dược học Quân sự | | | | |
| Kỷ yếu FMC / Gặp gỡ Y khoa | | | | |

### 1.4 Ý nghĩa cho câu "lần đầu tiên" của bài

Câu ở Introduction (dòng 67) hiện viết: "Searches of Crossref, DataCite (arXiv) and PubMed, last updated in December 2026, found no evaluation of LLMs against Vietnamese MoH guidance; they could not fully cover Vietnamese journals without a DOI." Lượt này cho thấy bảy tạp chí y học chính của Việt Nam **có** DOI, và tra theo tiền tố của chúng không ra bài nào như vậy. Nếu sau khi Hiếu tìm tay (§1.3) vẫn không thấy gì, tác giả chính có thể cân nhắc viết cụ thể hơn, ví dụ nêu rằng tìm kiếm có tra bản ghi Crossref của bảy tạp chí y học Việt Nam và tìm tay trên Google Scholar cùng kỷ yếu hội nghị. Đây chỉ là gợi ý; câu chữ và việc có đổi hay không do tác giả chính quyết.

---

## 2. Hai bài máy chưa mở được

### 2.1 Eryılmaz B, Bahn M, Damm H, Chu B, Bender N, Kleesiek J, Nensa F. *Deliberate Prompting and Answer Disagreement in Open-Weight Large Language Models for Medical Question Answering: Preregistered Benchmark Evaluation (Preprint).* JMIR AI, 2026. doi:10.2196/109219

- **Đã đọc:** tóm tắt đầy đủ (dạng có cấu trúc) trong bản ghi OpenAlex của DOI này. **Chưa đọc toàn văn:** trang JMIR Preprints trả về trang rỗng (HTTP 202) với máy; bộ tài liệu cho phản biện trên Zenodo ([10.5281/zenodo.24535805](https://doi.org/10.5281/zenodo.24535805), "revision 1", 25/11/2026) có truy cập hạn chế. Bản ghi Crossref trỏ tới `preprints.jmir.org/preprint/109219/accepted` (ngày 10/08/2026); đuôi "/accepted" gợi ý bài đã được nhận, nhưng **tôi chưa xác nhận được** bài đã đăng chính thức.
- **Tóm tắt cách làm và kết quả (từ tóm tắt):** nghiên cứu tính toán có đăng ký trước trên OSF; 12 kỹ thuật prompt (thang "System-1/System-2"), 5 bộ dữ liệu (PubMedQA, MIMIC-IV-ED, LongHealth, BioASQ 13B, MedHallu), 7 mô hình open-weight chạy tại chỗ với phiên bản ghim theo hash, 10 seed mỗi ô. Prompt "suy nghĩ kỹ" không cải thiện độ chính xác ổn định (176 so sánh: 52 tốt hơn, 54 kém hơn có ý nghĩa). Độ bất đồng giữa 10 lần lấy mẫu phát hiện câu sai với AUROC 0,73 (LongHealth), 0,69 (BioASQ), 0,58 (PubMedQA), 0,56 (MIMIC-IV-ED); từ chối nửa ít tự tin nhất tăng độ chính xác 4,3–10,3 điểm, hơn từ chối ngẫu nhiên. Kết luận chính: tín hiệu này **"mù" với lỗi tự tin, lặp lại được**, nên chỉ dùng để phân loại, không làm chứng nhận đúng.
- **Đã làm điều bài mình làm chưa (so với Table 1)?** **Không.** Không có chuẩn quốc gia, không truy nguồn giá trị sai, không mồi, không trục phiên bản, không tiếng Việt, và không có cận chứng nhận (từ chối chỉ đánh giá theo thực nghiệm, so với từ chối ngẫu nhiên). Trùng ở: mô hình open-weight chạy tại chỗ, đăng ký trước, và dùng bất đồng làm tín hiệu lỗi (gần cột "Certified abstention" và H4).
- **Dùng thế nào:** **ủng hộ** thiết kế RQ3. Câu "blind to confident, reproducible ones" củng cố trực tiếp dòng 389 của bản thảo ("agreement among sampled answers carries no information when a model is unanimously wrong … as with a consistent foreign default, but two of our three signals do not rely on it"). Có thể trích cạnh `wang2026probeguard` và `nguyenvan2026consultation`. Trước khi trích cần chạy `scripts/verify_citations.py` và ghi rõ trạng thái preprint hay đã đăng.

### 2.2 Mousa AM, Mahmoud-Katheer M. *What Does a Guideline-Adherence Score Measure? Interpreting Clinical Large Language Model Evaluations.* J Med Syst 2026;50(1):169. doi:10.1007/s10916-026-02495-x

- **Đã đọc:** chỉ thông tin xuất bản. Trang Springer (mở 09/12/2026): loại bài **"Comment"** (PubMed ghi "Letter", PMID 43117611); nhận 30/09/2026, chấp nhận 26/11/2026, đăng trực tuyến 01/12/2026; 2 tác giả (Department of Family Medicine, Ahmadi Hospital, Kuwait Oil Company). **Không có tóm tắt** trên Springer, PubMed, Crossref hay OpenAlex; **toàn văn cần trả phí** (Springer hiện "Log in via an institution / Buy").
- **Thông tin gián tiếp (không phải nội dung bài):** từ khóa PubMed: *Clinical decision support; Clinical practice guidelines; Evaluation methodology; Guideline adherence; Large language models*. Mục "Ethics approval" ghi: "This Comment reports no original research … The scoring example is hypothetical". Không có dữ liệu hay mã. 23 tài liệu tham khảo gồm các hướng dẫn báo cáo (TRIPOD-LLM, CHART, MI-CLAIM-GEN, MI-CLEAR-LLM, REFINE, DECIDE-AI), lý thuyết về tính giá trị của công cụ đo (Cook & Beckman 2006; Chan 2014), và các nghiên cứu "bám hướng dẫn" của LLM (Fast et al 2024; Maida et al 2026; Kaya & Sabet 2026).
- **Đã làm điều bài mình làm chưa?** **Không thể**, vì đây là bài bình luận không có dữ liệu gốc, nên không phải "prior work" cho Table 1. Theo tiêu đề và danh mục tham khảo, bài **có thể** bàn về câu hỏi "điểm tuân thủ hướng dẫn đo cái gì" (tính giá trị), gần với đoạn Reference Standard của bài mình (dòng 121: đo trung thành với Bộ Y tế, không đo đúng sai y khoa). **Đó chỉ là suy đoán từ siêu dữ liệu.**
- **Việc cần người:** đọc toàn văn qua thư viện TDTU (tài khoản của Bình Minh) hoặc thư viện trường của Hiếu nếu có quyền truy cập Springer. Không trích bài này trước khi đọc.

**Ô cho người đọc toàn văn** (chưa điền nghĩa là chưa đọc):

| Bài | Người đọc, ngày | 3–5 câu tóm tắt | Đã làm điều bài mình làm chưa? |
| --- | --- | --- | --- |
| Eryılmaz et al. (toàn văn) | | | |
| Mousa & Mahmoud-Katheer | | | |

---

## 3. Thứ tự họ–tên: arXiv 2611.35773

**Câu hỏi của issue:** tác giả ghi "Hoang Nguyen Van", "Trang Kieu Thi Thu"…; họ là "Nguyen", tên là "Hoang" phải không? **Trả lời: đúng.** Tên theo thứ tự Việt Nam là Nguyễn Văn Hoàng (họ Nguyễn, đệm Văn, tên Hoàng). Byline arXiv đặt tên riêng lên trước, rồi họ và tên đệm.

**Bằng chứng (mở ngày 09/12/2026):**
1. Bản ghi arXiv API và PDF v1 (26/11/2026): "Hoang Nguyen Van, Trang Kieu Thi Thu, Trang Mai Xuan, Lam Pham Tien, Dat Nguyen Huu"; đơn vị: Applied AI Lab và Phenikaa School of Computing, Phenikaa University, Hà Nội.
2. Hồ sơ ORCID công khai gắn trong bản HTML arXiv:

| Byline arXiv | ORCID | Tên riêng (given) | Họ (family) |
| --- | --- | --- | --- |
| Hoang Nguyen Van | 0009-0009-0756-6641 | Hoang | Nguyen Van |
| Trang Kieu Thi Thu | 0009-0000-5738-1711 | Thi Thu Trang | Kieu |
| Trang Mai Xuan | 0000-0002-9666-0198 | Trang | Mai Xuan |
| Lam Pham Tien | 0000-0002-9698-1688 | Tien Lam | PHAM |
| Dat Nguyen Huu | 0009-0005-1796-2198 | Huu | Dat (có vẻ điền ngược) |

3. DataCite (`10.48550/arXiv.2611.35773`) tách **sai cả 5 tên**: lấy chữ cuối làm họ ("Van", "Thu", "Xuan", "Tien", "Huu"). Đừng lấy trích dẫn tự động từ DataCite hay các công cụ dựa trên nó.

**Cách trích đề xuất:** **giữ như `references.yaml` hiện nay**: `Nguyen Van H, Kieu Thi Thu T, Mai Xuan T, Pham Tien L, Nguyen Huu D`. Cách này coi họ và tên đệm là phần "họ", khớp với cách tách ở byline arXiv và với ORCID của tác giả đầu. Cách khác là chỉ lấy họ (`Nguyen HV, Kieu TTT, Mai TX, Pham LT, Nguyen DH`). Cách này cũng hợp lệ, nhưng thứ tự chữ viết tắt tên đệm không rõ (ORCID của tác giả thứ tư ghi "Tien Lam", gợi ý "Pham TL"), nên dễ sai hơn. Dù chọn cách nào, nên dùng **một cách cho mọi tác giả Việt Nam** trong danh mục tham khảo.

---

## 4. Đóng vai "Reviewer 2": ba phản bác mạnh nhất

> **Lưu ý:** issue nói rõ góc nhìn của người ngoài nhóm có giá trị hơn của AI. Ba phản bác dưới đây do Claude Code soạn nháp sau khi đọc Introduction, Methods và Discussion (bỏ qua `{{...}}` và `[Result-dependent…]`). **Hiếu nên đọc bản thảo, rồi sửa, viết lại hoặc thay bằng phản bác của chính mình trước khi gửi**, và ghi rõ phần nào là của Hiếu.

**R2-1. H1 không kiểm được "mặc định theo chuẩn nước ngoài".** Mồi là giá trị không hướng dẫn nào ghi cho khuyến cáo đó, còn giá trị nước ngoài là giá trị có thật, thường tròn hơn và lặp lại trong văn bản y khoa. Vì vậy mô hình nào hay nhắc lại con số quen thuộc cũng sẽ "thắng" mồi; S1–S3 kiểm hướng và độ tròn, không kiểm độ quen. Chính Limitations (dòng 407) thừa nhận H1 chỉ cho thấy giá trị có trong hướng dẫn được khớp nhiều hơn giá trị không có trong hướng dẫn. Như vậy một H1 "supported" không đủ để nói như tiêu đề rằng mô hình đưa ra "Foreign … Guideline Values".
- *Bài hiện trả lời:* Limitations dòng 407; phân tích (g) với mồi vay; đối chứng dương (một phần); H2.
- *Có thể làm mạnh hơn:* trong Results, đặt (g) và đối chứng dương ngay cạnh H1 thay vì ở phụ lục; giữ tiêu đề và câu kết luận ở mức "documented values".

**R2-2. Chuẩn tham chiếu do chính một họ mô hình AI dựng, kiểm và gán nhãn, lại trượt các ngưỡng chất lượng đã đăng ký.** Không bác sĩ nào tham gia. Độ chính xác trích xuất trượt hai lần, bộ chấm trượt kiểm định hai lần, và độ đồng thuận giữa các lượt AI về quần thể bệnh nhân thấp, nên một phần "mẩu xung đột" có thể là xung đột giả. Khi đó sai số đo có thể cùng cỡ với Δ cần phát hiện. Hai sinh viên không phải bác sĩ kiểm mẫu (100 mẩu, 200 câu trả lời, 50 mồi, 30 bản ghi nước ngoài, theo `cosample.*` trong `results/numbers.json`); việc này không thay được thẩm định lâm sàng.
- *Bài hiện trả lời:* B.20 (điểm đảo chiều), kiểm nhãn sau chạy, kiểm mẫu của đồng tác giả, Limitations dòng 405–407.
- *Có thể làm mạnh hơn:* một bác sĩ thật kiểm khoảng 50 mẩu xung đột của tập H1 (xem §5); báo Δ cạnh cận sai số do xung đột giả.

**R2-3. Mức liên quan và đóng góp thêm bị giới hạn.** Phần xác nhận chỉ gồm ba mô hình 7–8B lượng tử 4-bit mà ít sinh viên hay bác sĩ dùng để tra cứu. Ở thí điểm, phần lớn câu sai của Qwen3-8B không khớp nguồn nào (README, mục Pilot results), và Limitations (dòng 403) thừa nhận mô hình nhỏ có thể lệch đơn giản vì không biết giá trị; nhánh Claude, phần có thể nói về công cụ người ta thật sự dùng, lại chỉ là khám phá và bị nhiễu vì Claude viết câu hỏi. Khi mặc định theo Mỹ (Bazerbachi), trôi phiên bản (TempoMed-Bench, ChronoEvo) và truy nguồn giá trị có đường cơ sở ngẫu nhiên (Feng; GT-FENG) đều đã công bố, bài dễ bị đọc là một ứng dụng cẩn thận nhưng chỉ tăng thêm chút ít cho Việt Nam.
- *Bài hiện trả lời:* đoạn độ mới (dòng 67), Table 1, Limitations dòng 403.
- *Có thể làm mạnh hơn:* nhấn kết quả A3 (giữ giá trị nước ngoài hoặc cũ dù có đoạn Bộ Y tế đúng) và bộ dữ liệu, mã có thể dùng lại; viết kết luận vừa phải.

**Điểm phụ một phản biện kỹ sẽ bắt:** ba chỗ Limitations nói khác phần còn lại của bài, xem `review/hieu/english_review_2.md` mục L1 (đồng tác giả có kiểm bản ghi nước ngoài), L3 (đối chứng dương) và L9 (A4–A6 đều không chạy).

---

## 5. Gợi ý bác sĩ hoặc giảng viên y (chỉ Hiếu làm được)

Bình Minh cần một bác sĩ hoặc giảng viên y dành 2–3 giờ kiểm khoảng 50 mẩu khuyến cáo (đối chiếu giá trị với văn bản Bộ Y tế). Nếu Hiếu quen người phù hợp:
- **Nhắn riêng cho Bình Minh** tên và cách liên hệ, **đừng ghi số điện thoại hay email của người khác vào repo hay issue**, vì đó là thông tin cá nhân của họ.
- Có thể ghi ở đây một dòng không chứa thông tin cá nhân, ví dụ "Hiếu đã nhắn Bình Minh 1 gợi ý (bác sĩ nội khoa) ngày __/12".

> Gợi ý của Hiếu (Hiếu tự điền, hoặc ghi "không có"): ____

---

## Nguồn đã mở (09/12/2026)

- Crossref REST API: `api.crossref.org/prefixes/{10.51298, 10.52852, 10.34071, 10.32895, 10.58490, 10.52163, 10.56535}/works` (truy vấn ở §1.1) và `api.crossref.org/works/<DOI>` cho từng bài ở §1.2 và §2.
- OpenAlex: `api.openalex.org/works/https://doi.org/10.2196/109219` (tóm tắt Eryılmaz et al.).
- Springer: https://link.springer.com/article/10.1007/s10916-026-02495-x; PubMed: https://pubmed.ncbi.nlm.nih.gov/43117611 (E-utilities efetch).
- Zenodo: https://zenodo.org/api/records/24535805.
- arXiv: `export.arxiv.org/api/query?id_list=2611.35773`, https://arxiv.org/pdf/2611.35773v1, bản HTML v1; ORCID public API v3.0 cho 5 mã ORCID ở §3; DataCite: `api.datacite.org/dois/10.48550/arXiv.2611.35773`.
- Tìm web và VJOL: các truy vấn ở §1.1(b).
