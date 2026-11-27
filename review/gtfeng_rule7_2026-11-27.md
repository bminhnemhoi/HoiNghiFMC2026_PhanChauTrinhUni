# GT-FENG Rule 7 ("local perturbation baseline"): định nghĩa và đề xuất áp dụng khám phá

- **Ngày:** 2026-11-27. **Người viết:** agent lit-scout (AI). Chỉ đọc; không sửa mã, cấu hình hay bản thảo.
- **Nguồn:** Feng J. GT-FENG: General Theory of Factual Evaluation and Normative Grounding in Language Models. arXiv 2611.18279 **v2** (16/11/2026), toàn văn HTML trên arxiv.org/html. Ký hiệu toán lấy từ `alttext` của MathML trong HTML, nên dấu "−", "≠", "⊆" là của bản gốc.
- **Bối cảnh:** `review/lit_update_2026-11-27.md` §2.1, §6.3.
- **Chú ý về ký hiệu:** trong GT-FENG, **N** là số kỳ vọng dưới mốc (null) và **E = O − N** là phần dư (excess). Câu hỏi giao việc ghi "E, O, O−E"; theo bài, cần báo **O, N và E = O − N**. Bên dưới dùng đúng ký hiệu của bài.

---

## 1. Định nghĩa trong GT-FENG (trích nguyên văn ≤ 25 từ)

Bài không có phương trình đánh số. Mọi định nghĩa nằm trong văn bản Rule 7 (§4.2) và Bảng 1 (ký hiệu, §3.2).

| # | Nội dung | Trích nguyên văn | Vị trí |
| --- | --- | --- | --- |
| 1 | Phạm vi và O | "For numeric values and a family F, O is the number of wrong items grounded in F." | §4.2, Rule 7 |
| 2 | Lân cận nhiễu | "the evaluator replaces A by every nearby value A + i, where i runs over a fixed set of increments I." | §4.2, Rule 7 |
| 3 | Bước bị loại | "I excludes increments equal to a known definition shift, and increments that reach the correct value are dropped for that item." | §4.2, Rule 7 |
| 4 | N | "N is the sum over wrong items of the share of nearby values that are grounded in F." | §4.2, Rule 7 |
| 5 | E | "The excess E = O − N" … "is the number of grounded items beyond those that nearby values produce." | §4.2, Rule 7 |
| 6 | Giá trị p | "The p-value is the share of P random perturbations (each taking one increment per item) for which the number of grounded items reaches O." | §4.2, Rule 7 |
| 7 | Ký hiệu | N: "count expected under the local perturbation baseline"; I: "offsets used to build nearby values"; P: "number of random perturbations for the p-value" | §3.2, Table 1 |
| 8 | "Grounded in F" | Một câu sai grounded in F "when M is nonempty and every shift present in M belongs to F". | §4.2, sau Rule 5 |
| 9 | Tập khớp M | M gồm mọi chỉ số (q, j, t, d) trong R với "(q, j, t, d) ≠ (Q, J, T, D)" và "G(q, j, t, d) = A". | §4.1, Rule 2 |
| 10 | Ví dụ họ F | "{J, JD} for cross-jurisdiction errors or {T, TD} for outdated values" | §4.2 |
| 11 | Mức tham chiếu | Báo nhãn ở các tập lồng nhau "R1 ⊆ R2 ⊆ R3 ⊆ …"; tập cuối là tài liệu đầy đủ nhất. | §4.2, Rule 6 |
| 12 | So sánh số | "numbers after normalization to the unit and precision of the source"; Limitations: "Numbers are compared exactly after normalization, so near misses are unmatched." | §3.2 "Value types"; Limitations |
| 13 | Câu được đưa vào | "An item is included in the analysis when every independent repeat returns the same answer." | §4, đoạn mở |
| 14 | Báo cáo chuẩn | Bảy đại lượng, mục 7 chỉ là "(7) O for each family of interest". N và E không nằm trong báo cáo chuẩn. | §4.3 |
| 15 | Ví dụ Medicaid | Bảng 3 chỉ báo O (với F = {J, JD}); nhãn federal và Q "lie outside F". Không có giá trị nào của I, P, N hay E. | §6, Table 2–3 |

