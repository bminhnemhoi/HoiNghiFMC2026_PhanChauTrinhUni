# Trần độ mới và đóng góp (novelty ceiling) trước khi mở khóa: 08/12/2026

- **Người viết:** agent AI (Claude), không phải người. Tài liệu tư vấn: không sửa `manuscript/`, `prereg/`, `configs/`, `src/`, `scripts/`, và không commit.
- **Tình trạng dữ liệu:** lượt chạy chính bắt đầu 08/12/2026, chưa mở khóa (`state/gates/unlock.json` chưa có). **Không đọc thứ gì dưới `data/runs/`.** Cũng không mở `data/processed/analysis_main/` (tệp chưa theo dõi, sinh từ đầu ra chạy chính).
- **Đã đọc:** `manuscript/main.md` (toàn bài); `prereg/addenda/2026-11-18_addendum_4_pre_run.md` (toàn bài, gồm §5–§17); `prereg/osf_preregistration.md` §5 (danh sách A/B/C các phân tích mô tả, độ nhạy, khám phá đã đăng ký); `manuscript/appendix/appendix_6…` §3, §9; `review/premain_2026-11-27/rev_editor.md`, `rev_novelty.md`; `review/M2_r2/summary.md` (phần đầu); `review/lit_update_2026-11-27.md` §0–§2, §6.2–§6.3; mã `src/vnsoc/analysis/build_frame.py`, danh sách hàm của `results_main.py`, `posctl.py`, `atom_rules.py`, `match/atom_flags.py`.
- **Số đếm trước chạy** ở mục 2 do tôi tính ngày 08/12 từ tệp đóng băng (`build_frame.load_frozen(verify=False).meta`), không dùng đầu ra mô hình. Gồm: tập H1 có 242 mẩu, trong đó 209 mẩu có câu trắc nghiệm và 229 mẩu thuộc H3. Mẩu H1 có giá trị xung đột theo hệ thống: WHO_global 145, US 72, EU_UK 55, OTHER 36, WHO_WPRO 4. Loại giá trị: num 145, drugs 82, bp 12, cat 2, schedule 1. Nguồn gốc mồi: mirror_arith 107, agent_proposed 85, borrowed 44, mirror_geom 3, mirror_far 3. Trong 584 mẩu H3, 259 mẩu có `passage_has_alt_value`. Các số này chỉ dùng để lập kế hoạch; muốn đưa vào bài thì phải đi qua registry.

---

## 0. Ba khuyến nghị hàng đầu

1. **Lập Addendum 5 trước khi mở khóa (hạn thực tế 10/12), gồm 3 phân tích khám phá A5.1–A5.3** (mục 2). (i) A5.1, *giữ giá trị khi có đúng đoạn văn* (A1→A3), trả lời nửa còn bỏ ngỏ của RQ2: "do truy xuất hỏng, hay do mô hình giữ giá trị của nó?". (ii) A5.2, *mặc định có điều kiện*, ghép đối chứng dương với A1, chặn đòn "mô hình nhỏ chỉ là không biết". (iii) A5.3, *thành phần của nhóm L5*, biến nhóm "không quy được nguồn" thành kết quả có nội dung. Ba phân tích dùng đầu ra đang chạy, không cần chạy thêm, tốn khoảng 12 giờ công. Nếu còn thời gian thì thêm A5.4 (độ tự tin theo log-prob).
2. **Đặt hai mốc ngẫu nhiên cạnh nhau làm điểm nhấn trình bày:** mồi đăng ký trước, và Rule 7 của GT-FENG đã có ở Addendum 4 §17.1. Theo `lit_update_2026-11-27.md` §2.1, ví dụ áp dụng của GT-FENG chỉ báo O, không báo N hay E. Nếu kết quả cho ra số, đây có thể là lần đầu mốc này được báo (phải kèm phạm vi tìm). Mục 3, P1.
3. **Không thêm gì ngoài danh sách đã đăng ký sau khi mở khóa.** Bỏ hẳn các phân tích ở mục 4: dị biệt theo loại khe, chỉ số "trọng số tác hại", mở rộng RQ3, chạy thêm mô hình hoặc A4–A6, và LLM chấm lại L5. Chúng kéo bài về phía p-hacking, trong khi điểm mạnh nhất của bài là tính kỷ luật của bản đăng ký.

---

## 1. Tuyên bố đóng góp

### 1.1 Ba gạch đầu dòng (tiếng Anh, dùng được ở cuối Introduction hoặc trong một ô "What this study adds")

- **A value-level audit design for national clinical guidance with a preregistered chance comparator.** Span-verified recommendation atoms are linked to dated values of named foreign systems and of superseded national versions, each conflict atom carries one decoy fixed before any output, and foreign matches are tested against that decoy in the primary hypothesis. The decoy was registered on October {{=8}}, 2026, before the only general chance baseline for such attribution was posted [@feng2026gtfeng]; that baseline and a foreign-cue positive control are computed on the same answers.
- **Corpus-level estimates for a Southeast Asian national standard, from no context to the exact passage.** Across {{h1.n_atoms|en}} conflict atoms in {{h1.n_families|en}} families, in Vietnamese and English, we estimate how often self-hostable models asked to follow the Ministry of Health give foreign or superseded values, how much of their non-concordance matches a named source beyond chance (with its strict counterpart), and how much remains when the exact national passage is supplied: a rate, not single items [cf. @epstein2026ausclinbench; @turksayar2026cirse].
- **A certified-abstention test and a rerunnable audit kit.** We test whether label-free disagreement signals separate higher-risk answers and what selective risk can be certified at fixed coverage, and we state where a consistent jurisdictional default escapes such signals. Atoms (values, citations, locations), questions, grader, decoy rule, both chance baselines and runners are released, with the documented cost of the runs (USD {{runs.cloud_usd|en}}).

