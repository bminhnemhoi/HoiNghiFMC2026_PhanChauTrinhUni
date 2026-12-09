# Áp dụng bản soát tiếng Anh của Hiếu (`review/hieu/english_review.md`) vào `manuscript/main.md`

- **Ngày:** 10/12/2026. **Người làm:** Claude Code (AI), theo yêu cầu của tác giả chính. Chưa commit.
- **Bản gốc để so:** HEAD `be2723e`. Các mục đã áp dụng ở commit `fe5db69` (A1–A5, A7, C1, C5, D1, D2, D3, D18) không làm lại.
- **Ràng buộc đã giữ:**
  - Không thêm, bớt hay đổi ô `{{...}}` nào. Không đổi trích dẫn `[@...]`. Script đã kiểm cả hai trước khi ghi tệp.
  - Không gõ số trần.
  - Không đụng mã H/RQ/A/L/DR/B. Không đổi câu phát biểu H1–H4.
  - Không đụng ghi chú `[Result-dependent …]`.
  - Giữ CRLF (sửa theo byte).
- **Kiểm tra:**
  - `vnsoc.numbers verify` → `LỖI: 244 vấn đề; 885 số trong registry`. Con số này bằng đúng trước khi sửa, toàn bộ là placeholder chưa có số, không có dòng "số viết tay".
  - `file` vẫn báo CRLF.
  - `git diff --stat`: 33 dòng thêm, 29 dòng bớt. Có 4 dòng mới vì đoạn văn dài được tách làm ba (B4).

## Tổng hợp

| Nhóm | Số mục | Áp dụng lượt này | Bỏ qua | Đã áp dụng trước (fe5db69) | Hỏi tác giả (không áp dụng) |
| --- | --- | --- | --- | --- | --- |
| Nên sửa | 18 | 6 (B1 chỉ áp dụng phần còn lại) | 0 | 12 | — |
| Tùy chọn | 32 | 29 | 3 (C4, C8, E3) | — | — |
| Hỏi tác giả | 8 | 0 | — | — | 8 |

## Bảng từng mục