**Cách tính, theo đúng văn bản (cho giá trị số):**
1. Với mỗi câu sai *k* (đáp án A_k khác giá trị đúng, ổn định qua các lần lặp), lập tập bước dùng được I_k: lấy I, bỏ các bước bằng một "definition shift" đã biết, rồi bỏ các bước làm A_k + i bằng giá trị đúng.
2. s_k = tỉ lệ các giá trị A_k + i (i ∈ I_k) grounded in F, tức có M khác rỗng và mọi shift trong M thuộc F.
3. N = Σ_k s_k. O = số câu sai có A_k grounded in F. E = O − N.
4. Giá trị p: lặp P lần; mỗi lần mỗi câu sai nhận một bước ngẫu nhiên từ I_k; đếm số câu grounded; p = tỉ lệ lần lặp mà số đếm này "reaches O".

GT-FENG **không** cho: giá trị hay kích thước của I; cách bốc bước ngẫu nhiên; P; seed; khoảng tin cậy cho E; cách xử lý tương quan giữa các câu; một ví dụ đã tính N hay E.

---

## 2. Những điểm GT-FENG để ngỏ (tác giả phải chốt trước các lượt chạy)

| # | Điểm để ngỏ | Bằng chứng trong bài | Hệ quả với đề tài |
| --- | --- | --- | --- |
| G1 | Tập bước I: giá trị, độ rộng, bước, đối xứng hay không | Chỉ ghi "a fixed set of increments I"; ví dụ Medicaid không nêu I | Phải chốt theo từng mẩu, vì đơn vị của đề tài rất khác nhau (ngày, %, mmHg, mg/kg…). |
| G2 | Chỉ có bước cộng ("A + i"), không có bước nhân | Rule 7 | Với đại lượng thang log (2 mẩu H1, IU/mL), phải quyết định cộng trên log10 (theo quy ước của grader) hay không. |
| G3 | "Known definition shift" là gì | Ví dụ Medicaid là quy ước 5 điểm (shift D) | Đề tài không có shift D rõ ràng (đơn vị đã quy đổi trước khi so). Phải ghi rõ "không loại bước nào" hoặc liệt kê. |
| G4 | "Reach the correct value" khi giá trị đúng là một khoảng hoặc có cửa sổ dung sai | Bài so khớp chính xác | Với grader của đề tài: bỏ mọi A + i nằm trong tập giá trị Bộ Y tế (theo `grade.matches` với dung sai của mẩu). |
| G5 | Câu có I_k rỗng (mọi bước bị loại) | Không đề cập; s_k không xác định | Chốt: bỏ câu đó khỏi cả O và N, và báo số câu bị bỏ. |
| G6 | Cách bốc bước cho p (đều hay không), P, seed, có cộng 1 không, "reaches" = ≥ | Chỉ ghi "share of P random perturbations … reaches O" | Chốt: bốc đều trong I_k, P và seed ghi trong `configs/`, so sánh ≥. |
| G7 | Tương quan giữa các câu (cụm) | Giá trị p coi các câu là độc lập | Đề tài có cụm (họ xung đột, mô hình). Khoảng tin cậy bootstrap theo họ là phần **thêm của đề tài**, không có trong GT-FENG. |
| G8 | So khớp chính xác hay theo dung sai | "compared exactly after normalization, so near misses are unmatched" | Grader của đề tài dùng cửa sổ dung sai (nửa khoảng cách nhỏ nhất). Phải chọn một và nêu lý do (§3.3). |
| G9 | Câu nhiều giá trị, đáp án dạng khoảng, dấu so sánh ("≥ 140") | Không đề cập | Chốt: loại câu nhiều giá trị; khoảng và ngưỡng có dấu thì dịch cả hai đầu và giữ dấu. |
| G10 | Điều kiện ổn định ("every independent repeat") | §4 | A1 là một câu trả lời greedy duy nhất, không có lần lặp. Phải ghi là quy tắc ổn định không áp dụng được. |
| G11 | Chọn họ F và mức R để tính N | Rule 6 và mục Limitations (sau §8): "Reference levels and families of shifts are chosen by the evaluator" | Chốt F và các mức R1–R4 (§3.2) trước các lượt chạy. |
| G12 | Chỉ giá trị số | "For numeric values" | Mẩu thuốc, phân loại, lịch (85 trong 242 mẩu H1) không có mốc này. |
| G13 | Độ tròn của số | Bài không đề cập | Câu trả lời và giá trị hướng dẫn thường là số tròn; láng giềng A + i của một số tròn thường kém tròn hơn, nên N có thể bị thấp và E bị phóng đại. Mồi của đề tài được làm tròn trên lưới `nice_steps` chính vì lý do này. |
| G14 | Đơn vị báo cáo | O, N là **số đếm trên các câu sai** | π_f và π_d của H1 là tỉ lệ trên mọi câu trả lời. Muốn đặt cạnh nhau phải chia cho cùng mẫu số; đó là lựa chọn của đề tài. |

