# Issue #7, mục 4: Đọc soát tiếng Anh phần mới của `manuscript/main.md`

- **Bản được đọc:** `manuscript/main.md` trên `origin/main`, commit `fe5db69` (09/12/2026). **Số dòng dưới đây theo bản này.**
- **Phạm vi đúng như issue #7:** (1) câu GT-FENG ở Introduction (dòng 47); (2) chú thích Figure 1B (dòng 145); (3) Discussion "Reuse for Other National Standards" (dòng 397); (4) Limitations (dòng 399–411).
- **Người phụ trách:** Hiếu (`yuutosolonely`). Bản soát do Claude Code (AI) làm trên máy của Hiếu, theo cùng cách làm của `english_review.md` (issue #4). Hiếu cần đọc lại từng mục, sửa hoặc bỏ những mục không đồng ý, trước khi gửi.
- **Không đụng:** số, ô `{{...}}`, tên giả thuyết và mã (H1–H4, A0–A6, DR…, L1–L6, S1–S3, B.x, (a)–(h)), trích dẫn, nội dung khoa học. Không sửa `main.md`; tác giả chính chọn mục nào áp dụng. Mục nào thêm hoặc dời một trích dẫn hay một ô `{{...}}` đều để mức **Hỏi tác giả**.
- **Đã kiểm bằng script** (cuối tệp): mỗi câu "Gốc" có đúng nguyên văn trong `main.md` ở `fe5db69`; mỗi "Đề xuất" giữ đủ mọi ô `{{...}}` và mọi `[@...]` của câu gốc.
- **Mức:** **Nên sửa** = lỗi ngữ pháp hoặc chỗ người đọc dễ hiểu sai; **Tùy chọn** = dễ đọc hơn; **Hỏi tác giả** = cần người viết xác nhận ý, hoặc có mâu thuẫn nội dung giữa các phần của bài.

## Tóm tắt

| Phần | Số mục | Nổi bật |
| --- | --- | --- |
| G. Câu GT-FENG (Introduction) | 4 | G1: khung GT-FENG được giới thiệu mà chưa có trích dẫn, đến câu sau mới có; G2: "corrects … against" không chuẩn |
| F. Chú thích Figure 1B | 5 | F1: "gives at least 2 years" đọc như "cho ít nhất 2 năm"; F3: chưa rõ ai "recorded" giá trị |
| R. Reuse for Other National Standards | 7 | R3: "which" bám nhầm vế; R5: "grader" trong câu chờ kết quả khác "design" ở Methods |
| L. Limitations | 14 | **3 chỗ mâu thuẫn với phần khác của bài** (L1, L3, L9); L5 và L7 là câu nối dài khó tách |
| X. Toàn bài | 2 | Dấu phẩy trước "and" (serial comma); câu Results khi khóa bằng 0 |

**Nên xử lý trước (theo thứ tự):** L1, L3, G1, L9, R3, L5, L7, F1, F3, G2.

Ba mục mâu thuẫn (L1, L3, L9) không chỉ là câu chữ: một phản biện đọc kỹ sẽ thấy Limitations nói khác Methods hoặc Discussion.

---

## G. Câu GT-FENG ở Introduction (dòng 47)

### G1 · Dòng 47 · Hỏi tác giả (dời trích dẫn)
- **Gốc:** `A general framework for such attribution adds that a wrong value shared by two documented rules cannot be attributed to either from the answer alone`
- **Đề xuất:** `A general framework for such attribution [@feng2026gtfeng] adds that a wrong value shared by two documented rules cannot be attributed to either from the answer alone`
- **Lý do:** khung GT-FENG được giới thiệu và nêu hai ý mà chưa có trích dẫn; `[@feng2026gtfeng]` chỉ xuất hiện ở cuối câu sau ("In its Medicaid instance…"). Người đọc không biết câu này nói về bài nào, nhất là khi câu trước vừa trích `feng2026rightnumber` (cùng tác giả). Có thể giữ trích dẫn ở cuối câu sau, hoặc bỏ nó ở đó nếu thêm vào đây.

### G2 · Dòng 47 · Nên sửa
- **Gốc:** `and corrects rule matches against nearby-value perturbations.`
- **Đề xuất:** `and compares rule matches with the matches expected from nearby-value perturbations.`
- **Lý do:** "correct X against Y" không phải cách dùng chuẩn. Cách nói mới khớp với mô tả ở Methods (dòng 234: "the expected number of foreign-matching answers … was compared with the observed number (excess = observed − expected)").

### G3 · Dòng 47 · Tùy chọn
- **Gốc:** `matched other states' values more often than nearby values did`
- **Đề xuất:** `matched other states' values more often than nearby perturbed values did`
- **Lý do:** "nearby values" đứng một mình chưa rõ là giá trị nhiễu quanh câu trả lời sai; câu trước vừa dùng "nearby-value perturbations".

### G4 · Dòng 47 · Tùy chọn
- **Gốc:** `once the asked state's own records were documented`
- **Đề xuất:** `once the asked state's own records were added to the reference set`
- **Lý do:** "documented" dễ hiểu là bang đó mới ghi lại hồ sơ. Ý ở đây là các hồ sơ đó được đưa vào bộ tham chiếu, cùng ý với câu Feng ở Discussion (dòng 387: "how complete the reference set of the asked jurisdiction is").

## F. Chú thích Figure 1B (dòng 145)

### F1 · Dòng 145 · Nên sửa
- **Gốc:** `gives at least {{anatomy.vn}} years (shaded: the MoH value plus or minus the frozen tolerance of {{anatomy.tol}} year); Decision 1314/QĐ-BYT (2020), which it superseded, gave over {{anatomy.superseded}} years.`
- **Đề xuất:** `gives a minimum age of {{anatomy.vn}} years (shaded: the MoH value plus or minus the frozen tolerance of {{anatomy.tol}} year); Decision 1314/QĐ-BYT (2020), which it superseded, required an age over {{anatomy.superseded}} years.`
- **Lý do:** "gives at least 2 years" đọc như "cho ít nhất 2 năm" (thời gian điều trị), không phải ngưỡng tuổi; "gave over 12 years" cũng vậy. Đề xuất giữ đúng nghĩa "≥" và ">" của hai văn bản. (Đã kiểm `anatomy.tol` = 1 trong `results/numbers.json`, nên "year" số ít là đúng.)

### F2 · Dòng 145 · Tùy chọn (nhất quán)
- **Gốc:** `Decision 162/QĐ-BYT (2024), page {{anatomy.page}}`
- **Đề xuất:** `Decision 162/QĐ-BYT of 2024, page {{anatomy.page}}`
- **Lý do:** Introduction (dòng 43) viết "Decision 1740/QĐ-BYT of 2026"; chú thích viết "(2024)". Chọn một kiểu cho cả bài (nếu đổi thì đổi cả "Decision 1314/QĐ-BYT (2020)").

### F3 · Dòng 145 · Nên sửa
- **Gốc:** `gives dosing without a lower age limit, recorded as {{anatomy.foreign_conflict}}, which makes the atom a conflict atom.`
- **Đề xuất:** `gives dosing without a lower age limit, which the foreign store records as {{anatomy.foreign_conflict}}; this value makes the atom a conflict atom.`
- **Lý do:** "recorded as" thiếu chủ thể; người đọc chú thích (thường đọc tách khỏi bài) không biết ai ghi giá trị đó và vì sao "không có giới hạn tuổi" lại thành một giá trị. "which makes" bám vào cả cụm trước nên cũng mơ hồ.

### F4 · Dòng 145 · Tùy chọn
- **Gốc:** `H1 compares answers that match foreign values with answers that match the decoy.`
- **Đề xuất:** `H1 compares the rate of answers that match a foreign value with the rate of answers that match the decoy.`
- **Lý do:** H1 so hai tỷ lệ (π_f và π_d), không so từng câu trả lời.

### F5 · Dòng 145 · Hỏi tác giả
- **Gốc:** `The US guidance and the first edition of the WHO handbook (both 2020)`
- **Đề xuất (nếu đúng nguồn):** `The US guidance (CDC) and the first edition of the WHO handbook (both 2020)`
- **Lý do:** chú thích hình cần đọc được độc lập; "the US guidance" chưa nói cơ quan nào. **Tôi không kiểm kho giá trị nước ngoài**, nên tác giả cần xác nhận cơ quan ban hành theo bản ghi của mẩu này trước khi thêm.

## R. Discussion, "Reuse for Other National Standards" (dòng 397)

### R1 · Dòng 397 · Nên sửa
- **Gốc:** `which makes it a candidate for ministries and teaching hospitals in other countries whose guidance competes with foreign guidelines.`
- **Đề xuất:** `which makes it a candidate method for ministries and teaching hospitals in other countries whose national guidance differs from foreign guidelines.`
- **Lý do:** "a candidate for ministries" thiếu danh từ (ứng viên cho việc gì). "Competes" là ẩn dụ và có thể bị đọc thành ý đánh giá hướng dẫn nào tốt hơn, điều mà Reference Standard (dòng 121) nói rõ là bài không làm.

### R2 · Dòng 397 · Hỏi tác giả (thêm trích dẫn)
- **Gốc:** `the rule-based grader with its priority order, the local-perturbation baseline, the runners with pinned weights`
- **Đề xuất:** `the rule-based grader with its priority order, our implementation of the local-perturbation baseline [@feng2026gtfeng], the runners with pinned weights`
- **Lý do:** đường cơ sở nhiễu cục bộ là phương pháp của GT-FENG (Methods dòng 234 ghi rõ). Liệt kê nó trong "các phần dùng lại được" của nghiên cứu này mà không ghi nguồn có thể bị đọc là nhận công.

### R3 · Dòng 397 · Nên sửa
- **Gốc:** `What does not transfer is the corpus work: locating official documents, reconstructing supersession chains and checking extracted values, which is the labor-intensive part.`
- **Đề xuất:** `What does not transfer is the corpus work, which is the labor-intensive part: locating official documents, reconstructing supersession chains and checking extracted values.`
- **Lý do:** "which" đứng sau "checking extracted values" nên đọc như chỉ việc kiểm giá trị là tốn công, trong khi ý là cả phần dựng kho.

### R4 · Dòng 397 · Tùy chọn (nhất quán)
- **Gốc:** `used {{runs.cloud_hours|en}} GPU hours on rented cloud hardware for USD {{runs.cloud_usd|en}}, and the exploratory commercial arm cost USD {{api.cost_usd|en}} through a batch interface.`
- **Đề xuất:** `used {{runs.cloud_hours|en}} cloud GPU hours at a cost of USD {{runs.cloud_usd|en}}, and the exploratory commercial arm cost USD {{api.cost_usd|en}} through the provider's batch API.`
- **Lý do:** Results (dòng 280) dùng "cloud GPU hours" và "at a cost of USD"; Methods (dòng 167) gọi đúng tên "Message Batches API". "Batch interface" chung chung hơn.

### R5 · Dòng 397 · Hỏi tác giả (nhất quán với Methods)
- **Gốc:** `keep "the positive control showed that the grader detects foreign values when the models state them" only if posctl.pi_cued supports it.`
- **Đề xuất (câu sẽ giữ lại):** `the positive control showed that the design detects foreign values that the models state when cued`
- **Lý do:** Methods (dòng 234) viết "This shows whether the design detects foreign values that the models know". Đối chứng dương đo việc mô hình có nói giá trị được gợi không (`posctl.pi_cued`), rồi Δ trên các cặp đó; nó không kiểm riêng bộ chấm. Nói "the grader" là đòi hỏi nhiều hơn những gì đối chứng này cho thấy.

### R6 · Dòng 397 · Tùy chọn
- **Gốc:** `and, unlike here, a physician's review of the recommendation atoms.`
- **Đề xuất:** `and, unlike the present study, a physician's review of the recommendation atoms.`
- **Lý do:** "unlike here" là văn nói.

### R7 · Dòng 397 · Tùy chọn
- **Gốc:** `The audit needs no access to model internals beyond answer log-probabilities`
- **Đề xuất:** `The audit needs no access to model internals beyond token log-probabilities, which only RQ3 uses,`
- **Lý do:** người đọc có thể nghĩ mọi phần của phương pháp cần log-xác suất; thực tế chỉ điểm số RQ3 dùng (Methods dòng 238). Nói vậy làm câu "dùng lại được" mạnh hơn, vì các nước chỉ có API không trả log-xác suất vẫn làm được RQ1–RQ2.

## L. Limitations (dòng 399–411)

### L1 · Dòng 405 · Hỏi tác giả (mâu thuẫn với Methods và Authors' Contributions)
- **Gốc:** `The student co-authors, who are not clinicians, check samples only and no foreign value or pairing, although wrong pairs are the larger source of false conflicts in our error bounds;`
- **Đề xuất:** `The student co-authors, who are not physicians, check samples only, including {{cosample.d_n|en}} foreign records of the H1 set, and no other foreign value or pairing, although wrong pairs are the larger source of false conflicts in our error bounds;`
- **Lý do:** Methods (dòng 190) nói hai đồng tác giả kiểm thêm `{{cosample.d_n|en}}` bản ghi nước ngoài của tập H1 đối chiếu tài liệu gốc (khóa này hiện bằng 30 trong `results/numbers.json`); Authors' Contributions (dòng 447) cũng ghi việc này cho cả hai. Câu Limitations hiện nói họ không kiểm giá trị nước ngoài nào, trái với hai chỗ đó. Đề xuất cũng đổi "clinicians" thành "physicians" cho khớp Methods ("students …, not physicians"). Nếu phần kiểm này rơi vào phương án dự phòng Annex A thì sửa theo việc thật sự đã làm.

### L2 · Dòng 405 · Nên sửa
- **Gốc:** `and it showed real weaknesses:`
- **Đề xuất:** `and it revealed real weaknesses in the data:`
- **Lý do:** chủ ngữ "it" là lượt kiểm, nên "it showed weaknesses" đọc như chính lượt kiểm yếu. Ý câu là lượt kiểm phát hiện điểm yếu của dữ liệu (độ chính xác trích xuất, cặp đối chiếu, κ dân số).

### L3 · Dòng 407 · Hỏi tác giả (mâu thuẫn với Discussion và Methods)
- **Gốc:** `only H2 and H1 with borrowed decoys (sensitivity analysis g), whose decoys are documented values, bear on whether the excess is specific to foreign systems.`
- **Đề xuất:** `only H2, H1 with borrowed decoys (sensitivity analysis g; borrowed decoys are documented values) and, in part, the positive control bear on whether the excess is specific to foreign systems.`
- **Lý do:** (1) Discussion (dòng 387) viết rằng chính hạn chế này (mồi không tách được nguồn nước ngoài với giá trị quen thuộc) được "the positive control addresses in part"; Methods (dòng 234) cũng nêu mục đích đó. Limitations nói "only H2 and H1 with borrowed decoys" nên mâu thuẫn. (2) "whose decoys" bám cả vào H2, mà H2 không có mồi vay. Nếu tác giả cho rằng đối chứng dương không trả lời câu hỏi này thì nên sửa câu ở Discussion thay vì ở đây.

### L4 · Dòng 407 · Tùy chọn
- **Gốc:** `H1 therefore shows an excess of guideline-documented over matched undocumented values.`
- **Đề xuất:** `H1 therefore shows an excess of matches to guideline-documented values over matches to undocumented values at a matched distance.`
- **Lý do:** câu gốc nén quá: "excess of … values" (đáng ra là của các lần khớp), và "matched" đứng trước "undocumented" dễ hiểu là "đã khớp", trong khi ý là "đặt ở khoảng cách tương ứng".

### L5 · Dòng 405 · Nên sửa
- **Gốc:** `No physician took part: no physician checked the atoms, counterparts, decoys, questions or grades, the clinical variables planned in the protocol were not collected, and statements about clinical context come from the AI audit or from code surrogates, so some recorded conflicts may be clinically immaterial.`
- **Đề xuất:** `No physician took part: no physician checked the atoms, counterparts, decoys, questions or grades; the clinical variables planned in the protocol were not collected; and statements about clinical context come from the AI audit or from code surrogates, so some recorded conflicts may be clinically immaterial.`
- **Lý do:** sau dấu hai chấm có ba mệnh đề nối bằng dấu phẩy, mà mệnh đề đầu đã chứa danh sách có dấu phẩy, nên "questions or grades, the clinical variables …" đọc như danh sách còn tiếp. Dấu chấm phẩy tách đúng ba ý.

### L6 · Dòng 405 · Hỏi tác giả (kiểm mẫu số ở bài gốc)
- **Gốc:** `LLMs asked to find discrepancies between two guideline systems have hallucinated about a quarter to nearly a third of them [@yang2026nccnesmo].`
- **Đề xuất (nếu bài gốc tính trên các khác biệt mô hình báo ra):** `when LLMs were asked to find discrepancies between two guideline systems, a quarter to nearly a third of the discrepancies they reported were hallucinated [@yang2026nccnesmo].`
- **Lý do:** "them" mơ hồ: là các khác biệt thật hay các khác biệt mô hình báo ra? Hai cách hiểu cho tỷ lệ khác nhau. **Tôi chưa đọc bài gốc**, nên tác giả cần kiểm mẫu số trong `yang2026nccnesmo` trước khi chọn cách viết.

### L7 · Dòng 409 · Nên sửa
- **Gốc:** `biasing Δ toward H1 [@feng2026rightnumber], one of the two biases for which the symmetric strict-L4 and errata analyses enter the reporting rule.`
- **Đề xuất:** `biasing Δ toward H1 [@feng2026rightnumber]. This is one of the two biases for which the symmetric strict L4 and errata analyses enter the reporting rule.`
- **Lý do:** cụm đồng vị "one of the two biases…" treo sau trích dẫn, ở cuối một câu đã dài. Ngoài ra "strict-L4" có gạch nối, còn Textbox 3, Table 4 và dòng 212 đều viết "symmetric strict L4".

### L8 · Dòng 409 · Tùy chọn
- **Gốc:** `so a match to it is also labeled foreign.`
- **Đề xuất:** `so an answer that matches such a value is also labeled a foreign match (L4).`
- **Lý do:** "a match to it" (khớp với hướng dẫn của hội chuyên ngành) chưa nói rõ ai khớp với cái gì; nêu nhãn L4 cho rõ hệ quả.

### L9 · Dòng 401 · Hỏi tác giả (mâu thuẫn nhẹ với Methods)
- **Gốc:** `A1 is a controlled probe with one prompt wording per language, and A6 and RQ4 were not run.`
- **Đề xuất:** `A1 is a controlled probe with one prompt wording per language, and A4–A6 and RQ4 were not run.`
- **Lý do:** Methods (dòng 159) và Textbox 1 nói A4, A5, A6 đều bị DR6 cắt. Chỉ nêu A6 khiến người đọc tưởng A4–A5 có chạy. Nếu tác giả cố ý chỉ nêu A6 (vì tình huống bệnh viện gần thực tế nhất) thì nên nói lý do đó.

### L10 · Dòng 403 · Tùy chọn
- **Gốc:** `not commercial, frontier or larger models or the chatbots that students use.`
- **Đề xuất:** `not commercial, frontier or larger models, nor the chatbots that students use.`
- **Lý do:** hai chữ "or" liên tiếp trong cùng danh sách khiến người đọc không rõ ranh giới các mục.

### L11 · Dòng 403 · Tùy chọn
- **Gốc:** `as LLM judges have been shown to favor models of their own developer [@yue2026taughtalike].`
- **Đề xuất:** `analogous to the preference of LLM judges for models of their own developer [@yue2026taughtalike].`
- **Lý do:** bằng chứng trích dẫn là về mô hình làm giám khảo; ở đây Claude viết câu hỏi và nhãn tham chiếu, không trực tiếp chấm. "Analogous to" nói đúng mức của phép so sánh.

### L12 · Dòng 403, 405 · Hỏi tác giả (thì động từ)
- **Gốc (ví dụ):** `The Claude arm uses single samples at default decoding`; `check samples only`
- **Đề xuất:** khi nộp, chuyển sang thì quá khứ cho việc đã làm (`used`, `checked`), giữ hiện tại cho sự thật chung.
- **Lý do:** Limitations đang trộn "relied", "showed" (quá khứ) với "uses", "check" (hiện tại). Bản hiện tại viết trước khi chạy nên thì hiện tại có lý; chỉ cần thống nhất khi có kết quả.

### L13 · Dòng 409 · Hỏi tác giả (thêm số)
- **Gốc:** `English retrieval recall was low, model cutoffs are upper bounds,`
- **Đề xuất:** `English retrieval recall was low ({{rag.recall5_en|en}} at the top {{=5}}), the training-data cutoffs used are upper bounds,`
- **Lý do:** "low" không có số; Results (dòng 327) đã có khóa `rag.recall5_en`. "Model cutoffs" khớp hơn với Methods (dòng 155) khi viết "training-data cutoffs". Nếu thêm ô số thì tác giả quyết.

### L14 · Dòng 411 · Ghi chú (không cần sửa)
- **Gốc:** `Finally, the questions are templated and no person read them;`
- **Nhận xét:** lúc đầu tôi tưởng câu này mâu thuẫn với Results (dòng 260: `{{questions.n_translation_edited|en}} English questions were edited by hand`). Đã kiểm: khóa này bằng 0 trong `results/numbers.json`, nên không mâu thuẫn. Tuy vậy, khi render ra thì câu Results sẽ đọc là "0 English questions were edited by hand"; xem X2.

## X. Toàn bài

### X1 · Toàn bài · Hỏi tác giả (quy cách JMIR)
- Bài không dùng dấu phẩy trước "and" cuối danh sách (serial comma), ví dụ "the atom schema …, the decoy rule, … and the registry". Nhiều tạp chí y khoa theo AMA Manual of Style, vốn dùng serial comma. **Tôi chưa kiểm hướng dẫn tác giả của JMIR Medical Informatics**; tác giả nên kiểm trước khi nộp. Nếu cần thì sửa đồng loạt một lần, vì danh sách dài ở dòng 397 và 405 dễ đọc nhầm khi thiếu dấu phẩy này.

### X2 · Dòng 260 (ngoài phạm vi, chỉ báo) · Tùy chọn
- **Gốc:** `and {{questions.n_translation_edited|en}} English questions were edited by hand (Figure 1A).`
- **Nhận xét:** khóa đang bằng 0, nên câu sẽ thành "0 English questions were edited by hand". Khi viết bản cuối nên đổi thành "no English question was edited by hand". Việc này là quyết định của tác giả, vì câu nằm trong khung Results sinh từ registry.

---

## Kiểm bằng script

Đã chạy với `main.md` ở commit `fe5db69`:
1. Mỗi chuỗi **Gốc** có trong `main.md` (khớp nguyên văn). L12 là ví dụ ngắn, X1 là nhận xét chung, nên không kiểm hai mục này.
2. Mỗi **Đề xuất** chứa đủ mọi ô `{{...}}` và mọi `[@...]` có trong **Gốc** tương ứng. Các mục thêm ô hoặc trích dẫn mới (G1, R2, L1, L13) đều để mức "Hỏi tác giả".

Kết quả chạy ghi ở cuối tệp này, mục "Kết quả kiểm".

## Kết quả kiểm

Chạy ngày 09/12/2026 trên `git show fe5db69:manuscript/main.md`:

- 30 mục có câu **Gốc**: 30/30 khớp nguyên văn với `main.md`.
- 28 mục có **Đề xuất** dạng câu: 28/28 giữ đủ mọi ô `{{...}}` và mọi `[@...]` của câu gốc.
- Không kiểm: L12 (ví dụ ngắn), X1 (nhận xét chung), L14 và X2 (chỉ nhận xét, không đề xuất câu).