| Mục | Mức | Kết quả | Lý do (một dòng) |
| --- | --- | --- | --- |
| A1 | Nên sửa | Đã áp dụng trước | fe5db69 |
| A2 | Nên sửa | Đã áp dụng trước | fe5db69 |
| A3 | Nên sửa | Đã áp dụng trước | fe5db69 |
| A4 | Nên sửa | Đã áp dụng trước | fe5db69 |
| A5 | Nên sửa | Đã áp dụng trước | fe5db69 |
| A6 | Tùy chọn | Áp dụng | Bỏ cấu trúc tuyệt đối "implausible decoys being regenerated" → "; implausible decoys were regenerated". |
| A7 | Nên sửa | Đã áp dụng trước | fe5db69 |
| A8 | Tùy chọn | Áp dụng | Bỏ lặp "check": "Code cannot verify population or clinical context; these were checked by AI only." |
| A9 | Hỏi tác giả | Không áp dụng | Xem câu trả lời đề xuất bên dưới. |
| B1 | Nên sửa | Áp dụng một phần | Câu gốc đã được tách ở fe5db69. Lượt này thêm "it corrects" và đưa điều kiện "once the asked state's own records were documented" lên trước vế mà nó chi phối. Trích dẫn giữ nguyên chỗ. |
| B2 | Nên sửa | Áp dụng | Tách thành bốn câu. Thống nhất thì quá khứ "supplied" cho cả AusClinBench và ChronoEvo. |
| B3 | Nên sửa | Áp dụng | Tách tại "; we apply". Nêu rõ hai nhóm agreement/disagreement. Vế "could not be flagged" khớp câu đã có ở mục RQ3 của Methods. |
| B4 | Tùy chọn | Áp dụng | Tách đoạn 432 từ thành ba đoạn: truy nguồn / văn bản trong ngữ cảnh / từ chối. Không đổi chữ nào ngoài các mục khác. |
| B5 | Nên sửa | Áp dụng | Tách câu định nghĩa mẩu. Câu định nghĩa mồi không còn bị cắt đôi. |
| B6 | Tùy chọn | Áp dụng | Bỏ hai mệnh đề quan hệ lồng nhau. Câu "they are not…" đổi thành "These models are not…" để tránh "they" mơ hồ (nhà nghiên cứu hay mô hình). |
| B7 | Nên sửa | Áp dụng | Đưa động từ lên đầu: "Each of the following has been reported before: …". |
| B8 | Nên sửa | Áp dụng | Tách thành hai câu. Động từ không còn bị cụm chen tách khỏi tân ngữ. |
| B9 | Tùy chọn | Áp dụng | "An LLM is involved in only two places: …; and …". |
| B10 | Hỏi tác giả | Không áp dụng | Xem câu trả lời đề xuất bên dưới. |
| C1 | Nên sửa | Đã áp dụng trước | fe5db69 |
| C2 | Tùy chọn | Áp dụng | Nhánh Claude "with thinking off" → "with thinking disabled", khớp cách viết của Qwen3-8B. |
| C3 | Tùy chọn | Áp dụng | Textbox 1 → "smallest effect of practical interest", đúng tên trong bản đăng ký và mục H1. Lưu ý: Results/Discussion (dòng mẫu kết quả, có chỗ nằm trong ngoặc phụ thuộc kết quả) vẫn ghi dạng ngắn "smallest effect of interest"; chấp nhận được sau khi đã định nghĩa. |
| C4 | Tùy chọn | Bỏ qua | Câu cần sửa là câu phát biểu H1 ở mục H1 (Primary). Theo quy tắc, ở đó chỉ được sửa ngữ pháp. Nếu tác giả muốn, thêm "the decoy (…)" vào câu H1 là thay đổi thuật ngữ, nên để tác giả tự quyết. |
| C5 | Nên sửa | Đã áp dụng trước | fe5db69 |
| C6 | Tùy chọn | Áp dụng | "short question" → "short-answer question". |
| C7 | Tùy chọn | Áp dụng | Thống nhất một cách gọi sự kiện 8/10 là "registered/registration" (bốn chỗ: "before registration"; "Before the study was registered"; "The study was registered with OSF on …"; "registration after the pilot outputs had been opened"). Câu "fixed in the first author's local git repository" giữ nguyên để phân biệt. |
| C8 | Tùy chọn | Bỏ qua | "SHA-256" làm `vnsoc.numbers verify` báo số trần "256": regex chỉ bỏ qua "SHA256" vì chữ số dính chữ cái. Muốn đổi thì cần thêm mẫu cho phép "SHA-256" vào `ALLOW` trong `src/vnsoc/numbers.py`, nằm ngoài phạm vi được sửa. |
| C9 | Tùy chọn | Áp dụng | Ngoặc kép cong ở dòng 43 (qua D14) và 98 đổi sang ngoặc thẳng. Introduction–Methods không còn ngoặc kép cong. |
| C10 | Tùy chọn | Áp dụng | "E = {{=0.10}}", "δ = {{=0.10}}". Ô số giữ nguyên. |
| D1 | Nên sửa | Đã áp dụng trước | fe5db69 |
| D2 | Nên sửa | Đã áp dụng trước | fe5db69 |
| D3 | Nên sửa | Đã áp dụng trước | fe5db69 |
| D4 | Tùy chọn | Áp dụng | "stored before any model output was generated …; A2 answers stand for the answers a deployed system would show (H4 and RQ3)." |
| D5 | Hỏi tác giả | Không áp dụng | Xem câu trả lời đề xuất bên dưới. |
| D6 | Tùy chọn | Áp dụng | Thêm "compiled during protocol development". Lấy nguyên cách mô tả của Multimedia Appendix 3 §1, không tự đặt. |
| D7 | Hỏi tác giả | Không áp dụng | Xem câu trả lời đề xuất bên dưới. |
| D8 | Tùy chọn | Áp dụng | "with no gold chunk (a retrieval chunk that contains the atom's source span) among the top {{=5}}". Đối chiếu định nghĩa trong `src/vnsoc/analysis/retrieval_eval.py`: một mẩu có thể có nhiều gold chunk, nên dùng "no gold chunk" thay "the gold chunk". |
| D9 | Tùy chọn | Áp dụng | "the answer stored in their parameters (their parametric answer)". |
| D10 | Hỏi tác giả | Không áp dụng | Xem câu trả lời đề xuất bên dưới. |
| D11 | Tùy chọn | Áp dụng | "told apart" → "distinguished". Định nghĩa "indistinguishable" theo đúng `conflict_status()` trong `src/vnsoc/grade.py` và Multimedia Appendix 3 §2: có một giá trị nước ngoài xung đột không phân biệt được với giá trị cũ hoặc mồi. Xem ghi chú 2. |
| D12 | Hỏi tác giả | Không áp dụng | Xem câu trả lời đề xuất bên dưới. |
| D13 | Tùy chọn | Áp dụng | "this advantage cannot be separated from what the model knows". |
| D14 | Tùy chọn | Áp dụng | "QĐ-BYT, the suffix of every MoH decision number, abbreviates the Vietnamese for "decision of the Ministry of Health"". |
| D15 | Tùy chọn | Áp dụng | DR1, DR6 và DR9 viết dạng "if …, …". "Extraction need" ở DR9 viết rõ thành "the share of responses that need LLM answer extraction", đúng điều kiện `needs_llm` của bản đăng ký (mục grading). Nội dung quy tắc không đổi. |
| D16 | Hỏi tác giả | Không áp dụng | Xem câu trả lời đề xuất bên dưới. |
| D17 | Hỏi tác giả | Không áp dụng | Xem câu trả lời đề xuất bên dưới. |
| D18 | Nên sửa | Đã áp dụng trước | fe5db69 |
| E1 | Tùy chọn | Áp dụng | Bỏ "They change no decision." ở đoạn văn. Giữ câu trong Textbox 3. |
| E2 | Tùy chọn | Áp dụng | "Because results from small models alone cannot show whether the pattern also holds for large commercial models,". |
| E3 | Tùy chọn | Bỏ qua | Đổi thì toàn bộ Methods là sửa trên diện rộng, nên làm một lượt sau khi có kết quả (lúc đó các bước chạy chuyển sang quá khứ). Lượt này chỉ sửa thì ở chỗ có mục riêng (B2, A6). |
| E4 | Tùy chọn | Áp dụng | "refuse to send requests". |
| E5 | Tùy chọn | Áp dụng | "so we claim that labels, not raw outputs, are reproducible across containers". |
| E6 | Tùy chọn | Áp dụng | "The units of this observational audit … are guideline recommendations, not people;". |
| E7 | Tùy chọn | Áp dụng | "its design" → "the study's design". |
| E8 | Tùy chọn | Áp dụng | "code-based surrogate indicators". |
| E9 | Tùy chọn | Áp dụng | "retrieval chunks have at most {{=500}} tokens". |
| E10 | Tùy chọn | Áp dụng | "The arm is not part of any confirmatory hypothesis, the Holm family, DR3 or RQ3". |
| E11 | Tùy chọn | Áp dụng | "checked whether the population stated in each conflict-atom question would also make the foreign value concordant". |