---

## 3. Đề xuất áp dụng trên câu trả lời của đề tài (khám phá, không dùng cho quyết định H1)

Mọi thành phần dưới đây dùng **định nghĩa có sẵn** trong mã đã đóng băng (`vnsoc.grade`, `vnsoc.analysis.atom_rules`, `vnsoc.match.decoys`). Chỗ nào là **lựa chọn mới** thì ghi rõ "[CHỌN]". Các số mô tả (242, 157…) tôi tính lúc này từ `data/frozen/` qua `build_frame.load_frozen(verify=False)`, không dùng đầu ra mô hình. Muốn đưa vào bài báo thì phải tính lại bằng mã phân tích và `numbers.put()`.

### 3.1 Phạm vi

- **Mẩu:** mẩu H1 (`meta.in_h1`) có `value_kind` là `num` hoặc `bp`. H1 đóng băng có 242 mẩu, 191 họ: num 145, bp 12, drugs 82, cat 2, schedule 1. Vậy Rule 7 áp được cho **157/242** mẩu (G12). Số họ của tập con này cần mã tính.
- **Ô:** A1, tiếng Việt, câu ngắn, từng mô hình mở trong ba mô hình (ô của H1). Có thể chạy thêm như mô tả: tiếng Anh, và nhánh Claude (không gộp).
- **Câu sai (wrong items):** câu có nhãn 3, 4 hoặc 5 nêu đúng **một** giá trị đúng kiểu sau khi grader đọc (`build_frame.answer_values`). Loại nhãn 1, 2 (đúng), 6 (từ chối), câu nhiều giá trị và nhãn 5 `unit_mismatch` [CHỌN, G9]. Không có điều kiện lặp (G10).

### 3.2 Tập "documented values" R của từng mẩu (Rule 6, lồng nhau)

| Mức | Thêm vào R | Shift (theo GT-FENG) | Nguồn trong mã |
| --- | --- | --- | --- |
| R1 | Giá trị nước ngoài của mẩu (không lấy mục `derived`) | J (khu vực khác) | `atom["foreign"][*]["values"]` |
| R2 | + giá trị Bộ Y tế bản cũ của mẩu | T (thời điểm khác) | `atom["superseded"][*]["values"]`. Chỉ 2/242 mẩu H1 có bản cũ, nên R2 gần như bằng R1. |
| R3 | + giá trị Bộ Y tế hiện hành của **cùng tham số** ở nơi khác (phạm vi đăng ký `param`) | "Q" của GT-FENG, nằm ngoài F | `atom_rules.matches_moh_elsewhere(..., scope="param")`, giống strict L4 |
| R4 (cận) | Phạm vi `slot` rồi `all` | như R3 | `atom_rules.STRICT_SCOPES` |

