# Issue #2: Kiểm 4 trích dẫn không có DOI

- **Ngày kiểm:** 08/12/2026. **Người phụ trách:** Hiếu (`yuutosolonely`).
- **Cách làm và giới hạn:** việc tra cứu, tải nguồn và đối chiếu do Claude Code (AI) chạy trên máy của Hiếu. Mọi kết luận dưới đây dựa trên nguồn đã mở thật (link ở cột "Bằng chứng"), không dựa vào trí nhớ. **Để tính là người kiểm (HG7.3), Hiếu cần tự mở 4 link chính ở bảng dưới bằng trình duyệt và xác nhận.** Không sửa `manuscript/references.yaml`; mọi đề xuất chỉ nằm trong tệp này.
- **Không mở** `data/runs/`.

## Kết quả (4 dòng)

| Khóa | Kết luận | Đối chiếu tên, tác giả, năm, nơi đăng, tập/trang | Đề xuất sửa `references.yaml` |
| --- | --- | --- | --- |
| `holm1979sequential` | **Khớp** | Trang bìa JSTOR: "A Simple Sequentially Rejective Multiple Test Procedure. Author(s): Sture Holm. Source: Scandinavian Journal of Statistics, Vol. 6, No. 2 (1979), pp. 65-70. Stable URL: http://www.jstor.org/stable/4615733". | Tùy chọn: thêm số (issue) cho đầy đủ, `venue: Scandinavian Journal of Statistics 6(2):65-70`. **Không thêm DOI** (xem ghi chú 1). |
| `korn1998survey` | **Khớp hoàn toàn** | Trang 193 của PDF chính thức Statistics Canada: "Survey Methodology, December 1998, Vol. 24, No.2, pp. 193-201, Statistics Canada", tiêu đề đúng từng chữ, tác giả "Edward L. Korn and Barry I. Graubard" (Korn đứng đầu). | Không cần sửa. |
| `nguyen2023vistral` | **Khớp với model card** | Model card trên Hugging Face có khối BibTeX `@article{chien2023vistral, author = {Chien Van Nguyen, Thuat Nguyen, Quan Nguyen, Huy Nguyen, Björn Plüster, Nam Pham, Huu Nguyen, Patrick Schramowski, Thien Nguyen}, title = {Vistral-7B-Chat - Towards a State-of-the-Art Large Language Model for Vietnamese}, year = 2023}`: đủ 9 tác giả, tiêu đề khớp từng chữ, năm 2023. | Khi nộp: cập nhật ngày truy cập trong `venue` (hiện là 27/09/2026). Giữ dạng "model card" (xem ghi chú 3). |
| `qwen2025blog` | **Khớp** | Trang blog: tiêu đề "Qwen3: Think Deeper, Act Faster", dòng tác giả "April 29, 2025 · 10 min · 2036 words · Qwen Team", thẻ meta `article:published_time 2025-04-29`; nội dung có "Qwen3 models are supporting 119 languages and dialects" và bảng ngôn ngữ "Austroasiatic: Vietnamese, Khmer". | Trang cũ đang tự chuyển hướng sang `https://qwen.ai/blog?id=qwen3` (tôi chưa mở trang đích): nên thêm URL mới hoặc bản lưu Wayback để tránh link chết. |

## Bằng chứng và ghi chú

1. **holm1979sequential.** Bản sao trang bìa JSTOR (bản lưu Wayback ngày 19/10/2026 của tệp do OpenAlex trỏ tới): http://web.archive.org/web/20261019192004/https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf. Đối chiếu thêm: OpenAlex `W2121044470` (tập 6, tr. 65–70, tác giả Sture Holm, `doi: null`) và trích dẫn trên Wikipedia (tập 6, số 2, tr. 65–70, MR 538597, JSTOR 4615733). Trang JSTOR gốc chặn truy cập tự động.
   **Không có DOI đăng ký:** `https://doi.org/10.2307/4615733` trả HTTP 404, API handle trả `responseCode 100` (không tồn tại), Crossref `works/10.2307/4615733` trả 404. Lưu ý: bản tóm tắt của công cụ tìm kiếm web khẳng định sai rằng DOI này tồn tại, nên đừng thêm DOI theo các nguồn như vậy. Ghi chú hiện có trong `references.yaml` là đúng.
   **Câu trích trong bài** (`main.md:220`, "H2–H4 form one Holm family [@holm1979sequential]"): phù hợp với nội dung bài gốc (thủ tục Bonferroni loại bỏ tuần tự, kiểm soát sai số loại I theo họ).