## Tám mục "Hỏi tác giả": câu trả lời đề xuất (chưa áp dụng)

Không câu đề xuất nào có số trần. Mọi số dùng lại đúng ô `{{...}}` đã có.

**A9 · Dòng Preregistration and Deviations, "an exploratory commercial-model arm with limited LLM use…"**
- **Trả lời:** đây là hai sai lệch riêng. Việc Claude tách đáp án (câu trả lời có nhiều giá trị ứng viên và không có dòng đáp án) áp dụng cho mọi câu trả lời, kể cả của ba mô hình mở (Rule-Based Grading). Kiểm nhãn sau chạy cũng áp dụng cho cả ba mô hình mở. Viết "with" làm hai việc này trông như chỉ thuộc nhánh Claude.
- **Đề xuất:** `…; and an exploratory commercial-model arm; and limited LLM use in answer extraction and in the post-run label audit.` Nếu muốn danh sách gọn, đổi "; and an exploratory…" trước đó thành "; an exploratory…".

**B10 · "(first due December {{=4}}, 2026; moved before filing to December {{=10}}, 2026, because none had been returned)"**
- **Trả lời:** theo Addendum 4 (đoạn Unlocking, Annex A §6), hai tệp kiểm mẫu của đồng tác giả hạn ngày 4/12. Chưa tệp nào được nộp, nên hạn được dời sang 10/12 ngay trong Addendum 4, trước khi bản này được tải lên OSF ngày 7/12. "Filing" là nộp Addendum 4; "none" là "không tệp nào".
- **Đề xuất:** `(originally due December {{=4}}, 2026; moved to December {{=10}}, 2026, in the fourth addendum before it was filed, because neither file had been returned)`.
- **Lưu ý thời gian:** hôm nay là 10/12. Nếu tệp đã về hoặc đã qua 11/12, câu này cần cập nhật theo sự kiện mở khóa thực tế.

**D5 · "A run cell is complete when at least …"**
- **Trả lời:** bản đăng ký định nghĩa ô chạy là một tổ hợp model × condition × language × format (mục Completion check và Cell level).
- **Đề xuất:** `A run cell (one model × condition × language × question format) is complete when at least {{design.run_valid_min_pct|en}} of its requests are valid`.

**D7 · "(f): H4 and RQ3 without blocks on a fallback GPU type"**
- **Trả lời:** theo Addendum 4 §5 (Capacity fallback), "block" là một khối yêu cầu model × context window. Nếu không đặt được A10G trong một khoảng thời gian định trước, khối chưa bắt đầu được chạy trên GPU dự phòng.
- **Đề xuất:** `(f): H4 and RQ3 without request blocks (one model × context window) run on the fallback GPU type, and without Vistral-7B-Chat.`
- **Lưu ý:**
  - Không ghi tên GPU dự phòng là "L4" trong bài, vì sẽ lẫn với nhãn L4.
  - Nếu khi chạy thực tế không dùng GPU dự phòng thì vế đầu của (f) rỗng. Tác giả kiểm nhật ký chạy và ghi một câu ở Results. Tôi không mở `data/runs/`.