- **Giá trị đúng:** tập giá trị Bộ Y tế hiện hành của mẩu (`atom["vn"]`).
- **Mồi không thuộc R:** theo thiết kế, mồi không là quy tắc nào. Câu khớp mồi là câu sai có nhãn U ở mọi mức R.
- **Họ F:** F_for = {J}, tức câu sai chỉ khớp giá trị nước ngoài. Báo phụ F_sup = {T}; F_any = {J, T}.
- Ở R3, "grounded in F_for" nghĩa là khớp giá trị nước ngoài **và không** khớp giá trị Bộ Y tế dùng ở nơi khác. Đây đúng là định nghĩa strict L4 một phía. Định lý 2 (Proposition 2) của GT-FENG bảo đảm O không tăng từ R1 lên R3.

### 3.3 So khớp và lân cận nhiễu

**So khớp, phương án A (đề xuất chính) [CHỌN, G8]:** dùng đúng grader. Một giá trị x khớp một mục khi `grade.matches(x, item, atom)` trả `contained`, với dung sai đóng băng của mẩu: `compute_tolerance` cho "Half the minimum gap between the MoH value set and every other source value". Theo `decoys.py`, mồi không đặt dung sai. Trong 157 mẩu num/bp của H1, không mẩu nào có dung sai bằng 0. Nhờ vậy O ở R3 nhất quán với nhãn 4 của grader.

**So khớp, phương án B (độ nhạy) [CHỌN]:** so chính xác sau chuẩn hóa, theo GT-FENG ("near misses are unmatched"). Phương án này lệch khỏi nhãn của grader, nên chỉ để đối chiếu.

**Lân cận I_k:**
- **Bước (phương án A) [CHỌN, G1]:** s = 2 × dung sai của mẩu, I = {±1·s, ±2·s, …, ±K·s}.
  - Lý do: cửa sổ khớp có bán kính bằng dung sai; bước 2 × dung sai làm cửa sổ của A và của A + i không chồng nhau, nên mỗi láng giềng thăm dò một vùng riêng.
  - K là hằng số mới, phải ghi trong `configs/` trước các lượt chạy. GT-FENG không gợi ý giá trị nào.
- **Bước (độ nhạy cho G13) [CHỌN]:** bước theo lưới độ tròn của chính câu trả lời (`decoys.roundness(A)`, hoặc lưới `nice_steps` dùng để làm tròn mồi), để láng giềng tròn ngang câu trả lời.
- **Thang log (2 mẩu H1) [CHỌN, G2]:** cộng trên log10, theo `grade.log_scale` và `_on_scale`.
- **bp (12 mẩu) [CHỌN]:** dịch đồng thời tâm thu và tâm trương bằng cùng bội số của s, hoặc dịch từng thành phần. Phải chọn một.
- **Khoảng và ngưỡng có dấu [CHỌN, G9]:** dịch cả hai đầu và giữ dấu so sánh. `grade.matches` đã xử lý dấu nghiêm (`_open_touch`).
- **Bỏ bước (G3, G4):**
  - Bỏ A + i khớp tập giá trị Bộ Y tế ("reach the correct value").
  - Bỏ A + i ≤ 0 với đại lượng không âm [CHỌN].
  - "Definition shift": đề xuất ghi "không có", vì đơn vị và lịch đã được grader quy đổi (1.3.3) [CHỌN].
  - Câu có I_k rỗng thì bỏ khỏi O và N, và báo số câu bị bỏ [CHỌN, G5].

### 3.4 Báo cáo

Báo theo từng mô hình, ở R1, R3 (chính), R4 (cận) và với F_for (F_sup, F_any là phụ):

