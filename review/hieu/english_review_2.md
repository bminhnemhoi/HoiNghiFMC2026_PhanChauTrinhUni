# Issue #7, mục 4: Đọc soát tiếng Anh phần mới của `manuscript/main.md`

- **Bản được đọc:** `manuscript/main.md` trên `origin/main`, commit `228fe4f` (đọc lại ngày 10/12/2026). Lượt đầu (09/12/2026) đọc ở `fe5db69`; **số dòng dưới đây theo bản `228fe4f`.** Xem mục "Cập nhật ngày 10/12/2026" ngay dưới phần đầu.
- **Phạm vi đúng như issue #7:** (1) câu GT-FENG ở Introduction (dòng 47); (2) chú thích Figure 1, panel B (dòng 83; Figure 1A và 1B đã gộp thành một hình hai panel ở `0ab7072`); (3) Discussion "Reuse for Other National Standards" (dòng 401); (4) Limitations (dòng 403–415).
- **Người phụ trách:** Hiếu (`yuutosolonely`). Bản soát do Claude Code (AI) làm trên máy của Hiếu, theo cùng cách làm của `english_review.md` (issue #4). Hiếu cần đọc lại từng mục, sửa hoặc bỏ những mục không đồng ý, trước khi gửi.
- **Không đụng:** số, ô `{{...}}`, tên giả thuyết và mã (H1–H4, A0–A6, DR…, L1–L6, S1–S3, B.x, (a)–(h)), trích dẫn, nội dung khoa học. Không sửa `main.md`; tác giả chính chọn mục nào áp dụng. Mục nào thêm hoặc dời một trích dẫn hay một ô `{{...}}` đều để mức **Hỏi tác giả**.
- **Đã kiểm bằng script** (cuối tệp): mỗi câu "Gốc" có đúng nguyên văn trong `main.md` ở `228fe4f`; mỗi "Đề xuất" giữ đủ mọi ô `{{...}}` và mọi `[@...]` của câu gốc.
- **Mức:** **Nên sửa** = lỗi ngữ pháp hoặc chỗ người đọc dễ hiểu sai; **Tùy chọn** = dễ đọc hơn; **Hỏi tác giả** = cần người viết xác nhận ý, hoặc có mâu thuẫn nội dung giữa các phần của bài.

## Cập nhật ngày 10/12/2026 (sau khi `main` thay đổi)

Sau lượt đầu (09/12), tác giả chính đưa vào `main` các commit `a28a517`, `0ab7072` và `3e1362e` (cùng ngày 10/12). Bản này đối chiếu lại từng mục với `main.md` ở `228fe4f`:

| Thay đổi trong `main.md` | Ảnh hưởng tới bản soát |
| --- | --- |
| Số dòng lệch 0–8 dòng ở hầu hết mục (Methods cắt khoảng 490 từ, `3e1362e`) | Đã cập nhật mọi số dòng, kể cả các số trong phần "Lý do". |
| Figure 1A và 1B gộp thành **một Figure 1 hai panel** (dòng 83, `0ab7072`) | Mục F nay soát panel B của hình gộp; thêm F6 cho câu mới của panel A. |
| Chú thích có thêm trích dẫn `[@moh2024tb]` và `[@moh2020tb]` (`3e1362e`) | F1 và F2: câu **Gốc** có thêm trích dẫn; **Đề xuất** giữ nguyên chúng. |
| G2: tác giả đã thêm "it" (`and it corrects …`, `a28a517`) | G2 hạ xuống **Tùy chọn**; câu Gốc và Đề xuất cập nhật. |
| L1: Limitations nay ghi đồng tác giả kiểm "a sample of foreign records of the H1 set" (`3e1362e`) | **L1 đã được sửa**; chỉ còn hai điểm nhỏ (Tùy chọn). |
| Methods dòng 238 viết lại câu đối chứng dương và câu GT-FENG (`3e1362e`) | Cập nhật phần trích dẫn trong lý do của G2, R2, R5 và L3. |
| Không đổi: câu Gốc của G1, G3–G4, F3–F5, R1–R7, L2–L11, L13–L14 và X2 | Chỉ đổi số dòng. **L3 và L9 vẫn còn mâu thuẫn** (đã kiểm lại trên `228fe4f`). |

Hai mâu thuẫn L3 và L9 và bốn mục G1, R3, L5, L7 được rà lại trên bản `c9e3554`, còn nguyên ở `main` tại `6501b3b`.

## Tóm tắt

| Phần | Số mục | Nổi bật |
| --- | --- | --- |
| G. Câu GT-FENG (Introduction) | 4 | G1: khung GT-FENG được giới thiệu mà chưa có trích dẫn, đến câu sau mới có; G2: "corrects … against" còn thiếu đối tượng (tùy chọn) |
| F. Chú thích Figure 1 (panel B; thêm panel A) | 6 | F1: "gives at least 2 years" đọc như "cho ít nhất 2 năm"; F3: chưa rõ ai "recorded" giá trị |
| R. Reuse for Other National Standards | 7 | R3: "which" bám nhầm vế; R5: "grader" trong câu chờ kết quả khác "design" ở Methods |
| L. Limitations | 14 | **2 chỗ còn mâu thuẫn với phần khác của bài** (L3, L9); L1 đã được tác giả sửa; L5 và L7 là câu nối dài khó tách |
| X. Toàn bài | 2 | Dấu phẩy trước "and" (serial comma); câu Results khi khóa bằng 0 |

**Nên xử lý trước (theo thứ tự):** L3, L9, G1, R3, L5, L7, F1, F3, F6, G2.

Hai mục mâu thuẫn còn lại (L3, L9) không chỉ là câu chữ: một phản biện đọc kỹ sẽ thấy Limitations nói khác Discussion hoặc Methods. (Mục thứ ba, L1, đã được tác giả sửa ở `3e1362e`.)

---

## G. Câu GT-FENG ở Introduction (dòng 47)

### G1 · Dòng 47 · Hỏi tác giả (dời trích dẫn)
- **Gốc:** `A general framework for such attribution adds that a wrong value shared by two documented rules cannot be attributed to either from the answer alone`
- **Đề xuất:** `A general framework for such attribution [@feng2026gtfeng] adds that a wrong value shared by two documented rules cannot be attributed to either from the answer alone`
- **Lý do:** khung GT-FENG được giới thiệu và nêu hai ý mà chưa có trích dẫn; `[@feng2026gtfeng]` chỉ xuất hiện ở cuối câu sau ("In its Medicaid instance…"). Người đọc không biết câu này nói về bài nào, nhất là khi câu trước vừa trích `feng2026rightnumber` (cùng tác giả). Đặt trích dẫn ở chỗ giới thiệu khung. Nếu dời trích dẫn, có thể bỏ lần lặp ở cuối câu ví dụ liền sau.

### G2 · Dòng 47 · Tùy chọn
- **Gốc:** `and it corrects rule matches against nearby-value perturbations.`
- **Đề xuất:** `and compares rule matches with the matches expected from nearby-value perturbations.`
- **Lý do:** tác giả đã thêm "it" ở `a28a517` (bản `fe5db69` là "and corrects …"), nên câu đã đúng ngữ pháp; nhưng "corrects X against Y" vẫn chưa nói điều gì được hiệu chỉnh. Cách nói đề xuất khớp mô tả ở Methods (dòng 238: the observed number of foreign-matching wrong single-valued numeric answers "with the number expected if each answer were replaced by nearby values", "excess = observed − expected"). Hạ từ "Nên sửa" xuống "Tùy chọn".

### G3 · Dòng 47 · Tùy chọn
- **Gốc:** `matched other states' values more often than nearby values did`
- **Đề xuất:** `matched other states' values more often than nearby perturbed values did`
- **Lý do:** "nearby values" đứng một mình chưa rõ là giá trị nhiễu quanh câu trả lời sai; câu trước vừa dùng "nearby-value perturbations".

### G4 · Dòng 47 · Tùy chọn
- **Gốc:** `once the asked state's own records were documented`
- **Đề xuất:** `once the asked state's own records were added to the reference set`
- **Lý do:** "documented" dễ hiểu là bang đó mới ghi lại hồ sơ. Ý ở đây là các hồ sơ đó được đưa vào bộ tham chiếu, cùng ý với câu Feng ở Discussion (dòng 391: "how complete the reference set of the asked jurisdiction is").

## F. Chú thích Figure 1: panel B (dòng 83) và panel A (F6)

### F1 · Dòng 83 · Nên sửa
- **Gốc:** `gives at least {{anatomy.vn}} years (shaded: the MoH value plus or minus the frozen tolerance of {{anatomy.tol}} year); Decision 1314/QĐ-BYT (2020) [@moh2020tb], which it superseded, gave over {{anatomy.superseded}} years.`
- **Đề xuất:** `gives a minimum age of {{anatomy.vn}} years (shaded: the MoH value plus or minus the frozen tolerance of {{anatomy.tol}} year); Decision 1314/QĐ-BYT (2020) [@moh2020tb], which it superseded, required an age over {{anatomy.superseded}} years.`
- **Lý do:** "gives at least 2 years" đọc như "cho ít nhất 2 năm" (thời gian điều trị), không phải ngưỡng tuổi; "gave over 12 years" cũng vậy. Đề xuất giữ đúng nghĩa "≥" và ">" của hai văn bản. (Đã kiểm `anatomy.tol` = 1 trong `results/numbers.json` ở `228fe4f`, nên "year" số ít là đúng. Câu Gốc ở `fe5db69` chưa có `[@moh2020tb]`; `3e1362e` thêm trích dẫn và đề xuất giữ nó.)

### F2 · Dòng 83 · Tùy chọn (nhất quán)
- **Gốc:** `Decision 162/QĐ-BYT (2024) [@moh2024tb], page {{anatomy.page}}`
- **Đề xuất:** `Decision 162/QĐ-BYT of 2024 [@moh2024tb], page {{anatomy.page}}`
- **Lý do:** Introduction (dòng 43) viết "Decision 1740/QĐ-BYT of 2026"; chú thích viết "(2024)". Chọn một kiểu cho cả bài (nếu đổi thì đổi cả "Decision 1314/QĐ-BYT (2020) [@moh2020tb]").

### F3 · Dòng 83 · Nên sửa
- **Gốc:** `gives dosing without a lower age limit, recorded as {{anatomy.foreign_conflict}}, which makes the atom a conflict atom.`
- **Đề xuất:** `gives dosing without a lower age limit, which the foreign store records as {{anatomy.foreign_conflict}}; this value makes the atom a conflict atom.`
- **Lý do:** "recorded as" thiếu chủ thể; người đọc chú thích (thường đọc tách khỏi bài) không biết ai ghi giá trị đó và vì sao "không có giới hạn tuổi" lại thành một giá trị. "which makes" bám vào cả cụm trước nên cũng mơ hồ.

### F4 · Dòng 83 · Tùy chọn
- **Gốc:** `H1 compares answers that match foreign values with answers that match the decoy.`
- **Đề xuất:** `H1 compares the rate of answers that match a foreign value with the rate of answers that match the decoy.`
- **Lý do:** H1 so hai tỷ lệ (π_f và π_d), không so từng câu trả lời.

### F5 · Dòng 83 · Hỏi tác giả
- **Gốc:** `The US guidance and the first edition of the WHO handbook (both 2020)`
- **Đề xuất (nếu đúng nguồn):** `The US guidance (CDC) and the first edition of the WHO handbook (both 2020)`
- **Lý do:** chú thích hình cần đọc được độc lập; "the US guidance" chưa nói cơ quan nào. **Tôi không kiểm kho giá trị nước ngoài**, nên tác giả cần xác nhận cơ quan ban hành theo bản ghi của mẩu này trước khi thêm.

### F6 · Dòng 83 (panel A, câu mới từ `0ab7072`) · Hỏi tác giả
- **Gốc:** `model runs under A0–A3 (three open models, and the exploratory commercial arm), rule-based grading`
- **Đề xuất (nếu nhánh thương mại cũng chạy A0–A3):** `model runs under A0–A3 (three open models and the exploratory commercial arm), rule-based grading`
- **Lý do:** (1) hai mục trong ngoặc thì không cần dấu phẩy trước "and". (2) **Cần tác giả xác nhận ý:** Methods (dòng 171) nói nhánh Claude trả lời "the same frozen prompts … without A2 samples", nên chưa rõ nhánh này có chạy điều kiện A2 hay không. Nếu không, ngoặc nên viết dạng "(three open models; the exploratory commercial arm without A2 samples)". Tôi không mở đầu ra hay kế hoạch chạy, nên không tự quyết.

## R. Discussion, "Reuse for Other National Standards" (dòng 401)

### R1 · Dòng 401 · Nên sửa
- **Gốc:** `which makes it a candidate for ministries and teaching hospitals in other countries whose guidance competes with foreign guidelines.`
- **Đề xuất:** `which makes it a candidate method for ministries and teaching hospitals in other countries whose national guidance differs from foreign guidelines.`
- **Lý do:** "a candidate for ministries" thiếu danh từ (ứng viên cho việc gì). "Competes" là ẩn dụ và có thể bị đọc thành ý đánh giá hướng dẫn nào tốt hơn, điều mà Reference Standard (dòng 129) nói rõ là bài không làm.

### R2 · Dòng 401 · Hỏi tác giả (thêm trích dẫn)
- **Gốc:** `the rule-based grader with its priority order, the local-perturbation baseline, the runners with pinned weights`
- **Đề xuất:** `the rule-based grader with its priority order, our implementation of the local-perturbation baseline [@feng2026gtfeng], the runners with pinned weights`
- **Lý do:** đường cơ sở nhiễu cục bộ là phương pháp của GT-FENG (Methods dòng 238 ghi rõ). Liệt kê nó trong "các phần dùng lại được" của nghiên cứu này mà không ghi nguồn có thể bị đọc là nhận công.

### R3 · Dòng 401 · Nên sửa
- **Gốc:** `What does not transfer is the corpus work: locating official documents, reconstructing supersession chains and checking extracted values, which is the labor-intensive part.`
- **Đề xuất:** `Each new setting requires the labor-intensive work of locating official documents, reconstructing supersession chains and checking extracted values.`
- **Lý do:** "which" đứng sau "checking extracted values" nên đọc như chỉ việc kiểm giá trị là tốn công, trong khi ý là cả phần dựng kho.

### R4 · Dòng 401 · Tùy chọn (nhất quán)
- **Gốc:** `used {{runs.cloud_hours|en}} GPU hours on rented cloud hardware for USD {{runs.cloud_usd|en}}, and the exploratory commercial arm cost USD {{api.cost_usd|en}} through a batch interface.`
- **Đề xuất:** `used {{runs.cloud_hours|en}} cloud GPU hours at a cost of USD {{runs.cloud_usd|en}}, and the exploratory commercial arm cost USD {{api.cost_usd|en}} through the provider's batch API.`
- **Lý do:** Results (dòng 280) dùng "cloud GPU hours" và "at a cost of USD"; Methods (dòng 171) gọi đúng tên "Message Batches API". "Batch interface" chung chung hơn.

### R5 · Dòng 401 · Hỏi tác giả (nhất quán với Methods)
- **Gốc:** `keep "the positive control showed that the grader detects foreign values when the models state them" only if posctl.pi_cued supports it.`
- **Đề xuất (câu sẽ giữ lại):** `the positive control showed that the design detects foreign values that the models state when cued`
- **Lý do:** Methods (dòng 238) viết rằng tỷ lệ mô hình nói giá trị được gợi, cùng Δ trên các cặp đó, "show whether the design detects foreign values that the models know" (ở `fe5db69` câu là "This shows whether …"; `3e1362e` viết lại nhưng ý không đổi). Đối chứng dương đo việc mô hình có nói giá trị được gợi không (`posctl.pi_cued`), rồi Δ trên các cặp đó; nó không kiểm riêng bộ chấm. Nói "the grader" là đòi hỏi nhiều hơn những gì đối chứng này cho thấy.

### R6 · Dòng 401 · Tùy chọn
- **Gốc:** `and, unlike here, a physician's review of the recommendation atoms.`
- **Đề xuất:** `and, unlike the present study, a physician's review of the recommendation atoms.`
- **Lý do:** "unlike here" là văn nói.

### R7 · Dòng 401 · Tùy chọn
- **Gốc:** `The audit needs no access to model internals beyond answer log-probabilities`
- **Đề xuất:** `The audit needs no access to model internals beyond token log-probabilities, which only RQ3 uses,`
- **Lý do:** người đọc có thể nghĩ mọi phần của phương pháp cần log-xác suất; thực tế chỉ điểm số RQ3 dùng (Methods dòng 242). Nói vậy làm câu "dùng lại được" mạnh hơn, vì các nước chỉ có API không trả log-xác suất vẫn làm được RQ1–RQ2.

## L. Limitations (dòng 403–415)

### L1 · Dòng 409 · Đã sửa ở `3e1362e` (còn hai điểm nhỏ) · Tùy chọn
- **Trạng thái:** mâu thuẫn ở lượt đầu (Limitations nói đồng tác giả "check … no foreign value or pairing", trái với Methods, dòng 194, về `{{cosample.d_n|en}}` bản ghi nước ngoài của tập H1) **đã được tác giả sửa**. Không cần làm gì thêm cho điểm đó.
- **Gốc (bản hiện tại):** `The student co-authors, who are not clinicians, check samples only, including a sample of foreign records of the H1 set; every other foreign value and pairing is checked by AI only,`
- **Đề xuất:** `The student co-authors, who are not physicians, check samples only, among them a sample of foreign records of the H1 set; every other foreign value and pairing is checked by AI only,`
- **Lý do:** (1) "check samples only, including a sample" lặp "sample". (2) Methods (dòng 194) viết "students of medicine and of odonto-stomatology, not physicians", còn Limitations viết "not clinicians"; nên dùng một từ.

### L2 · Dòng 409 · Nên sửa
- **Gốc:** `and it showed real weaknesses:`
- **Đề xuất:** `and it revealed real weaknesses in the data:`
- **Lý do:** chủ ngữ "it" là lượt kiểm, nên "it showed weaknesses" đọc như chính lượt kiểm yếu. Ý câu là lượt kiểm phát hiện điểm yếu của dữ liệu (độ chính xác trích xuất, cặp đối chiếu, κ dân số).

### L3 · Dòng 411 · Hỏi tác giả (mâu thuẫn với Discussion và Methods)
- **Gốc:** `only H2 and H1 with borrowed decoys (sensitivity analysis g), whose decoys are documented values, bear on whether the excess is specific to foreign systems.`
- **Đề xuất:** `H2 and the borrowed-decoy analysis (sensitivity analysis g) probe specificity to foreign systems. The positive control tests whether explicitly naming a foreign guideline elicits its recorded value.`
- **Lý do:** Methods dòng 238 dùng đối chứng dương để xét mô hình có nêu được giá trị khi gọi tên chuẩn. Discussion dòng 391 nói đối chứng chỉ giải quyết một phần giới hạn. Tách hai câu làm rõ vai trò của từng phép kiểm; khi thay đoạn này, đổi dấu chấm phẩy đứng trước đoạn Gốc thành dấu chấm.

### L4 · Dòng 411 · Tùy chọn
- **Gốc:** `H1 therefore shows an excess of guideline-documented over matched undocumented values.`
- **Đề xuất:** `H1 therefore shows an excess of matches to guideline-documented values over matches to undocumented values at a matched distance.`
- **Lý do:** câu gốc nén quá: "excess of … values" (đáng ra là của các lần khớp), và "matched" đứng trước "undocumented" dễ hiểu là "đã khớp", trong khi ý là "đặt ở khoảng cách tương ứng".

### L5 · Dòng 409 · Nên sửa
- **Gốc:** `No physician took part: no physician checked the atoms, counterparts, decoys, questions or grades, the clinical variables planned in the protocol were not collected, and statements about clinical context come from the AI audit or from code surrogates, so some recorded conflicts may be clinically immaterial.`
- **Đề xuất:** `No physician reviewed the atoms, counterparts, decoys, questions or grades. The study did not collect the clinical variables specified in the protocol. Statements about clinical context rely on the AI audit or code surrogates, so some recorded conflicts may be clinically immaterial.`
- **Lý do:** Tách ba ý về phạm vi bác sĩ tham gia, biến lâm sàng và nguồn đánh giá ngữ cảnh. Giữ nguyên hệ quả về các xung đột có thể ít ý nghĩa lâm sàng.

### L6 · Dòng 409 · Hỏi tác giả (kiểm mẫu số ở bài gốc)
- **Gốc:** `LLMs asked to find discrepancies between two guideline systems have hallucinated about a quarter to nearly a third of them [@yang2026nccnesmo].`
- **Đề xuất (nếu bài gốc tính trên các khác biệt mô hình báo ra):** `when LLMs were asked to find discrepancies between two guideline systems, a quarter to nearly a third of the discrepancies they reported were hallucinated [@yang2026nccnesmo].`
- **Lý do:** "them" mơ hồ: là các khác biệt thật hay các khác biệt mô hình báo ra? Hai cách hiểu cho tỷ lệ khác nhau. **Tôi chưa đọc bài gốc**, nên tác giả cần kiểm mẫu số trong `yang2026nccnesmo` trước khi chọn cách viết.

### L7 · Dòng 413 · Nên sửa
- **Gốc:** `biasing Δ toward H1 [@feng2026rightnumber], one of the two biases for which the symmetric strict-L4 and errata analyses enter the reporting rule.`
- **Đề xuất:** `biasing Δ toward support for H1 [@feng2026rightnumber]. This bias is one of two covered by the reporting rule that incorporates the symmetric strict L4 and errata analyses.`
- **Lý do:** cụm đồng vị "one of the two biases…" treo sau trích dẫn, ở cuối một câu đã dài. Ngoài ra "strict-L4" có gạch nối, còn Textbox 3, Table 4 và dòng 216 đều viết "symmetric strict L4".

### L8 · Dòng 413 · Tùy chọn
- **Gốc:** `so a match to it is also labeled foreign.`
- **Đề xuất:** `so an answer that matches such a value is also labeled a foreign match (L4).`
- **Lý do:** "a match to it" (khớp với hướng dẫn của hội chuyên ngành) chưa nói rõ ai khớp với cái gì; nêu nhãn L4 cho rõ hệ quả.

### L9 · Dòng 405 · Hỏi tác giả (mâu thuẫn nhẹ với Methods)
- **Gốc:** `A1 is a controlled probe with one prompt wording per language, and A6 and RQ4 were not run.`
- **Đề xuất:** `A1 is a controlled probe with one fixed prompt wording per language. Conditions A4–A6 were not run, and exploratory RQ4 was not evaluated.`
- **Lý do:** Methods (dòng 163), chú thích Figure 1 (dòng 83), Textbox 1 (dòng 88), danh sách điểm sai khác so với đăng ký (dòng 250) và danh mục viết tắt (dòng 455) đều nói A4, A5 và A6 bị DR6 cắt. Đã kiểm lại ở `228fe4f`: mâu thuẫn còn nguyên. Chỉ nêu A6 khiến người đọc tưởng A4–A5 có chạy. Nếu tác giả cố ý chỉ nêu A6 (vì tình huống bệnh viện gần thực tế nhất) thì nên nói lý do đó.

### L10 · Dòng 407 · Tùy chọn
- **Gốc:** `not commercial, frontier or larger models or the chatbots that students use.`
- **Đề xuất:** `not commercial, frontier or larger models, nor the chatbots that students use.`
- **Lý do:** hai chữ "or" liên tiếp trong cùng danh sách khiến người đọc không rõ ranh giới các mục.

### L11 · Dòng 407 · Tùy chọn
- **Gốc:** `as LLM judges have been shown to favor models of their own developer [@yue2026taughtalike].`
- **Đề xuất:** `analogous to the preference of LLM judges for models of their own developer [@yue2026taughtalike].`
- **Lý do:** bằng chứng trích dẫn là về mô hình làm giám khảo; ở đây Claude viết câu hỏi và nhãn tham chiếu, không trực tiếp chấm. "Analogous to" nói đúng mức của phép so sánh.

### L12 · Dòng 407, 409 · Hỏi tác giả (thì động từ)
- **Gốc (ví dụ):** `The Claude arm uses single samples at default decoding`; `check samples only`
- **Đề xuất:** khi nộp, chuyển sang thì quá khứ cho việc đã làm (`used`, `checked`), giữ hiện tại cho sự thật chung.
- **Lý do:** Limitations đang trộn "relied", "showed" (quá khứ) với "uses", "check" (hiện tại). Bản hiện tại viết trước khi chạy nên thì hiện tại có lý; chỉ cần thống nhất khi có kết quả.

### L13 · Dòng 413 · Hỏi tác giả (thêm số)
- **Gốc:** `English retrieval recall was low, model cutoffs are upper bounds,`
- **Đề xuất:** `English retrieval recall was low ({{rag.recall5_en|en}} at the top {{=5}}), the training-data cutoffs used are upper bounds,`
- **Lý do:** "low" không có số; Results (dòng 327) đã có khóa `rag.recall5_en`. "Model cutoffs" khớp hơn với Methods (dòng 159) khi viết "training-data cutoffs". Nếu thêm ô số thì tác giả quyết.

### L14 · Dòng 415 · Ghi chú (không cần sửa)
- **Gốc:** `Finally, the questions are templated and no person read them;`
- **Nhận xét:** lúc đầu tôi tưởng câu này mâu thuẫn với Results (dòng 264: `{{questions.n_translation_edited|en}} English questions were edited by hand`). Đã kiểm: khóa này bằng 0 trong `results/numbers.json`, nên không mâu thuẫn. Tuy vậy, khi render ra thì câu Results sẽ đọc là "0 English questions were edited by hand"; xem X2.

## X. Toàn bài

### X1 · Toàn bài · Hỏi tác giả (quy cách JMIR)
- Bài không dùng dấu phẩy trước "and" cuối danh sách (serial comma), ví dụ "the atom schema …, the decoy rule, … and the registry". Nhiều tạp chí y khoa theo AMA Manual of Style, vốn dùng serial comma. **Tôi chưa kiểm hướng dẫn tác giả của JMIR Medical Informatics**; tác giả nên kiểm trước khi nộp. Nếu cần thì sửa đồng loạt một lần, vì danh sách dài ở dòng 401 và 409 dễ đọc nhầm khi thiếu dấu phẩy này.

### X2 · Dòng 264 (ngoài phạm vi, chỉ báo) · Tùy chọn
- **Gốc:** `and {{questions.n_translation_edited|en}} English questions were edited by hand (Figure 1A).`
- **Nhận xét:** khóa đang bằng 0, nên câu sẽ thành "0 English questions were edited by hand". Khi viết bản cuối nên đổi thành "no English question was edited by hand". Việc này là quyết định của tác giả, vì câu nằm trong khung Results sinh từ registry.

---

## Kiểm bằng script

Chạy lại ngày 10/12/2026 với `git show origin/main:manuscript/main.md` (commit `228fe4f`):
1. Mỗi chuỗi **Gốc** có trong `main.md` (khớp nguyên văn). X1 là nhận xét chung nên không kiểm; ở L12 chỉ kiểm ví dụ đầu.
2. Mỗi **Đề xuất** dạng câu chứa đủ mọi ô `{{...}}` và mọi `[@...]` có trong **Gốc** tương ứng. Ba mục thêm ô hoặc trích dẫn mới (G1, R2, L13) đều ở mức "Hỏi tác giả".
3. Số dòng ở tiêu đề mỗi mục trùng với dòng chứa câu **Gốc**.

## Kết quả kiểm

Chạy ngày 10/12/2026 trên `228fe4f`:

- 33 mục; 32 mục có câu **Gốc**: 32/32 khớp nguyên văn với `main.md`.
- 29 mục có cặp Gốc + **Đề xuất** dạng câu: 29/29 giữ đủ mọi ô `{{...}}` và mọi `[@...]` của câu gốc.
- 32/32 số dòng ở tiêu đề mục trùng với dòng thật trong `main.md`.
- Chỉ nhận xét, không có Đề xuất dạng câu: L12 (chuyển thì động từ), L14, X1 và X2.
- So với lượt 09/12 trên `fe5db69` (30/30 và 28/28): các mục đã đổi là G2, F1, F2, L1 và F6 (mới); phần còn lại chỉ đổi số dòng.
- Câu tiếng Anh viện dẫn trong "Lý do": đã đối chiếu lại 14 câu (Introduction, Methods, Results, Discussion). 11 câu còn nguyên văn ở `228fe4f`. 3 câu cũ về Methods (đối chứng dương và đường cơ sở GT-FENG) đã được viết lại ở `3e1362e`, nên lý do của G2 và R5 nay trích câu mới.
- Khóa số: `anatomy.tol` = 1, `cosample.d_n` = 30 và `questions.n_translation_edited` = 0 trong `results/numbers.json` ở `228fe4f`, giống ở `fe5db69`.

---

## Trạng thái sau PR #16 (cập nhật 16/12/2026, Hiếu và Claude Code AI)

**Cách kiểm:** AI tìm chuỗi **Đề xuất** của từng mục trong `manuscript/main.md` ở `main` (`b21d4ca`, đã merge vào nhánh này) bằng script đếm chuỗi, rồi đọc lại các mục mà chuỗi không còn nguyên văn. Đối chiếu với `review/hieu/english_review_applied.md` (đợt 10/12) và thông báo commit `e866026` (PR #16).

**Kết quả: 26/33 mục đã có chữ đề xuất trong bài; 7 mục còn mở hoặc chỉ là ghi chú.** (Số 25 trong issue #17 không tính L1, vốn đã được tác giả sửa trước ở `3e1362e`.)

### Đã áp dụng (26)

G1, G2, G3, G4; F1, F3, F4, F6; R1, R2, R3, R4, R6, R7; L1, L2, L3, L4, L5, L8, L9, L10, L11, L13.

Hai mục được áp **bằng chữ khác đề xuất** (nên Hiếu đọc lại xem ý còn đúng):

- **R5:** bài nay viết "On the model–atom pairs where the models stated a foreign value when its guideline was named, Δ under A1 was {{posctl.h1r.delta|en}}, so the design detects foreign values that the models state when cued." Câu đã nói kết quả đối chứng dương thay vì "keep … only if posctl.pi_cued supports it". Ý đề xuất (nói "the design", không nói "the grader") được giữ.
- **L7:** bài nay viết "biasing Δ toward support for H1 [@feng2026rightnumber]; this is one of the two biases for which the symmetric strict L4 and errata analyses enter the reporting rule." Đã tách thành hai vế bằng dấu chấm phẩy thay vì hai câu; "support for" và "strict L4" (không gạch nối) giữ đúng đề xuất.

Hai mâu thuẫn nội dung **L3 và L9 đã được xử lý** (L3: Limitations tách vai trò mồi và đối chứng dương; L9: nay ghi "Conditions A4–A6 were not run (DR6), and the exploratory RQ4 was not evaluated").

### Còn mở hoặc chỉ ghi chú (7)

| Mục | Mức | Trạng thái | Việc tiếp theo |
| --- | --- | --- | --- |
| **F2** | Tùy chọn | Chưa áp: chú thích vẫn viết "Decision 162/QĐ-BYT (2024)" trong khi Introduction viết "Decision 1740/QĐ-BYT of 2026" | Hỏi tác giả: chọn một kiểu cho cả bài |
| **F5** | Hỏi tác giả | Chưa áp: "The US guidance and the first edition of the WHO handbook (both 2020)" | Đã tra nguồn: xem `f5_fig1b_sources.md` (NTCA và CDC 2020; WHO 2020 và 2024; có một điểm lệch trong chính văn bản Mỹ) |
| **L6** | Hỏi tác giả | Chưa áp: "hallucinated about a quarter to nearly a third of them" | Chưa trả lời được: toàn văn bị chặn, tóm tắt không nêu mẫu số. Xem `l6_yang.md`; Hiếu cần tự đọc |
| **L12** | Hỏi tác giả | Chưa áp: Limitations còn lẫn thì hiện tại ("uses", "check") và quá khứ | Hoãn đến bản cuối, khi kết quả đã có; thống nhất thì quá khứ cho việc đã làm |
| **X1** | Hỏi tác giả | Chưa quyết | Xem `x1_jmir_serial_comma.md`: hướng dẫn JMIR chỉ yêu cầu theo AMA Manual of Style; quy tắc dấu phẩy chưa kiểm nguyên văn |
| **X2** | Tùy chọn | Chưa áp: câu Results vẫn là "{{questions.n_translation_edited|en}} English questions were edited by hand". Khóa này bằng 0 trong `results/numbers.json` ở `b21d4ca` | Hỏi tác giả: đổi thành "no English question was edited by hand" (lưu ý câu nằm trong khung Results sinh từ registry) |
| **L14** | Ghi chú | Không cần sửa | Giữ nguyên |