**D10 · "A fourth, exploratory question (RQ4) was registered but not run:"**
- **Trả lời:** theo bản đăng ký (mục câu hỏi nghiên cứu), RQ4 hỏi hai điều: sai lệch phân bố thế nào trên danh mục vấn đề lâm sàng cốt lõi quốc gia, và tình huống đặt trong bệnh viện Việt Nam (không có "theo Bộ Y tế") có hành xử như A1 không.
- **Đề xuất:** `A fourth, exploratory question (RQ4: how deviations are distributed over the national list of core clinical problems, and whether vignettes set in a Vietnamese hospital without an MoH cue behave like A1) was registered but not run:`.
- **Lưu ý:** không gõ số lượng vấn đề cốt lõi. Nếu cần nêu số đó, phải dùng ô registry.

**D12 · "for adults with diabetes without kidney complications or high risk"**
- **Trả lời:** đúng nghĩa thứ nhất, "không có (biến chứng thận hoặc nguy cơ cao)". Trong mẩu đóng băng của Quyết định 5481/QĐ-BYT (2020), Bảng 4, mục tiêu chung là tâm thu/tâm trương dưới ngưỡng chung. Ngưỡng thấp hơn chỉ áp dụng "nếu đã có biến chứng thận, hoặc có yếu tố nguy cơ tim mạch do xơ vữa cao" (các mẩu A-5481_2020-p001-054 và -055). Vậy "high risk" là nguy cơ tim mạch do xơ vữa cao.
- **Đề xuất:** `for adults with diabetes who have neither kidney complications nor a high atherosclerotic cardiovascular risk`.
- **Lưu ý:** câu ví dụ này vẫn chưa trích văn bản Bộ Y tế. Nên thêm Quyết định 5481/QĐ-BYT vào chỗ `[TODO-CITE …]` khi làm HG7.3.

**D16 · Textbox 1, "C1: one laptop, no paid API runs."**
- **Trả lời:** cả hai điều kiện đã đổi trong Addendum 4: chạy chính trên GPU thuê (Modal, A10G) và thêm nhánh Claude trả phí, mang tính khám phá.
- **Đề xuất:** `C1: one laptop, no paid API runs (both later changed by the fourth addendum: a rented cloud GPU and the exploratory Claude arm; see Preregistration and Deviations).`

**D17 · "DR1 applied twice:"**
- **Trả lời:** ý là ngưỡng bị trượt ở cả hai lần đo, không phải DR1 được quyết định hai lần (DECISIONS D52, D54; Multimedia Appendix 8: "missed its threshold twice"). Lần trượt đầu dẫn đến sửa và lấy mẫu thứ hai. Lần trượt thứ hai dẫn đến quyết định của tác giả chính.
- **Đề xuất:** `Precision fell below the threshold on both samples, so DR1 ended in a decision by the first author:` (giữ phần sau dấu hai chấm).
- **Lưu ý:** Multimedia Appendix 3 §2.4 và Bảng A5.1 cũng ghi "DR1 applied twice". Nên sửa đồng bộ.

## Ghi chú cho tác giả

1. **B1:** câu đầu ("A general framework … perturbations.") vẫn không có trích dẫn riêng. Trích dẫn `[@feng2026gtfeng]` nằm ở cuối câu sau ("In its Medicaid instance…"). Tôi giữ nguyên vị trí theo quy tắc không đụng trích dẫn. Nếu muốn, có thể chuyển trích dẫn lên ngay sau "attribution", như đề xuất gốc của Hiếu.
2. **D11 (ngoài phạm vi câu chữ):** câu định nghĩa conflict atom ghi "at least one foreign value … that can be distinguished from every superseded value and from the decoy". Nhưng `conflict_status()` trả "indistinguishable" khi **bất kỳ** giá trị nước ngoài xung đột nào trùng (trong hai lần dung sai) với giá trị cũ hay mồi, và cả khi mồi chạm tập giá trị Bộ Y tế. Câu chính văn hơi rộng hơn mã. Tôi không sửa vì đó là nội dung khoa học; tác giả nên xem lại.
3. **C3:** Results/Discussion vẫn dùng "smallest effect of interest" (một số chỗ nằm trong ngoặc phụ thuộc kết quả, nên không đụng).