2. **korn1998survey.** URL trong `references.yaml` (`https://www150.statcan.gc.ca/n1/pub/12-001-x/1998002/article/4356-eng.pdf`) trả 403 "Security Check" với truy cập tự động; Hiếu mở bằng trình duyệt sẽ xem được. Tôi đọc bản lưu Wayback ngày 10/04/2026 của đúng URL đó: http://web.archive.org/web/20260410202405/https://www150.statcan.gc.ca/n1/pub/12-001-x/1998002/article/4356-eng.pdf (9 trang, bản quét).
   Ba danh mục tham khảo độc lập trên Crossref (của các bài có DOI trích bài này) đều ghi tác giả đầu Korn, năm 1998, *Survey Methodology*, **tập 24**, trang đầu 193: JSSAM `10.1093/jssam/smy019`, Stata Journal `10.1177/1536867x19874221`, Statistics in Medicine `10.1002/sim.9701`. Tài liệu hàm `svyciprop` của gói R `survey` ghi "Survey Methodology 23:193-201": đó là lỗi của tài liệu R, đừng theo.
   **Câu trích trong bài** (`main.md:220`, "per-model P values from a design-effect Clopper–Pearson construction [@korn1998survey]"): được nguồn ủng hộ. Ở §2, công thức (2.1)–(2.2), bài định nghĩa cỡ mẫu hiệu dụng n\* = p̂(1−p̂)/var(p̂) ("n divided by an estimator of the design effect") và bậc tự do hiệu chỉnh n\*_df, rồi thay vào giới hạn Clopper–Pearson (1.2).
3. **nguyen2023vistral.** Trang đã mở: https://huggingface.co/Viet-Mistral/Vistral-7B-Chat (08/12/2026). Repo có kiểm soát truy cập (`gated: manual`): tệp README thô trả 401 khi chưa đăng nhập, nhưng trang model card hiển thị công khai cả mục Citation. Theo API Hugging Face, repo tạo ngày 14/01/2024 và sửa lần cuối ngày 27/02/2024; năm 2023 trong trích dẫn lấy theo BibTeX do chính nhóm tác giả ghi, không phải ngày phát hành. Không tìm thấy bài báo hay bản arXiv (tìm theo tên trên arXiv API và OpenAlex). Lưu ý: arXiv có một bài khác trùng tên "Vistral: Streaming Egocentric Video Generation…" nhưng không liên quan. BibTeX của nhóm tác giả dùng `@article` mà không có tên tạp chí, nên giữ dạng "Hugging Face model card" như `references.yaml` hiện nay là đúng.
4. **qwen2025blog.** Trang đã mở: https://qwenlm.github.io/blog/qwen3/ (08/12/2026, HTTP 200). Đầu trang hiện thông báo "We have a new blog! View this page at qwen.ai" và tự chuyển hướng sau 5 giây. Khóa này chỉ được trích ở Appendix 4 §1.1 (câu về tiếng Việt của Qwen3), không có trong thân `main.md`.

## Bình luận đề xuất cho issue #2 (dán nguyên văn nếu Hiếu đồng ý)

> Kết quả kiểm 4 trích dẫn (08/12/2026; chi tiết và link trong `review/hieu/citation_check.md`):
> 1. `holm1979sequential`: **khớp** (Sture Holm, Scand J Stat 6(2):65–70, 1979, JSTOR 4615733). Không có DOI đăng ký (doi.org và Crossref đều trả 404). Đề xuất thêm số "(2)".
> 2. `korn1998survey`: **khớp hoàn toàn** (Korn EL, Graubard BI, Survey Methodology 24(2):193–201, 12/1998, theo trang 193 của PDF Statistics Canada). Câu "design-effect Clopper–Pearson" được §2 ủng hộ.
> 3. `nguyen2023vistral`: **khớp** với BibTeX trên model card (9 tác giả, tiêu đề đúng, năm 2023). Repo tạo 14/01/2024; không có bài báo/arXiv. Đề xuất cập nhật ngày truy cập khi nộp.
> 4. `qwen2025blog`: **khớp** (Qwen Team, 29/04/2025; "119 languages and dialects"; tiếng Việt thuộc nhóm Austroasiatic). Trang đang chuyển hướng sang qwen.ai/blog?id=qwen3; nên thêm URL mới.
>
> Ghi chú: phần tra cứu do AI (Claude Code) thực hiện trên máy của Hiếu; Hiếu chưa tự mở lại từng link, nên đây là lượt kiểm có AI hỗ trợ, chưa phải kiểm của người.

---

## Đối chiếu lại link (issue #7, mục 2)

### Lượt kiểm lại bằng máy, 09/12/2026 (Claude Code trên máy của Hiếu, **chưa phải kiểm của người**)

| Khóa | Link chính (Hiếu cần tự mở) | Máy mở lại 09/12 | Nội dung máy tìm lại được trên trang |
| --- | --- | --- | --- |
| `holm1979sequential` | Bản Wayback trang bìa JSTOR: http://web.archive.org/web/20261019192004/https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf | HTTP 200 (PDF 1,06 MB) | Không trích lại chữ (PDF quét); `https://doi.org/10.2307/4615733` vẫn trả **404**, tức vẫn không có DOI. |
| `korn1998survey` | URL gốc Statistics Canada: https://www150.statcan.gc.ca/n1/pub/12-001-x/1998002/article/4356-eng.pdf | Gốc: **403** với máy (trang kiểm tra bảo mật); bản Wayback: HTTP 200 (PDF 724 KB) | Như ngày 08/12. Hiếu mở URL gốc bằng trình duyệt để xem trang 193. |
| `nguyen2023vistral` | https://huggingface.co/Viet-Mistral/Vistral-7B-Chat | HTTP 200 | Khối BibTeX `chien2023vistral` vẫn có trên trang. API Hugging Face: tạo 14/01/2024, sửa lần cuối 27/02/2024, `gated: manual` (như ngày 08/12). |
| `qwen2025blog` | https://qwenlm.github.io/blog/qwen3/ (và URL mới https://qwen.ai/blog?id=qwen3) | Cả hai HTTP 200 | Trang cũ vẫn có "April 29, 2025", "119 languages and dialects" và dòng "Austroasiatic: Vietnamese, Khmer". Trang mới mở được nhưng máy chưa đối chiếu nội dung (trang dựng bằng JavaScript). |

