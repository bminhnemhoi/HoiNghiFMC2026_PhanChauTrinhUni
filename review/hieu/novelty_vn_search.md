# Issue #5: Nâng độ mới và chất lượng bài

- **Ngày làm:** 09–10/12/2026. **Người phụ trách:** Hiếu (`yuutosolonely`).
- **Phạm vi:** lượt 09/12 dùng Crossref và tìm web. Lượt 10/12 bổ sung tra cứu qua giao diện Orca và đọc bản PDF công khai có hỗ trợ AI. Xác nhận của Hiếu và góc nhìn phản biện cá nhân cần do Hiếu ghi.
- **So với:** `manuscript/main.md` tại commit `228fe4f` (số dòng cập nhật ngày 10/12/2026; lượt đầu đọc ở `fe5db69`). Không sửa bản thảo, `references.yaml`, `{{...}}`, `data/frozen/`, `prereg/`; không mở `data/runs/`.

## Kết luận nhanh

| Mục | Kết quả |
| --- | --- |
| 1. Tạp chí y học Việt Nam | Đã tìm Google Scholar, ô tìm kiếm của bảy tạp chí, chương trình FMC và một số công khai của Gặp gỡ Y khoa. Có các nghiên cứu dùng hướng dẫn hoặc văn bản Bộ Y tế. Trong phạm vi đã sàng lọc, chưa thấy bài chấm từng giá trị khuyến cáo lâm sàng và truy sai lệch về chuẩn nước ngoài hoặc phiên bản cũ. Xem §1.3. |
| 2. Hai bài cần đối chiếu | **Eryılmaz et al.** đã đọc toàn văn bản được chấp nhận; phần kết quả trong PDF khác tóm tắt cũ. **Mousa & Mahmoud-Katheer** là Comment, Springer yêu cầu truy cập tổ chức hoặc mua bài; chưa đọc toàn văn. |
| 3. Thứ tự họ–tên arXiv 2611.35773 | **Đúng: họ là Nguyễn, tên là Hoàng** ("Văn" là tên đệm), theo byline arXiv, trang tác giả trong PDF và hồ sơ ORCID của chính tác giả đầu. Cách ghi hiện trong `references.yaml` (`Nguyen Van H, Kieu Thi Thu T, …`) nhất quán và nên giữ; DataCite tách sai cả 5 tên. |
| 4. Reviewer 2 | Ba phản bác do AI soạn nháp (§4). **Issue cần góc nhìn của Hiếu**; Hiếu nên viết lại bằng nhận định của mình hoặc thay bằng phản bác khác. |
| 5. Bác sĩ/giảng viên y | Chưa có đầu mối giới thiệu đã xác nhận (§5). |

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
| V3 | Trần Bá Kiên, Văn Công Khanh. *Chatbot dược sĩ ảo tích hợp cơ sở dữ liệu thuốc để hỗ trợ quản lý bệnh nhân đái tháo đường.* Tạp chí Y học Cộng đồng, 66(CĐ18):255–259 (PDF ghi 10/10/2025, [trang bài](https://tapchiyhcd.vn/index.php/yhcd/vi/article/view/3486) ghi 12/01/2026) | [10.52163/yhc.v66icd18.3486](https://doi.org/10.52163/yhc.v66icd18.3486) | Xây chatbot (Rasa/Dialogflow + Gemini API) trên cơ sở tri thức **dựa trên hướng dẫn Bộ Y tế (2017, 2021) và ADA/EASD**; trả lời đúng/đủ 94% trên 200 kịch bản do nhóm soạn. | **Gần hướng.** Đánh giá độ đúng/đủ của chatbot với cơ sở tri thức kết hợp. Không thấy tách độ khớp từng giá trị với riêng chuẩn Bộ Y tế hoặc truy nguồn sai lệch. |
| V4 | Sáng Phạm Ánh, Hà Trần Thị Ngọc, Huyền Nguyễn Thị Thu, Tuấn Nguyễn Anh, Giang Đoàn Thị Thu. *Đánh giá hiệu quả của nền tảng Google Sheets kết hợp ChatGPT trong kiểm tra tương tác thuốc và chống chỉ định trên đơn thuốc ngoại trú tại Bệnh viện Giao thông vận tải.* Tạp chí Y học Cộng đồng, 18/09/2025 | [10.52163/yhc.v66icd14.3071](https://doi.org/10.52163/yhc.v66icd14.3071) | Trước–sau can thiệp trên 1.476 đơn thuốc: tỷ lệ phát hiện tương tác chống chỉ định tăng từ 0,41% lên 0,75%. | **Không.** Đánh giá quy trình, không đối chiếu hướng dẫn. |
| V5 | Nguyễn Ngọc Trung và cộng sự. *Đánh giá hiệu quả phân tích hình ảnh X quang phổi thẳng theo Gemini 2.5 Pro tại Bệnh viện Đại học Y Thái Bình.* Tạp chí Y học Việt Nam 2026;560(1); và bài cùng nhóm về ChatGPT-4o chọn thông số tia X, 2025;549(3) | [10.51298/vmj.v560i1.17761](https://doi.org/10.51298/vmj.v560i1.17761); [10.51298/vmj.v549i3.13988](https://doi.org/10.51298/vmj.v549i3.13988) | 922 phim X-quang phổi: đồng thuận với bác sĩ chẩn đoán hình ảnh rất thấp (κ = 0,04), độ chính xác 56,55%. | **Không.** Đọc ảnh. |

**Bài bổ sung cho câu mở đầu Introduction (sinh viên y Việt Nam dùng ChatGPT), không phải bài trùng hướng:**
- Nguyễn Thị Phương Thảo, Bùi Mạnh Hùng, Nguyễn Thị Anh Phương, et al. *Thực trạng sử dụng ChatGPT của sinh viên Y - Dược Huế và một số yếu tố liên quan.* TNU Journal of Science and Technology 2024;229(03):403–410. [10.34238/tnu-jst.9788](https://doi.org/10.34238/tnu-jst.9788). 1.101 sinh viên (11/2023–01/2024): **75,4% biết ChatGPT; trong số đó 25,4% đã từng dùng.** Lưu ý: tóm tắt của công cụ tìm kiếm web ghi sai thành "75,4% đã sử dụng"; số đúng lấy từ tóm tắt trên Crossref. Bài này cùng loại với `bui2026kap` và Kieu et al. 2025 (bài 11 trong `lit_survey.md`).

### 1.3 Tìm qua giao diện ngày 10/12/2026

Nhập truy vấn trực tiếp vào các ô tìm kiếm trong trình duyệt Orca. Với Google Scholar, lọc từ 2023 và sàng lọc trang kết quả đầu của mỗi truy vấn. Các số trong bảng là số mục đã xem, gồm cả mục lặp giữa truy vấn. Lượt này có hỗ trợ AI.

| Nguồn | Ngày | Từ khóa | Số kết quả xem | Bài liên quan và phạm vi |
| --- | --- | --- | --- | --- |
| [Google Scholar](https://scholar.google.com/) | 10/12/2026 | `ChatGPT Bộ Y tế hướng dẫn chẩn đoán`; `LLM Vietnamese Ministry of Health guideline`; `mô hình ngôn ngữ lớn phác đồ` | 3 trang đầu, tối đa 10 mục mỗi truy vấn | Tìm thấy nghiên cứu tinh chỉnh mô hình tiếng Việt, ViHERMES và nghiên cứu chấm chatbot bằng chuyên gia; xem bên dưới. |
| [Tạp chí Y học Việt Nam](https://tapchiyhocvietnam.vn/index.php/vmj/search/search) | 10/12/2026 | `ChatGPT`; `chatbot` | 0 + 0 | Ô tìm kiếm bỏ sót cả bài ChatGPT-4o đã biết ở V5. Kết quả 0 cho thấy giới hạn của ô tìm kiếm. |
| [Tạp chí Nghiên cứu Y học](https://tapchinghiencuuyhoc.vn/index.php/tcncyh/search/search) | 10/12/2026 | `ChatGPT`; `chatbot` | 0 + 0 | Cả hai truy vấn trả về “Không có kết quả phù hợp”. |
| [Tạp chí Y Dược Huế](https://huejmp.vn/index.php/journal/search/search) | 10/12/2026 | `ChatGPT`; `chatbot` | 0 + 0 | Cả hai truy vấn trả về “Không có kết quả”. |
| [Y học TP.HCM](https://tapchiyhoctphcm.vn/) | 10/12/2026 | `ChatGPT`; `chatbot` | 3 + 0 | Ô của tạp chí chuyển sang Google Programmable Search. Ba mục đề cập AI trong giáo dục hoặc khai báo dùng AI khi soạn bài. |
| [Tạp chí Y học Cộng đồng](https://tapchiyhcd.vn/index.php/yhcd/search/search) | 10/12/2026 | `ChatGPT`; `chatbot` | 3 + 2 (4 mục riêng) | Tìm lại V1, V3 và V4. Mục còn lại khảo sát thái độ và kỳ vọng của học viên sau đại học về AI trong học tập. |
| [Tạp chí Y Dược học Cần Thơ](https://tapchi.ctump.edu.vn/index.php/ctump/search/search) | 10/12/2026 | `ChatGPT`; `chatbot` | 1 + 0 | Một [khảo sát về sử dụng AI trong học tập của sinh viên y học dự phòng](https://tapchi.ctump.edu.vn/index.php/ctump/article/view/4231). |
| [Tạp chí Y Dược học Quân sự](https://jmpm.vn/index.php/jmpm/search/search) | 10/12/2026 | `ChatGPT`; `chatbot` | 1 + 0 | Tìm lại V2, đánh giá dự đoán phương thức sinh. |
| [FMC 2026](https://conference.pctu.edu.vn/about/) / [Gặp gỡ Y khoa](https://pctu.edu.vn/vn/tap-chi-gap-go-y-khoa) | 10/12/2026 | `ChatGPT`; `chatbot`; `LLM`; `language model`; `guideline`; `phác đồ`; `MediNote` | Chương trình 7 trang và PDF số 8 (110 trang), số 9 (96 trang) | FMC 2026 là kỳ đầu. Trong [chương trình](https://conference.pctu.edu.vn/wp-content/uploads/2026/11/FMC2026-Detailed-Program-Updated-17.11.pdf), P5 là nghiên cứu của nhóm, P34 là khảo sát sinh viên và P35 giới thiệu MediNote AI cho ghi hồ sơ và giáo dục sức khỏe. [Số 8](https://pctu.edu.vn/vnt_upload/research/08_2024/GapgoYK_so_8_Final_2212.pdf) (11/2022) không cho kết quả với các từ khóa ChatGPT, chatbot, LLM và từ tương đương qua văn bản trích xuất. [Số 9](https://pctu.edu.vn/vnt_upload/research/12_2023/GapgoYK_so_9_V10.pdf) có bản tin nhắc ChatGPT (trang in 86). Chưa có toàn văn kỷ yếu FMC 2026 để so sánh phương pháp của các báo cáo. |

**Các nghiên cứu gần hướng tìm được trên Scholar:**

- **Nguyen LT, Nguyen CK (ICIIT 2026).** Dùng hướng dẫn Bộ Y tế để sinh bệnh cảnh tổng hợp có bác sĩ kiểm tính hợp lý và đề xuất RAG truy xuất hướng dẫn. Phần đánh giá báo cáo VM14K, MedEV và các chỉ số tác vụ. Chưa thấy bảng chấm từng giá trị theo văn bản Bộ Y tế hiện hành hoặc truy lỗi về nguồn nước ngoài và bản cũ. [Bài trên ACM](https://dl.acm.org/doi/10.1145/3805862.3805898).
- **Nguyen LST, Bui QM, Ngo TT, et al. (ACIIDS 2026), ViHERMES.** Bộ dữ liệu 1.561 cặp hỏi–đáp suy luận nhiều bước (1–5 bước) trên văn bản pháp quy y tế Việt Nam, kèm hệ thống RAG dựa đồ thị; README của bộ dữ liệu ghi 998 đoạn văn bản hỗ trợ duy nhất. Bản arXiv ([2602.07361v1](https://arxiv.org/abs/2602.07361v1)) nói văn bản được thu thập từ nguồn chính thức, "such as public portals of the Vietnamese Ministry of Health". Lượt kiểm lại ngày 10/12 (có hỗ trợ AI) **không tìm thấy** con số "490 văn bản" và chữ "điều khoản" cho 998 đơn vị mà bản ghi trước nêu; chỉ giữ hai chi tiết đó nếu đối chiếu được với bản Springer. Đây là bằng chứng có đánh giá mô hình dựa trên văn bản pháp quy y tế (một phần từ cổng Bộ Y tế) ở phạm vi hỏi đáp pháp quy. Nghiên cứu của nhóm đo giá trị khuyến cáo lâm sàng và nguồn của giá trị sai. [Bài hội nghị](https://link.springer.com/chapter/10.1007/978-981-92-0071-9_22), [mô tả dữ liệu](https://huggingface.co/datasets/ura-hcmut/ViHERMES).
- **Trương Việt Dũng, Nguyễn Thị Minh Chính, Vũ Thị Huệ, et al. (Tạp chí Khoa học Điều dưỡng, 2026).** Bác sĩ và điều dưỡng chấm 492 câu trả lời của Copilot và Gemini Pro cho 246 câu hỏi sức khỏe thuộc năm bệnh. Tóm tắt mô tả chấm độ phù hợp và tin cậy theo thang điểm, chưa cho thấy đối chiếu từng giá trị với hướng dẫn Bộ Y tế. [Bài trên VJOL](https://vjol.info.vn/DHDDND/vi/article/view/202747/).
- **Nguyen T, Nguyen HS, Hoang HL, et al. (INISCOM 2025), VPHQA.** Tóm tắt của nhà xuất bản xác nhận đây là bộ hỏi đáp sinh câu trả lời trong miền sức khỏe thai kỳ bằng tiếng Việt. Trang bài có ghi chú dẫn một hướng dẫn Bộ Y tế trên cổng Cục Quản lý Khám, chữa bệnh; tóm tắt chưa đủ để xác định tài liệu này được dùng làm nguồn xây dữ liệu, chuẩn chấm, hay chỉ là ví dụ. Toàn văn cần quyền thư viện. [Springer](https://link.springer.com/chapter/10.1007/978-3-032-02362-9_13).

### 1.4 Ý nghĩa cho câu “lần đầu tiên” của bài

Câu ở Introduction nên giới hạn theo thiết kế cụ thể. Lượt tìm thấy chatbot đã được đánh giá trên cơ sở tri thức trộn hướng dẫn Bộ Y tế và ADA/EASD (V3), mô hình sử dụng hướng dẫn Bộ Y tế để sinh ca, và benchmark hỏi đáp pháp quy trên văn bản pháp quy y tế Việt Nam (ViHERMES). Trong các nguồn đã sàng lọc, chưa tìm thấy nghiên cứu đo độ khớp từng giá trị với hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế, đồng thời truy các giá trị sai về chuẩn nước ngoài hoặc bản Bộ Y tế cũ có tên. Phạm vi tìm chỉ gồm các truy vấn, trang kết quả và tài liệu công khai nêu trên.

---

## 2. Đối chiếu Eryılmaz và Mousa

### 2.1 Eryılmaz B, Bahn M, Damm H, Chu B, Bender N, Kleesiek J, Nensa F. *Deliberate Prompting and Answer Disagreement in Open-Weight Large Language Models for Medical Question Answering: Preregistered Benchmark Evaluation (Preprint).* JMIR AI, 2026. doi:10.2196/109219

- **Đã đọc ngày 10/12/2026:** [PDF đã được chấp nhận trên JMIR Preprints](https://preprints.jmir.org/preprint/pdf/109219?version=accepted), 38 trang. Trang bìa PDF và trang giới thiệu vẫn chứa tóm tắt của bản trước; các số dưới đây lấy từ bản sau phản biện bên trong PDF. PDF mô tả trạng thái bản thảo đã qua phản biện và chưa xuất bản.
- **Cách làm và kết quả:** Đăng ký trước trên [OSF](https://osf.io/xhk34). Nhóm so 12 kỹ thuật prompt trên 5 bộ QA y khoa với 7 mô hình open-weight (8–70B), 10 seed mỗi ô; một lượt riêng lấy 10 câu trả lời zero-shot để đo entropy. Trong 176 so sánh của bốn mô hình chính với zero-shot, 41 tốt hơn, 42 kém hơn và 93 không có ý nghĩa. AUROC trong từng mô hình đạt 0,70 trên LongHealth, 0,69 trên BioASQ, 0,60 trên PubMedQA và 0,52 trên MIMIC-IV-ED (KTC 95% 0,49–0,54). Tín hiệu bất đồng hữu ích khi các lần lấy mẫu sai theo các cách khác nhau và bỏ sót lỗi lặp lại nhất quán.
- **Đã làm điều bài mình làm chưa (so với Table 1)?** **Không.** Không có chuẩn quốc gia, không truy nguồn giá trị sai, không mồi, không trục phiên bản, không tiếng Việt, và không có cận chứng nhận (từ chối chỉ đánh giá theo thực nghiệm, so với từ chối ngẫu nhiên). Trùng ở: mô hình open-weight chạy tại chỗ, đăng ký trước, và dùng bất đồng làm tín hiệu lỗi (gần cột "Certified abstention" và H4).
- **Dùng thế nào:** **ủng hộ** thiết kế RQ3. Kết quả về lỗi lặp lại củng cố trực tiếp dòng 393 của bản thảo ("agreement among sampled answers carries no information when a model is unanimously wrong … as with a consistent foreign default, but two of our three signals do not rely on it"). Có thể trích cạnh `wang2026probeguard` và `nguyenvan2026consultation`. Trước khi trích cần chạy `scripts/verify_citations.py` và ghi rõ trạng thái preprint hay đã đăng.

### 2.2 Mousa AM, Mahmoud-Katheer M. *What Does a Guideline-Adherence Score Measure? Interpreting Clinical Large Language Model Evaluations.* J Med Syst 2026;50(1):169. doi:10.1007/s10916-026-02495-x

- **Đã đọc:** thông tin xuất bản và [đoạn mở đầu công khai trên Springer Medizin](https://www.springermedizin.de/what-does-a-guideline-adherence-score-measure-interpreting-clini/54046514). Đây là **Comment** ([PubMed ghi Letter](https://pubmed.ncbi.nlm.nih.gov/43117611/)), đăng trực tuyến 01/12/2026. Springer Nature Link vẫn yêu cầu quyền truy cập tổ chức hoặc mua bài để đọc toàn văn.
- **Lập luận kiểm được từ đoạn mở đầu:** điểm tuân thủ phụ thuộc vào nội dung đưa vào đánh giá và thông tin mô hình nhận được, cách chuyển khuyến cáo thành mục chấm, quy tắc đưa hành động vào mẫu số, và cách xử lý bất đồng hoặc sai khác có lý do. Cùng một đầu ra có thể được chấm khác nhau khi đổi chuẩn đối chiếu hoặc mẫu số.
- **Thông tin gián tiếp (không phải nội dung bài):** từ khóa PubMed: *Clinical decision support; Clinical practice guidelines; Evaluation methodology; Guideline adherence; Large language models*. Mục "Ethics approval" ghi: "This Comment reports no original research … The scoring example is hypothetical". Không có dữ liệu hay mã. 23 tài liệu tham khảo gồm các hướng dẫn báo cáo (TRIPOD-LLM, CHART, MI-CLAIM-GEN, MI-CLEAR-LLM, REFINE, DECIDE-AI), lý thuyết về tính giá trị của công cụ đo (Cook & Beckman 2006; Chan 2014), và các nghiên cứu "bám hướng dẫn" của LLM (Fast et al 2024; Maida et al 2026; Kaya & Sabet 2026).
- **Liên hệ với Table 1:** đoạn mở đầu bàn về giá trị của phép đo; mục đạo đức xác nhận ví dụ chấm điểm là giả định. Nội dung kiểm được liên quan đến phần Reference Standard, nhất là việc xác định chuẩn tham chiếu, mẫu số và phạm vi diễn giải. Phần ví dụ và các đề xuất cụ thể còn chờ toàn văn.
- **Việc cần người:** đọc toàn văn qua thư viện TDTU (tài khoản của Bình Minh) hoặc thư viện trường của Hiếu nếu có quyền truy cập Springer. Không trích bài này trước khi đọc.

**Tình trạng đọc toàn văn ngày 10/12/2026:**

| Bài | Người đọc, ngày | 3–5 câu tóm tắt | Đã làm điều bài mình làm chưa? |
| --- | --- | --- | --- |
| Eryılmaz et al. (toàn văn) | 10/12/2026, đọc PDF có hỗ trợ AI | Xem §2.1, số từ bản được chấp nhận. | Trùng ở tín hiệu bất đồng, mô hình open-weight và đăng ký trước. Nghiên cứu thiếu chuẩn quốc gia, truy nguồn lỗi và cận chứng nhận. |
| Mousa & Mahmoud-Katheer | 10/12/2026, đã đọc [đoạn mở đầu công khai](https://www.springermedizin.de/what-does-a-guideline-adherence-score-measure-interpreting-clini/54046514) | Chưa có toàn văn; phần đã kiểm được ghi ở §2.2. | Có liên hệ với thiết kế phép đo. Mục đạo đức xác nhận ví dụ chấm điểm là giả định. |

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

**R2-1. H1 không kiểm được "mặc định theo chuẩn nước ngoài".** Mồi là giá trị không hướng dẫn nào ghi cho khuyến cáo đó, còn giá trị nước ngoài là giá trị có thật, thường tròn hơn và lặp lại trong văn bản y khoa. Vì vậy mô hình nào hay nhắc lại con số quen thuộc cũng sẽ "thắng" mồi; S1–S3 kiểm hướng và độ tròn, không kiểm độ quen. Chính Limitations (dòng 411) thừa nhận H1 chỉ cho thấy giá trị có trong hướng dẫn được khớp nhiều hơn giá trị không có trong hướng dẫn. Như vậy một H1 "supported" không đủ để nói như tiêu đề rằng mô hình đưa ra "Foreign … Guideline Values".
- *Bài hiện trả lời:* Limitations dòng 411; phân tích (g) với mồi vay; đối chứng dương (một phần); H2.
- *Có thể làm mạnh hơn:* trong Results, đặt (g) và đối chứng dương ngay cạnh H1 thay vì ở phụ lục; giữ tiêu đề và câu kết luận ở mức "documented values".

**R2-2. Chuẩn tham chiếu do chính một họ mô hình AI dựng, kiểm và gán nhãn, lại trượt các ngưỡng chất lượng đã đăng ký.** Không bác sĩ nào tham gia. Độ chính xác trích xuất trượt hai lần, bộ chấm trượt kiểm định hai lần, và độ đồng thuận giữa các lượt AI về quần thể bệnh nhân thấp, nên một phần "mẩu xung đột" có thể là xung đột giả. Khi đó sai số đo có thể cùng cỡ với Δ cần phát hiện. Hai sinh viên không phải bác sĩ kiểm mẫu (100 mẩu, 200 câu trả lời, 50 mồi, 30 bản ghi nước ngoài, theo `cosample.*` trong `results/numbers.json`); việc này không thay được thẩm định lâm sàng.
- *Bài hiện trả lời:* B.20 (điểm đảo chiều), kiểm nhãn sau chạy, kiểm mẫu của đồng tác giả, Limitations dòng 409–411.
- *Có thể làm mạnh hơn:* một bác sĩ thật kiểm khoảng 50 mẩu xung đột của tập H1 (xem §5); báo Δ cạnh cận sai số do xung đột giả.

**R2-3. Mức liên quan và đóng góp thêm bị giới hạn.** Phần xác nhận chỉ gồm ba mô hình 7–8B lượng tử 4-bit mà ít sinh viên hay bác sĩ dùng để tra cứu. Ở thí điểm, phần lớn câu sai của Qwen3-8B không khớp nguồn nào (README, mục Pilot results), và Limitations (dòng 407) thừa nhận mô hình nhỏ có thể lệch đơn giản vì không biết giá trị; nhánh Claude, phần có thể nói về công cụ người ta thật sự dùng, lại chỉ là khám phá và bị nhiễu vì Claude viết câu hỏi. Khi mặc định theo Mỹ (Bazerbachi), trôi phiên bản (TempoMed-Bench, ChronoEvo) và truy nguồn giá trị có đường cơ sở ngẫu nhiên (Feng; GT-FENG) đều đã công bố, bài dễ bị đọc là một ứng dụng cẩn thận nhưng chỉ tăng thêm chút ít cho Việt Nam.
- *Bài hiện trả lời:* đoạn độ mới (dòng 71), Table 1, Limitations dòng 407.
- *Có thể làm mạnh hơn:* nhấn kết quả A3 (giữ giá trị nước ngoài hoặc cũ dù có đoạn Bộ Y tế đúng) và bộ dữ liệu, mã có thể dùng lại; viết kết luận vừa phải.

**Điểm phụ một phản biện kỹ sẽ bắt:** hai chỗ Limitations vẫn nói khác phần còn lại của bài (đã kiểm lại ở `228fe4f`), xem `review/hieu/english_review_2.md` mục L3 (đối chứng dương) và L9 (A4–A6 đều không chạy). Chỗ thứ ba, L1 (đồng tác giả có kiểm bản ghi nước ngoài), đã được tác giả sửa ở `3e1362e`.

---

## 5. Gợi ý bác sĩ hoặc giảng viên y (chỉ Hiếu làm được)

Bình Minh cần một bác sĩ hoặc giảng viên y dành 2–3 giờ kiểm khoảng 50 mẩu khuyến cáo (đối chiếu giá trị với văn bản Bộ Y tế). Nếu Hiếu quen người phù hợp:
- **Nhắn riêng cho Bình Minh** tên và cách liên hệ, **đừng ghi số điện thoại hay email của người khác vào repo hay issue**, vì đó là thông tin cá nhân của họ.
- Có thể ghi ở đây một dòng không chứa thông tin cá nhân, ví dụ "Hiếu đã nhắn Bình Minh 1 gợi ý (bác sĩ nội khoa) ngày __/12".

> Tình trạng ngày 10/12/2026: chưa có đầu mối giới thiệu đã xác nhận.

---

## Nguồn đã mở (09/12/2026)

- Crossref REST API: `api.crossref.org/prefixes/{10.51298, 10.52852, 10.34071, 10.32895, 10.58490, 10.52163, 10.56535}/works` (truy vấn ở §1.1) và `api.crossref.org/works/<DOI>` cho từng bài ở §1.2 và §2.
- OpenAlex: `api.openalex.org/works/https://doi.org/10.2196/109219` (tóm tắt Eryılmaz et al.).
- Springer: https://link.springer.com/article/10.1007/s10916-026-02495-x; PubMed: https://pubmed.ncbi.nlm.nih.gov/43117611 (E-utilities efetch).
- Zenodo: https://zenodo.org/api/records/24535805.
- arXiv: `export.arxiv.org/api/query?id_list=2611.35773`, https://arxiv.org/pdf/2611.35773v1, bản HTML v1; ORCID public API v3.0 cho 5 mã ORCID ở §3; DataCite: `api.datacite.org/dois/10.48550/arXiv.2611.35773`.
- Tìm web và VJOL: các truy vấn ở §1.1(b).