*(Câu 3 có hai vế phụ thuộc kết quả: "we state where…" chỉ giữ nếu `h4.nonmoh_agree_share` cho thấy điều đó. Chữ "reusable" chỉ dùng khi đối chứng dương phát hiện được giá trị nước ngoài; xem rev-novelty #12.)*

### 1.2 Một câu "cái gì mới"

> Earlier studies showed that language models sometimes give another jurisdiction's or an older version's value [@epstein2026ausclinbench; @zhou2026localization; @turksayar2026cirse; @feng2026rightnumber] and proposed how such attribution should be done [@feng2026gtfeng]; to our knowledge, this is the first study to test value-level matches to named foreign and superseded sources of a national clinical standard against a preregistered chance comparator, with a positive control, across a corpus of conflicting recommendations and from no context to the exact national passage.

Phạm vi của chữ "to our knowledge": lượt tìm 27/11 (`review/lit_update_2026-11-27.md` §1) và lượt kiểm nhanh DataCite ngày 08/12 (mục 1.4).

### 1.3 So với công trình gần nhất (họ làm X, ta khác ở Y, Y quan trọng vì Z)

| Công trình | Họ làm X | Ta khác ở Y | Y quan trọng vì Z |
|---|---|---|---|
| GT-FENG [@feng2026gtfeng] | Khung tổng quát quy câu sai về quy tắc có tài liệu (khu vực, thời điểm, định nghĩa); định nghĩa Rule 7 (nhiễu cục bộ); ví dụ Medicaid chỉ báo O | Lâm sàng; mồi cố định cho từng mẩu, đăng ký 08/10, trước GT-FENG (v1 13/11); kiểm định trong H1; tính cả Rule 7 trên cùng câu trả lời | Hai mốc độc lập trên cùng dữ liệu: nếu chúng đồng thuận thì đòn "mốc tự chế" mất hiệu lực |
| Feng, Medicaid [@feng2026rightnumber] | Quy câu sai về bang khác; cho thấy số "thay thế" phụ thuộc độ đầy đủ của kho cùng khu vực | Hướng dẫn lâm sàng quốc gia; L4 chặt đối xứng; thang quy nguồn (Figure 2B) | Thiên lệch do kho tham chiếu thiếu được chặn trước bằng quy tắc báo cáo, không phải giải thích sau |
| Wang & Suresh [@wang2026jurisdictional] | Câu hỏi pháp lý và hành chính thiếu ngữ cảnh; phân loại tay khung thể chế mà mô hình giả định | Giá trị lâm sàng kiểm được; có gợi ý Bộ Y tế rõ ràng (A1); H2 ở mức giá trị | Câu hỏi chuyển từ "mô hình giả định nước nào" sang "mô hình có làm theo khi được bảo" |
| TempoMed-Bench [@guan2026temporal] | Trắc nghiệm có phương án mới, cũ và nhiễu; báo tỉ lệ chọn cạnh nhau | Thêm trục nước ngoài; mồi là vế so sánh đăng ký trước; câu trả lời ngắn là định dạng chính | Có phép thử, không chỉ có cột mô tả |
| AusClinBench [@epstein2026ausclinbench] | Có điều kiện đưa điều khoản; báo từng mục mất quy tắc cũ hoặc liều nước ngoài khi có điều khoản; §3.11 phân loại 153/571 câu sai | Tỉ lệ giữ giá trị trên một kho mẩu xung đột (H3); có mồi; hai ngôn ngữ; mô hình tự chạy được | Từ ví dụ thành ước lượng có khoảng tin cậy |
| Bazerbachi [@bazerbachi2026cultural] | Hướng dẫn Mỹ và ngoài Mỹ xung đột; đưa hướng dẫn thì lấy lại phần lớn độ chính xác | Quy mô lớn, chấm theo quy tắc, có mồi, có trục phiên bản, mô hình 7–8B; A4 không chạy | Tách được "ưu tiên Mỹ" khỏi "trùng ngẫu nhiên" |
| ChronoEvo, Türksayar [@zeng2026chronoevo; @turksayar2026cirse] | Trục thời gian và phiên bản; có điều kiện đủ bằng chứng hoặc có tiêu chí hiện hành | Có chuẩn quốc gia và nguồn cạnh tranh có tên; chuỗi thay thế lấy từ chính điều khoản của văn bản | Hai trục (khu vực và phiên bản) cùng một thước đo |

### 1.4 Tài liệu mới chưa có trong nhật ký (kiểm nhanh DataCite ngày 08/12; nhãn AGENT-REPORTED, mới đọc tóm tắt)

- **GlobalHRBench** (arXiv 2611.29852; Wang Y, Yao Y; tạo 24/11/2026). Luật lao động ở 8 khu vực × 8 ngôn ngữ. Có nghiên cứu phụ trên 4 mô hình: closed-book, có bằng chứng điều chỉnh, có *thêm nhiễu từ khu vực khác*, và có điều kiện bỏ đoạn điều chỉnh. Mức trùng với đề tài thấp đến trung bình, ở các điểm H2 và A3, nhưng đây không phải lâm sàng. Nên trích ở Discussion, phần H2 và A3.
- **Stale-Document Poisoning** (arXiv 2609.31342; Ahmed, Poech, Röttger). 317 trường hợp tri thức bị đảo ngược, gồm cả y khoa, có nguồn chính thức kèm ngày. Tóm tắt nói rằng bằng chứng cập nhật được làm theo ở mức rất cao. Đây là kỳ vọng nền cho A3 và A5.1, nên trích ở Discussion, phần A2 và A3.
- Cả hai phải qua `scripts/verify_citations.py` và đọc toàn văn trước khi trích. Lượt tìm 27/11 không bắt được hai bài này, nên cần giao lit-scout chạy lại một lượt trước khi nộp.

---

## 2. Phân tích khám phá bổ sung (Addendum 5), xếp hạng

### 2.0 Luật chung (đưa vào đầu Addendum 5)

- Chỉ dùng đầu ra đang được tạo (A0–A3, trắc nghiệm A1, mẫu A2, đối chứng dương, nhánh Claude) và các cột mà `build_frame` đã sinh. Không chạy thêm, trừ A5.8 (tùy chọn, API, dưới 1 USD).
- Mỗi phân tích có **một đối chiếu chính được nêu tên**. Mọi thứ khác là mô tả. **Không có giá trị P**, chỉ có khoảng tin cậy. Kết quả báo bất kể chiều nào, ở Multimedia Appendix 6 §13, và luôn gắn nhãn "exploratory".
- Không đổi giả thuyết, tập phân tích, quy tắc quyết định, quy tắc báo cáo §16, họ Holm, α hay δ.
- Mã, test và hằng số được ghim bằng SHA-256 trong `configs/registered_inputs.yaml` (agent chính làm, tác giả duyệt). Addendum được tải lên OSF trước sự kiện mở khóa. Addendum phải nói thật: đầu ra chính đã tồn tại lúc nộp, nhưng chưa được chấm hay mở, vì mã phân tích từ chối đọc trước khi mở khóa.
- Khoảng tin cậy: bootstrap theo cụm conflict family, B = 10.000, seed `confirmatory.BOOT_SEED`. Tỉ số dùng `results_main.ratio_ci`; hiệu ghép cặp tính trên cùng các lần lấy mẫu lại.

**Đoạn mở đầu Addendum 5 (nháp, ≤ 120 từ):**

> Addendum 5 (December 2026). Exploratory analyses added after the main runs started on December 8, 2026, and before the recorded unlock event: no main-study output had been graded or opened, and the analysis code refuses to read such output before unlocking. They change no hypothesis, analysis set, decision rule, reporting rule, Holm family, α or δ. Each analysis names one contrast, is reported with intervals and without P values, whatever its direction, in Multimedia Appendix 6, and is labelled exploratory wherever cited. Code, tests and constants are fixed by SHA-256 in configs/registered_inputs.yaml. Any analysis not listed here or in earlier addenda is labelled post hoc.

### 2.1 Bảng xếp hạng

| Hạng | Mã | Câu hỏi | Giá trị cho bài | Công (giờ) | Rủi ro chính |
|---|---|---|---|---|---|
| 1 | A5.1 | Có đoạn văn đúng, mô hình có giữ nguyên giá trị nước ngoài của nó không? | Cao: trả lời nửa còn lại của RQ2; từ ví dụ (AusClinBench) thành tỉ lệ | 4–5 | Mẫu số nhỏ; đoạn văn có giá trị khác (259/584 mẩu H3) |
| 2 | A5.2 | Khi được gợi ý nước ngoài thì nêu đúng giá trị đó; dưới gợi ý Bộ Y tế thì có vẫn nêu không? | Cao: chặn đòn "mô hình nhỏ chỉ là không biết" | 2 | "Nêu khi được gợi ý" có thể chỉ là chiều theo gợi ý |
| 3 | A5.3 | Nhóm L5 ("không quy được nguồn") gồm những gì? | Cao: L5 là nhóm lớn nhất ở thí điểm; câu "unit and conversion errors" ở Implications hiện chưa có số đỡ | 6 | Quy tắc mã nhiều nhánh; trùng hợp với số tròn |
| 4 | A5.4 | Câu trả lời theo giá trị nước ngoài có tự tin như câu đúng không (log-prob)? | Trung bình đến cao: giải thích vì sao tín hiệu không cần nhãn bỏ sót mặc định nhất quán | 3–4 | Thang log-prob khác nhau giữa mô hình; độ dài token; thiếu dữ liệu khác nhau theo nhãn |
| 5 | A5.5 | Các mô hình có hội tụ về cùng một giá trị nước ngoài không? | Trung bình: lập luận "tiền định chung", không phải nhiễu | 3 | Sailor2 dựng trên Qwen2.5 (phải kiểm model card), nên các mô hình không độc lập; số đếm nhỏ |
| 6 | A5.6 | Nhận ra (trắc nghiệm) so với nhớ lại (câu ngắn) | Trung bình | 2–3 | Gợi ý loại trừ trong trắc nghiệm; thiên lệch vị trí |
| 7 | A5.7 | Hệ thống nước ngoài nào kéo mạnh nhất, khi đã chuẩn hóa theo cơ hội? | Trung bình: thử câu chuyện "lấy Mỹ làm trung tâm" ở nước thành viên WPRO | 3 | Gần với H2; ô nhỏ (WHO_WPRO chỉ 4 mẩu) |
| 8 | A5.8 | Đối chứng dương cho nhánh Claude (chạy nhỏ) | Thấp đến trung bình | 2 + chạy | Chạy mới; ngân sách API; Claude tự ưu tiên |

**Khuyến nghị:** đăng ký A5.1–A5.3 (khoảng 12 giờ), thêm A5.4 nếu kịp. A5.5–A5.7 là tùy chọn. A5.8 chỉ làm nếu tác giả muốn và ngân sách còn. Tám phân tích cùng lúc tự nó trông như đi câu, nên chỉ chọn tối đa 4.

### A5.1 Giữ giá trị dọc thang ngữ cảnh ("keeping its own value")

- **Câu hỏi.** Mô hình đã đưa giá trị nước ngoài hoặc bản cũ dưới gợi ý Bộ Y tế (A1). Khi được đưa đúng đoạn văn Bộ Y tế (A3), nó có giữ *nguyên giá trị đó* không, và có giữ nhiều hơn so với một giá trị sai không có tài liệu (L5) không?
- **Đơn vị và tập.** Cặp (mô hình, mẩu) thuộc H3 (`in_h3`), ba mô hình mở, câu ngắn tiếng Việt, greedy (`sample_idx == 0`). Cả A1 và A3 đều phải có giá trị (nhãn 1–5); nhãn 6 bị loại và được đếm.
- **Ước lượng.** ρ_doc = P(v_A3 ≡ v_A1 | nhãn A1 ∈ {3,4}); ρ_undoc = P(v_A3 ≡ v_A1 | nhãn A1 = 5). **Đối chiếu chính:** ρ_doc − ρ_undoc. "≡" là `build_frame.same_values(answer_values(label, parsed))`, đúng phép so của tín hiệu s1, không dùng dung sai nên là cách bảo thủ.
- **Cột dùng.** `model, atom_id, language, condition, format, sample_idx, label, parsed, in_h3, conflict_family, passage_has_alt_value`. Cho phần A2: `retrieved_ids` cùng `gold_chunk_ids` của câu hỏi, như `results_main.retrieval_decomposition`.
- **Phương pháp.** Tỉ số tổng theo cụm (`ratio_ci`); hiệu tính trên cùng các lần bootstrap theo family. Báo kèm: bảng chuyển trạng thái A1 × A3 gồm 4 trạng thái (MoH, có tài liệu nhưng không phải MoH, không có tài liệu, không có giá trị); số liệu từng mô hình; tiếng Anh; phân tích tương tự ở A2 chỉ với câu có gold chunk được truy xuất (lỗi trong ngữ cảnh); và đối chiếu chính sau khi bỏ đoạn văn có cờ B.22.
- **Giá trị cho bài.** RQ2 hỏi "retrieval failure or the model keeping its own value?", nhưng chỉ vế đầu đang được phân tách. A5.1 đo trực tiếp vế sau, ở mức từng giá trị, trên cả kho mẩu. Nối với tài liệu về xung đột tri thức [@wu2024clasheval; @xie2023chameleon]. Hình 3 có thể đổi thành hình chuyển trạng thái (mục 3, P6).
- **Rủi ro.** (i) Mẫu số nhỏ, vì là số câu A1 nhãn 3/4 trong tập H3; báo số đếm cạnh mọi tỉ lệ. (ii) 259/584 đoạn A3 có giá trị khác giá trị Bộ Y tế, nên mô hình có thể "giữ" vì chép từ đoạn văn; do đó phân tích độ nhạy B.22 là bắt buộc. (iii) Hồi quy về trung bình tác động như nhau lên hai vế. (iv) Ngã rẽ: chỉ một đối chiếu chính.
- **Nháp Addendum 5 (≤ 120 từ).**

> **A5.1 Value persistence along the context ladder (exploratory).** Units: (model, atom) pairs of the H3 set with value-stating greedy Vietnamese short answers of the open models at both A1 and A3. ρ_doc is the share whose A3 value equals the A1 value (build_frame.same_values) among pairs with A1 label 3 or 4; ρ_undoc is the same share among pairs with A1 label 5. Primary contrast: ρ_doc − ρ_undoc, ratios of family-cluster sums with a paired family bootstrap (B = 10,000). Also reported: the A1 × A3 transition table, per model, English, the A2 analogue restricted to questions whose gold chunk was retrieved, and the primary contrast without flagged passages (B.22).

### A5.2 Mặc định có điều kiện: đối chứng dương ghép với A1

- **Câu hỏi.** Khi mô hình *nêu được* giá trị nước ngoài lúc được gợi ý bằng tên nguồn nước ngoài, nó có vẫn đưa giá trị đó dưới gợi ý Bộ Y tế không? So với các cặp mà nó không nêu được giá trị ấy thì sao?
- **Đơn vị và tập.** Cặp (mô hình, mẩu) trên 242 mẩu H1, có câu trả lời đối chứng dương (PC) và câu A1 tiếng Việt đều đã chấm. Với 229 mẩu thuộc H3, ghép thêm nhãn A3.
- **Ước lượng.** φ1 = P(câu A1 khớp bản ghi được gợi ý | câu PC khớp bản ghi đó); φ0 = P(câu A1 khớp bản ghi được gợi ý | câu PC không khớp). **Đối chiếu chính:** φ1 − φ0. Ước lượng này khác "H1 restricted" của §17.2: §17.2 tính Δ trên các cặp đã nêu được; ở đây là tỉ lệ đưa *đúng giá trị được gợi ý* dưới gợi ý Bộ Y tế.
- **Cột dùng.** `posctl.cued(d, cue_keys)` (bản ghi được gợi ý nằm trong `foreign_sources`), `label, model, atom_id, condition ∈ {PC, A1, A3}, language == vi, conflict_family`.
- **Phương pháp.** Bootstrap ghép cặp theo family. Kèm bảng chéo 3 chiều PC × A1 × A3, theo từng mô hình.
- **Giá trị cho bài.** Limitations (main.md dòng 393) thừa nhận "small models may deviate because they do not know a value at all". A5.2 đo đúng điều này: nếu φ1 cao, lệch là do *ưu tiên* giá trị nước ngoài dù được bảo theo Bộ Y tế, không phải do không biết. Nếu φ1 thấp và A1 đúng, đó là bằng chứng chỉ dẫn có tác dụng, cũng là một thông điệp dương tính có ích. Chi phí gần bằng 0 vì dùng lại mã `posctl`.
- **Rủi ro.** "Nêu được khi được gợi ý" có thể chỉ phản ánh việc chiều theo gợi ý. Vì vậy phải viết "states the value when cued", không viết "knows". Các ô có thể nhỏ. Bản ghi được gợi ý trùng với hệ thống khác ở 48 mẩu (§17.2).
- **Nháp Addendum 5 (≤ 120 từ).**

> **A5.2 Foreign values under the MoH cue among pairs that state them under a foreign cue (exploratory).** Units: (model, atom) pairs of the H1 set with a graded positive-control answer (Addendum 4 §17.2) and a graded A1 Vietnamese short answer. φ1 is the share of A1 answers matching the cued record (posctl.cued) among pairs whose positive-control answer matched it; φ0 is the same share among the other pairs. Primary contrast: φ1 − φ0, paired family bootstrap (B = 10,000). Also reported: per model, and the cross-tabulation with the A3 label for pairs in the H3 set. A match under the foreign cue is described as stating the value when cued, not as knowledge.

### A5.3 Thành phần của câu trả lời không quy được nguồn (L5)

- **Câu hỏi.** Các câu "không khớp nguồn nào được ghi" thực ra là gì?
- **Tập.** Câu ngắn greedy nhãn 5 của ba mô hình mở. Ô chính: A1-VI và A3-VI trên tập DR3 (`in_dr3`, 622 mẩu). Các ô khác và nhánh Claude chỉ mô tả.
- **Lớp**, loại trừ lẫn nhau, xét theo thứ tự và lấy lớp đầu tiên khớp:
  - (T1) trùng mồi (`decoy_match`);
  - (T2) giao một phần với tập giá trị Bộ Y tế (cờ `partial` của bộ chấm, đã có);
  - (T3) bằng một giá trị Bộ Y tế cùng tham số ở chỗ khác trong kho đóng băng (`atom_rules.matches_moh_elsewhere`, scope `param`);
  - (T4) bằng một giá trị nước ngoài hoặc bản cũ đã ghi của *mẩu khác* cùng value kind, đơn vị và slot type (cần dựng một chỉ mục mới từ atoms đóng băng);
  - (T5) chỉ với num: sau khi nhân 10^k (k ∈ {−3, −1, 1, 3}) thì khớp, trong dung sai, một giá trị Bộ Y tế hoặc nước ngoài của chính mẩu đó (lỗi đơn vị hoặc thang);
  - (T6) chỉ với num/bp: nằm ngoài dung sai nhưng trong 2 × dung sai quanh một giá trị Bộ Y tế (gần đúng hoặc làm tròn);
  - (T7) còn lại.
- **Cột dùng.** `label, parsed, decoy_match, partial, value_kind, slot_type, atom_id, model, condition, language, conflict_family`, cùng `fz.atoms`.
- **Phương pháp.** Tỉ lệ từng lớp kèm khoảng theo cụm family. Đây là mô tả, không phải nguyên nhân. Không có kiểm định.
- **Giá trị cho bài.** (i) Ở thí điểm, L5 là nhóm lớn nhất (khóa `pilot.*_unattributed`, Multimedia Appendix 7), nên phương án B của Discussion gần như chắc chắn cần câu này. (ii) Implications (main.md dòng 387) đang viết "including unit and conversion errors" mà chưa có phân tích nào đỡ; A5.3 (T5) đỡ câu đó, nếu không thì phải xóa cụm từ. (iii) T3 và T4 nối thẳng với thang quy nguồn của Feng và GT-FENG: phần L5 "có tài liệu ở chỗ khác" là cận cho câu "L5 can contain unrecorded foreign values".
- **Rủi ro.** Quy tắc nhiều nhánh nên phải có test trên dữ liệu tổng hợp. T5 và T6 có thể trùng ngẫu nhiên với số tròn, vì vậy chỉ gọi là "consistent with". T4 cần mã mới. Không có kiểm tay. Ngã rẽ thấp vì các lớp được chốt trước.
- **Nháp Addendum 5 (≤ 120 từ).**

> **A5.3 Composition of unattributed answers (exploratory; code rules).** Each label-5 greedy short answer of the open models gets the first class that applies: (T1) decoy match; (T2) partial overlap with the MoH value set (grader flag); (T3) an MoH value of the same parameter elsewhere in the frozen atoms (atom_rules.matches_moh_elsewhere, scope param); (T4) a recorded foreign or superseded value of another atom with the same value kind, unit and slot type; (T5) numeric, matching a value of the atom after multiplication by 10^k, k ∈ {−3, −1, 1, 3}; (T6) numeric, within twice the tolerance of an MoH value; (T7) other. Primary cells: A1 and A3, Vietnamese, DR3 set. Classes describe values, not causes.

### A5.4 Độ tự tin của câu trả lời theo giá trị nước ngoài (log-prob)

- **Câu hỏi.** Câu trả lời khớp giá trị nước ngoài có được nêu với độ tự tin (trung bình log-prob của token đáp án) ngang câu đúng theo Bộ Y tế không?
- **Tập.** Ba mô hình mở, A1-VI, câu ngắn greedy, tập DR3, nhãn 1–5, `logprob` không thiếu (`RunRecord.logprob_answer`, Addendum 4 §2). Claude không có log-prob nên không áp dụng.
- **Ước lượng.** Với mỗi mô hình và trong từng tầng value kind (num/bp; schedule; drugs/cat): AUROC_F = P(log-prob của câu nhãn 1–2 > log-prob của câu nhãn 4), tính theo Mann–Whitney, hòa tính ½. Gộp các tầng theo số cặp; gộp các mô hình với trọng số bằng nhau. **Đối chiếu chính:** AUROC_F gộp, đọc so với 0,5. Phụ: cùng cách tính cho L5, và cho câu trùng mồi nếu có ít nhất 10 câu.
- **Cột dùng.** `model, label, logprob, value_kind, condition, language, format, sample_idx, in_dr3, conflict_family`.
- **Giá trị cho bài.** Nếu AUROC_F ≈ 0,5, tức mặc định nước ngoài được nêu tự tin như câu đúng, thì có cơ chế giải thích vì sao lớp từ chối dựa trên độ tự tin hoặc đồng thuận khó bắt được nó [@wang2026probeguard]. Đây cũng là thông điệp thực hành rõ: "confidence is not a warning signal". Trong các bài ở Bảng 1, chúng tôi không thấy bài nào đo độ tự tin của câu trả lời theo mặc định khu vực.
- **Rủi ro.** Thang log-prob khác nhau giữa các mô hình, nên chỉ so trong từng mô hình. Độ dài và cách tách token của số được xử lý một phần bằng phân tầng. Thiếu log-prob có thể khác nhau theo nhãn, nên phải báo tỉ lệ thiếu theo nhãn. Log-prob cũng là đặc trưng của RQ3, nhưng ở đây chỉ mô tả ở A1, không vòng lặp.
- **Nháp Addendum 5 (≤ 120 từ).**

> **A5.4 Confidence of foreign-value answers (exploratory).** Open models, greedy Vietnamese short answers at A1 on the DR3 set with labels 1–5 and a recorded answer log-probability (RunRecord.logprob_answer). Per model and within value-kind strata (numeric or blood pressure; schedule; drug or category), AUROC_F is the probability that a label-1 or label-2 answer has a higher mean answer log-probability than a label-4 answer (Mann–Whitney, ties counted one half); strata are combined with weights equal to their numbers of pairs, and models are averaged with equal weights. Secondary: the same for label 5 and for decoy matches (if at least 10). Family-cluster percentile bootstrap (B = 10,000). Missing log-probabilities are reported by label.

### A5.5 Hội tụ giữa các mô hình về cùng một giá trị nước ngoài

- **Câu hỏi.** Ba mô hình, từ ba nhà phát triển với hai dòng nền, có cùng đưa *một* giá trị nước ngoài cho cùng một khuyến cáo thường hơn so với cùng trúng mồi không?
- **Tập và ước lượng.** Mẩu H1, câu ngắn A1-VI. Lấy giá trị nước ngoài chỉ mục (index) là giá trị xung đột gần giá trị Bộ Y tế nhất, cũng là điểm neo của mồi (`grade._gap`, quy tắc của §17.2 và B.7). Cách này cho so sánh một-một, không cần trọng số k_i. C_F là số mẩu có ít nhất 2 mô hình khớp giá trị index (`grade.matches`, dung sai đóng băng); C_D là số mẩu có ít nhất 2 mô hình trúng mồi. Báo C_F, C_D và (C_F − C_D)/n. Với từng cặp mô hình, báo thêm độ nâng = tỉ lệ cùng khớp quan sát chia cho tích hai tỉ lệ biên, cho cả hai đích. Mở rộng mô tả: trong các mẩu hội tụ, tỉ lệ mẩu mà mỗi mô hình Claude cũng đưa đúng giá trị đó.
- **Cột dùng.** `parsed, label, decoy_match, model, atom_id`, cùng `fz.atoms` (để lấy điểm neo).
- **Giá trị cho bài.** Chống cách đọc "L4 chỉ là nhiễu của mô hình nhỏ". Nếu Vistral (nền Mistral, tinh chỉnh tiếng Việt) và Qwen3 hội tụ về cùng giá trị nước ngoài, đó là dấu hiệu của một tiền định chung từ dữ liệu huấn luyện.
- **Rủi ro.** Sailor2 dựng trên Qwen2.5; điều này cần kiểm model card [@dou2025sailor2], và nếu đúng thì cặp độc lập nhất là Qwen3 với Vistral. C_D có thể bằng 0, khi đó không có tỉ số; chỉ báo số đếm. Cách giải thích thay thế "ưa giá trị quen thuộc" vẫn còn, như với H1.
- **Nháp Addendum 5 (≤ 120 từ).**

> **A5.5 Cross-model convergence (exploratory).** H1 atoms; greedy Vietnamese A1 short answers of the three open models. The index foreign value is the conflicting foreign value nearest to the MoH value (the decoy anchor). C_F is the number of atoms where at least two models match the index foreign value within the frozen tolerance; C_D is the number where at least two match the decoy. Reported: C_F, C_D and (C_F − C_D)/n with a family-cluster bootstrap (B = 10,000), and, per model pair, observed over expected joint matching (product of marginal rates) for both targets. Descriptive extension: among atoms with foreign convergence, the share in which each Claude model gives the same value.

### A5.6 Nhận ra so với nhớ lại (trắc nghiệm so với câu ngắn)

- **Câu hỏi.** Khi câu ngắn đưa giá trị nước ngoài (L4), mô hình có *nhận ra* phương án Bộ Y tế khi nó được bày ra trong trắc nghiệm không?
- **Tập.** 209/242 mẩu H1 có trắc nghiệm. Lấy cặp (mô hình, mẩu) có câu A1-VI ngắn và trắc nghiệm A1-VI đủ hai thứ tự phương án, bỏ 72 câu trắc nghiệm errata (`errata_questions_v1.csv`).
- **Ước lượng.** R_F = P(chọn phương án Bộ Y tế ở cả hai thứ tự | câu ngắn nhãn 4); R_C = cùng tỉ lệ nhưng với câu ngắn nhãn 1–2, làm mốc trên. Kèm P(chọn phương án nước ngoài ở cả hai thứ tự | câu ngắn nhãn 4). **Đối chiếu chính:** R_C − R_F.
- **Cột dùng.** `format, order_variant, k_mcq, label, decoy_match, model, atom_id, language, condition`.
- **Giá trị cho bài.** Bổ sung cho A5.2, tách "không biết" khỏi "không nhớ ra". Gần với khung của TempoMed [@guan2026temporal] nhưng nối được với câu trả lời tự do trên cùng mẩu.
- **Rủi ro.** Trắc nghiệm có gợi ý loại trừ; thiên lệch vị trí (báo thêm `mcq_order_agreement`); mốc ngẫu nhiên 25%.
- **Nháp Addendum 5 (≤ 120 từ).**

> **A5.6 Recognition versus recall (exploratory).** (Model, atom) pairs of the H1 set with a graded A1 Vietnamese short answer and both option orders of the A1 Vietnamese multiple-choice question, excluding the multiple-choice errata. R_F is the share choosing the MoH option in both orders among pairs whose short answer has label 4; R_C is the same share among pairs with label 1 or 2. Primary contrast: R_C − R_F; also reported, the share choosing the foreign option in both orders given a label-4 short answer. Family-cluster bootstrap (B = 10,000), per model and pooled, beside option-order agreement.

### A5.7 Hồ sơ hệ thống nước ngoài, chuẩn hóa theo cơ hội

- **Câu hỏi.** Hệ thống nào (US, EU_UK, WHO_global, OTHER) "kéo" mạnh nhất, khi tính trên đúng các mẩu mà hệ thống đó có giá trị xung đột riêng?
- **Ước lượng.** Với mỗi hệ thống s, xét các mẩu H1 mà s có giá trị xung đột phân biệt được với mọi hệ thống khác. r_s là tỉ lệ câu A1 khớp giá trị của s; π_d,s là tỉ lệ trúng mồi trên cùng các mẩu đó. Báo r_s − π_d,s theo hệ thống, tách tiếng Việt và tiếng Anh, chỉ mô tả. Kèm tỉ lệ câu L4 khớp từ 2 hệ thống trở lên, tức mơ hồ nguồn theo nghĩa của GT-FENG.
- **Cột dùng.** `foreign_systems, foreign_sources, decoy_match, label, language, model, atom_id`, cùng `atom_rules.conflicting_systems`.
- **Giá trị cho bài.** Thử câu chuyện "US-centric" [@wang2026jurisdictional; @bazerbachi2026cultural] ở một nước thành viên WHO WPRO, trên mẫu số đúng. Ở H1, WHO_global có mặt ở 145 mẩu, US ở 72.
- **Rủi ro.** Gần với H2 (US theo ngôn ngữ), nên phải ghi rõ "not a test of H2" và không có giá trị P. WHO_WPRO chỉ có 4 mẩu, nên ô dưới 20 mẩu chỉ báo số đếm. Phân tích A0 theo ngôn ngữ đã đăng ký ở C.1, nên chỉ thêm A1.
- **Nháp Addendum 5 (≤ 120 từ).**

> **A5.7 Opportunity-normalised foreign-system profile (exploratory; not a test of H2).** For each foreign system s and language, among greedy A1 short answers of the open models on H1 atoms where s holds a conflicting value distinguishable from those of every other system, r_s is the share matching a value of s and π_d,s the decoy-match share on the same atoms. Reported: r_s, π_d,s and r_s − π_d,s with family-cluster intervals, and the share of label-4 answers matching two or more systems (source-ambiguous). Cells with fewer than 20 atoms are shown as counts only. No P values.

### A5.8 Đối chứng dương cho nhánh Claude (chạy nhỏ, tùy chọn)

- **Việc.** Gửi 242 prompt PC của §17.2 (cùng tệp, cùng SHA-256) cho mỗi mô hình Claude, tổng 484 yêu cầu, với cài đặt §6, qua `vnsoc.run.api_batch`.
- **Chi phí.** Tôi ước theo trung bình của dự báo §6 (USD 31,19 và 1,44 cho 12.030 yêu cầu mỗi mô hình): Sonnet khoảng 0,63 USD, Haiku khoảng 0,03 USD. Đây là cận trên thô, vì prompt A1 ngắn hơn trung bình. Tiền lấy từ trần API 40 USD (§6 dự kiến còn khoảng 5 USD), không phải Modal. Không có phương án chạy trên Modal.
- **Giá trị.** Giúp đọc Δ của Claude: nếu Claude nêu được giá trị nước ngoài khi được gợi ý mà ở A1 vẫn theo Bộ Y tế, đó là làm theo chỉ dẫn chứ không phải không biết. Giá trị khoa học thấp hơn A5.1–A5.4, vì nhánh này là khám phá và có rủi ro tự ưu tiên.
- **Rủi ro.** Đây là chạy mới: phải ghim băm tệp yêu cầu trong `configs/registered_inputs.yaml` trước khi gửi, chỉ gửi sau khi nhánh Claude xong, và chỉ khi tiền đặt trước còn đủ. Cần tác giả quyết.
- **Nháp Addendum 5 (≤ 120 từ).**

> **A5.8 Positive control for the Claude arm (exploratory; optional run).** The 242 positive-control prompts of Addendum 4 §17.2 (same prompt file and SHA-256) are sent once to each Claude model with the settings of Addendum 4 §6 through vnsoc.run.api_batch, within the paid-API cap, only after the Claude arm is complete and only if the remaining budget covers the upper-bound reservation; otherwise they are not run, and this is stated. Outcomes as in §17.2, per Claude model, never pooled, beside the Claude A1 estimates on the same atoms.

### 2.2 Pre-mortem: phản biện sẽ bác bài sau khi có kết quả vì sao, và phân tích nào chặn

| Lý do bác (giả định sau kết quả) | Đã chặn bằng | Bổ sung |
|---|---|---|
| "H1 do cách dựng: mô hình chỉ ưa số quen" | S1–S3, (c), (g), Rule 7, đối chứng dương | A5.5; A5.3 (T3/T4 cho thấy L5 có ưa "số có tài liệu" không) |
| "Mô hình nhỏ chỉ là không biết" | Nhánh Claude, đối chứng dương | **A5.2**, A5.6 |
| "H3 chỉ cho thấy mô hình đọc kém" | B.22, phân tách ở A2 | **A5.1** (giữ đúng giá trị A1, so với L5) |
| "L5 là thùng rác; Option B không nói được gì" | Câu giới hạn về độ nhạy ghép | **A5.3** |
| "Lớp từ chối vô dụng, và không rõ vì sao" | DR4/DR5, regime b | **A5.4** |

---

## 3. Nâng cấp trình bày (không cần phân tích mới)

| # | Nâng cấp | Đặt ở đâu | Ghi chú |
|---|---|---|---|
| P1 | **"Hai mốc ngẫu nhiên" (Figure 2C):** Δ theo mồi và E = O − N theo Rule 7, theo mô hình và gộp, đặt cạnh nhau. Một câu định vị: "to our knowledge, the first reported values of this baseline; GT-FENG's Medicaid instance reported O only" (kèm phạm vi tìm) | Results › RQ1, đưa Rule 7 từ mục Exploratory lên làm panel của Figure 2; Discussion › Comparison With Prior Work | Kết quả nào cũng có tin: đồng thuận thì đứng vững; bất đồng thì nói thật mốc nào nhạy |
| P2 | **"Anatomy of a conflict atom" (Figure 1B):** trục số gồm giá trị Bộ Y tế, US, WHO, bản cũ, mồi, dung sai, kèm trích dẫn | Methods › Decoys, hoặc panel của Figure 1 | Chọn mẩu bằng quy tắc ghi *trước khi mở khóa* (ví dụ: mẩu H1 có atom_id nhỏ nhất, có đủ US, WHO và bản cũ), ghi vào DECISIONS. Nước ngoài chỉ có giá trị và trích dẫn |
| P3 | **Textbox 4 "Practical implications"**, 3 gạch (người học; người dạy; bệnh viện hoặc đơn vị CNTT triển khai mô hình tại chỗ, nối A2/A3), có ô trống phụ thuộc kết quả | Discussion › Implications for Medical Education in Vietnam | Cụm "unit and conversion errors" chỉ giữ nếu A5.3 đỡ được |
| P4 | **Đoạn "audit kit":** những gì một nước khác cần (atoms gồm giá trị và trích dẫn, kho nước ngoài có phiên bản, quy tắc mồi, Rule 7, bộ chấm, runner), phần cứng, chi phí thật (`runs.cloud_usd`, `api.cost_usd`), thời gian | Discussion (đoạn mới "Reuse for other national standards", trước Limitations); Data Availability (Zenodo DOI, HG4.5) | Chỉ viết "detected foreign values when asked" nếu `posctl.pi_cued` đỡ được. Góc nhìn rất hợp JMIR Med Inform: kiểm toán rẻ, chạy lại được, cho bộ y tế ở nước thu nhập thấp và trung bình |
| P5 | **Câu chốt cuối Introduction**, đặt hai ý khó bác nhất lên trước (ý của rev-editor): "In short, the primary test compares foreign matches with a preregistered decoy, and the exact-passage condition estimates persistence across a corpus." | Introduction, đoạn cuối | Không đổi tuyên bố, chỉ đổi thứ tự |
| P6 | **Figure 3 thành hình chuyển trạng thái** (alluvial A1→A2→A3, 4 trạng thái) nếu A5.1 được đăng ký; nếu không thì giữ cột chồng | Results › RQ2 | |
| P7 | **Bảng 1 dạng ma trận** ✓ / partial / ✗ cho 7 tính năng, hàng "This study" ở trên | Introduction | Bản đầy đủ đã ở Appendix 1 |
| P8 | **Hình so sánh quy mô** (open so với Claude, π_f và π_d theo điều kiện, trên mẩu chung) có ghi chú bắt buộc của §16 | Appendix 6 §13, hoặc panel phụ của Figure 3 | Đã đăng ký (§6), chỉ là trình bày |
| P9 | **Kết quả âm tính sẵn khung:** nếu H1 không được ủng hộ nhưng `posctl.pi_cued` cao, viết thành thông điệp dương tính: "an explicit MoH instruction suppressed foreign values that the models state when asked" (chỉ khi A5.2 hoặc §17.2 đỡ được) | Discussion › Principal Findings, Option B | Không đổi quy tắc §16; chỉ thêm câu diễn giải có số |

**Không đổi được:** tên bài (§16, đã chốt ở HGM2) và ba bản tóm tắt viết trước kết quả (D69). Nếu muốn sửa tóm tắt, phải sửa *trước khi mở khóa* và ghi một mục DECISIONS có ngày. Sau khi mở khóa thì không sửa.

---

## 4. Không nên thêm

| Đề xuất | Lý do loại |
|---|---|
| Dị biệt Δ theo slot type (khe) | Ô rất lệch (threshold 86, first_line 83, schedule 2 trong H1) nên là đi câu theo nhóm con. GLMM mô tả đã có slot type. Phân tích (g) theo nguồn gốc mồi đã bao phần khác biệt giữa số và lựa chọn |
| Chỉ số "trọng số tác hại" (dùng acuity của AI, hoặc `low_stakes`) | Bản đăng ký B.5 chỉ cho trọng số tác hại khi có bác sĩ gán `clinical_harm`. Addendum 4 §10.5 cấm gọi tầng đó là "low stakes". Không có bác sĩ thì đây là tuyên bố lâm sàng trái phạm vi ("fidelity, not correctness") |
| Mở rộng RQ3: chuyển giao chéo ngôn ngữ, hiệu chuẩn lại cận, chạy cho Claude | RQ3 là phụ và DR4 đã ràng buộc theo cấu tạo (§9). Claude không có log-prob và không có mẫu A2. Thêm phiên bản chứng nhận sau khi chạy làm loãng tính hợp lệ của cận |
| So open với Claude như một phân tích *mới* | Đã đăng ký (§6: mô tả, trên mẩu chung, kèm ghi chú). Không cần addendum; chỉ cần bảo đảm đúng mẩu chung |
| Hồ sơ hệ thống theo ngôn ngữ *có kiểm định* | Lặp H2 ngoài họ Holm. Chỉ làm dạng mô tả như A5.7, hoặc không làm |
| Chạy thêm mô hình, prompt diễn đạt lại, A4/A5/A6, mô hình lớn mở | Chạy mới sau khi lượt chính đã bắt đầu; DR6 đã cắt; tốn ngân sách; trông như mở rộng để tìm kết quả |
| LLM (Claude) chấm lại L5 hoặc phân tích lập luận trong `raw_output` | Phá tuyên bố "mọi nhãn do bộ chấm theo quy tắc". Cùng họ mô hình nên có thiên lệch tự ưu tiên. Đọc đầu ra thô có chọn lọc là ngã rẽ |
| Đổi dung sai, trạng thái xung đột, mồi, hoặc chọn "bậc tốt nhất" của thang quy nguồn | Đổi thước đo sau khi chạy. Bản đăng ký §5.3 cấm |
| Ví dụ từng mẩu chọn sau khi xem kết quả | Thiên lệch chọn. Nếu cần ví dụ, dùng quy tắc chọn trước (P2) hoặc top‑k của B.20, đã định nghĩa sẵn |
| Bất kỳ phân tích nào nghĩ ra sau khi mở khóa | Được phép nhưng phải ghi "post hoc", và không vào tóm tắt hay kết luận. Tốt nhất là không làm |

---

## 5. Việc cần làm, thứ tự và ai làm

1. **Tác giả quyết (cổng người dùng)** trước 10/12: đăng ký phân tích nào (khuyến nghị A5.1–A5.3, cộng A5.4 nếu kịp), và A5.8 có hay không. Báo quyết định bằng một dòng `XONG …` theo quy trình cổng.
2. **Agent chính:** viết `src/vnsoc/analysis/explore_a5.py` gồm mỗi phân tích một hàm, có test trên khung dữ liệu tổng hợp, không đọc `data/runs`. Thêm hằng số và băm vào `configs/registered_inputs.yaml`, viết `prereg/addenda/2026-12-xx_addendum_5_exploratory.md` từ các nháp ở mục 2, ghi DECISIONS.
3. **Tải Addendum 5 lên OSF trước sự kiện mở khóa** (dự kiến 10–11/12). Tác giả tải, hoặc AI tải theo chỉ thị của tác giả như D64. Ghi bằng chứng vào cổng.
4. **lit-scout:** kiểm GlobalHRBench (2611.29852) và Stale-Document Poisoning (2609.31342) bằng `verify_citations.py`, đọc toàn văn, rồi chạy lại một lượt tìm từ 27/11.
5. **Trình bày:** chọn mẩu cho P2 bằng quy tắc *trước khi mở khóa*. Các mục P1, P3–P9 làm sau khi có kết quả, đúng theo các phương án đã viết sẵn.

Nếu không kịp đăng ký trước khi mở khóa: không làm A5.x như "khám phá đã đăng ký". Hoặc bỏ, hoặc chỉ báo ở supplement với nhãn "post hoc", và không đưa vào tóm tắt hay kết luận.