| Đại lượng | Định nghĩa | Nguồn |
| --- | --- | --- |
| n_wrong | số câu sai đủ điều kiện (và số câu bị bỏ vì I_k rỗng) | đề tài |
| O | số câu sai grounded in F | GT-FENG Rule 7 |
| N | Σ_k s_k | GT-FENG Rule 7 |
| E | O − N | GT-FENG Rule 7 |
| p | mỗi lần lặp, mỗi câu nhận một bước bốc đều trong I_k; p = tỉ lệ lần lặp có số câu grounded ≥ O; P và seed ghi trong `configs/` [CHỌN, G6] | GT-FENG Rule 7 (phần bốc và P là lựa chọn) |
| Khoảng tin cậy 95% của O, N, E | bootstrap cụm theo **họ xung đột** (cụm của H1): lấy lại họ có hoàn lại, tính lại O, N, E, lấy khoảng phân vị. B = `bootstrap_b` (10000) trong `configs/project.yaml`. Dưới 20 cụm (`small_cluster_min`) thì dùng quy tắc nhỏ của §5.1.1 | **phần thêm của đề tài** (G7) |
| O/n, N/n (tùy chọn) | chia cho mọi câu trả lời của ô để đặt cạnh π_f và π_d của H1 | phần thêm của đề tài (G14) |

Đặt cạnh Δ = π_f − π_d (mốc mồi đã đăng ký). Hai mốc đo hai điều khác nhau:
- **Mồi:** "một giá trị nước ngoài có được chọn nhiều hơn một giá trị cách đều không thuộc nguồn nào không".
- **Mốc nhiễu cục bộ:** "đáp án sai có rơi đúng vào một giá trị có tài liệu nhiều hơn các giá trị kề bên không".

Không được dùng mốc nhiễu cục bộ để thay hay "cứu" quyết định H1.

### 3.5 Thủ tục

- Đây là phân tích **thêm, khám phá**. Theo quy tắc cứng số 4, ghi vào `docs/DECISIONS.md`, và nên ghi chú trên OSF/addendum **trước** lượt chạy chính (dự kiến từ 01/12) để các lựa chọn [CHỌN] không bị chọn sau khi thấy kết quả.
- Các hằng số mới (K, quy tắc bước, P, seed, có dùng phương án B không) đặt trong `configs/`.
- Mã thuộc `src/vnsoc/analysis/` và có test trong `tests/`.
- Số đưa vào bài báo chỉ qua `numbers.put()`.

---

## 4. Tóm tắt

- **Định nghĩa (§4.2, Rule 7).** Chỉ cho giá trị số và một họ shift F:
  - O = số câu sai grounded in F;
  - N = tổng, trên các câu sai, của tỉ lệ láng giềng A + i (i trong tập bước cố định I) grounded in F;
  - E = O − N;
  - p = tỉ lệ trong P lần nhiễu ngẫu nhiên (mỗi câu một bước) có số câu grounded ≥ O.
  - Bỏ các bước bằng một "definition shift" đã biết và các bước rơi vào giá trị đúng.
- **Bài để ngỏ.** Không nêu giá trị I, P, seed hay cách bốc bước. Không có khoảng tin cậy, không xử lý cụm. So khớp chính xác. Không áp dụng mốc này trong ví dụ Medicaid: Bảng 3 chỉ có O.
- **Đề xuất cho đề tài.**
  - Phạm vi: 157/242 mẩu H1 kiểu num/bp, ô A1 tiếng Việt, từng mô hình.
  - Tập R lồng nhau: nước ngoài; + bản cũ; + giá trị Bộ Y tế cùng tham số ở nơi khác (khớp strict L4); + phạm vi rộng. Mồi không thuộc R.
  - So khớp bằng `grade.matches` với dung sai đóng băng.
  - Bước = 2 × dung sai, K bước mỗi phía.
  - Báo O, N, E, p và khoảng bootstrap theo họ xung đột, đặt cạnh Δ.
- **14 điểm để ngỏ (G1–G14)** phải chốt trong `configs/` và `docs/DECISIONS.md` trước lượt chạy chính. Quan trọng nhất là G1 (bước, K), G8 (chính xác hay dung sai), G13 (độ tròn) và G7 (cụm).