Không có thay đổi nào so với kết luận ngày 08/12.

### Lượt đối chiếu nguồn ngày 10/12/2026

Đã đối chiếu 4/4 trích dẫn có hỗ trợ AI. Bốn bản ghi khớp thông tin thư mục; nguồn Qwen mới hiển thị đúng nội dung dùng trong bài. Holm được đối chiếu từ bản PDF của USP khi bản Wayback không hiển thị.

| Khóa | Ngày đối chiếu | Kết quả và nguồn |
| --- | --- | --- |
| `holm1979sequential` | 10/12/2026 | Khớp tác giả, tên, năm, tập 6(2), trang 65–70 và nội dung thủ tục. Link Wayback không hiển thị trong lượt này, đối chiếu [trang bìa và bài gốc do USP lưu](https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf#page=1). |
| `korn1998survey` | 10/12/2026 | Khớp tác giả, năm, tập 24(2), trang 193–201 và cách dùng cỡ mẫu hiệu dụng. [PDF của Statistics Canada](https://www150.statcan.gc.ca/n1/en/pub/12-001-x/1998002/article/4356-eng.pdf). |
| `nguyen2023vistral` | 10/12/2026 | Khớp 9 tác giả, tên và năm 2023 trong BibTeX của [model card](https://huggingface.co/Viet-Mistral/Vistral-7B-Chat). |
| `qwen2025blog` | 10/12/2026 | Khớp trên cả trang cũ và [trang Qwen mới](https://qwen.ai/blog?id=qwen3). Trang mới hiển thị Qwen Team, 29/04/2025, 119 ngôn ngữ/phương ngữ và Vietnamese trong nhóm Austroasiatic. |

### Cập nhật ngày 10/12/2026: những gì `main` đã áp dụng

Đối chiếu `manuscript/references.yaml` ở `228fe4f` với `fe5db69`:

- `holm1979sequential`: venue nay ghi `6(2):65-70` (thêm số "(2)" như đề xuất ở trên), trường `refcheck` dẫn về tệp này (commit `877b663`).
- `nguyen2023vistral`, `qwen2025blog`: thêm `accessed: 2026-09-27`, lấy từ ghi chú sẵn có của chính hai mục. URL Qwen mới (`https://qwen.ai/blog?id=qwen3`) chưa được thêm.
- `korn1998survey`: không đổi.
- Cả bốn mục vẫn `checked_by_human: false`, đúng với tình trạng dòng xác nhận bên dưới còn trống.
- Số dòng: câu trích Holm và Korn nay ở `main.md:220` (ở bản đọc đầu là `main.md:210`).

### Kết quả đối chiếu nguồn (có hỗ trợ AI)

> Đối chiếu ngày 10/12/2026: **4/4 trích dẫn khớp thông tin thư mục**. Holm được kiểm qua bản sao USP. Korn khớp hồ sơ chính thức của Statistics Canada. Qwen hiển thị đúng nội dung sau khi chuyển sang địa chỉ mới.

### Đối chiếu lại và xác nhận (Hiếu phụ trách)

> **18/12/2026 — 4/4 trích dẫn khớp thông tin thư mục.** Không phát hiện sai khác thư mục. Link Wayback của Holm không hiển thị bài, đối chiếu bản sao JSTOR do USP lưu. Link Statistics Canada có `/n1/pub/` hiện trang kiểm tra trình duyệt, đối chiếu PDF chính thức qua `/n1/en/pub/`. Năm 2023 của Vistral khớp BibTeX trong model card. Blog Qwen3 khớp bản gốc, có chuyển hướng sang địa chỉ mới. [Holm](https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf#page=1) · [Korn và Graubard](https://www150.statcan.gc.ca/n1/en/pub/12-001-x/1998002/article/4356-eng.pdf#page=1) · [Vistral](https://huggingface.co/Viet-Mistral/Vistral-7B-Chat) · [Qwen3](https://qwenlm.github.io/blog/qwen3/)

Tên ở phần xác nhận: **hiếu**. Chưa xác nhận ngày tự đọc nguồn.

Tác giả chính chỉ tính là kiểm của người và quyết định có đổi `checked_by_human` trong `references.yaml` sau khi Hiếu xác nhận đã tự đọc nguồn.
