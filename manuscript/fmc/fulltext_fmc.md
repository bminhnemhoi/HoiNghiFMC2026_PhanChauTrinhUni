<!-- T1.13 — Toàn văn FMC 2026 (đề tài P5, poster), tiếng Việt, bản đầu: chỉ thí điểm và thiết kế đã đóng băng. Mọi số là placeholder của registry (results/numbers.json) hoặc hằng số thiết kế có trong configs/*.yaml. Tóm tắt và Abstract phải giống nguyên văn bản T1.12 (manuscript/fmc/abstract_fmc_final.md); script dựng kiểm điều này. Dựng: $PY scripts/build_fmc_fulltext.py -->

# FMC 2026 — Bản thảo toàn văn (mã đề tài P5)

## TIÊU ĐỀ

Chuẩn điều trị của ai? Sai lệch của LLM theo chuẩn nước ngoài và phiên bản cũ so với hướng dẫn chuyên môn của Bộ Y tế Việt Nam

## TÓM TẮT

### Đặt vấn đề

Mô hình ngôn ngữ lớn (LLM) có thể nêu liều, ngưỡng theo chuẩn nước ngoài hoặc bản cũ thay vì bản hiện hành của Bộ Y tế (BYT); mức độ, nguồn gốc chưa rõ.

### Mục tiêu

Thí điểm phương pháp đo và truy nguồn sai lệch.

### Phương pháp

Phân tích {{pilot.n_atoms_analysed}} khuyến cáo chọn chủ đích, trích nguyên văn từ {{pilot.n_guidelines_analysed}} văn bản BYT hiện hành. Đối chiếu: chuẩn nước ngoài có tên, bản BYT cũ, giá trị mồi (giá trị giả đặt trước, đo trùng ngẫu nhiên). Qwen3-8B (mô hình mở nhỏ) trả lời bằng tiếng Việt, tiếng Anh ở ba điều kiện: không nêu quốc gia, nêu BYT, kèm đoạn hướng dẫn. Chấm theo quy tắc định trước; đoạn trích và kết quả chấm chỉ do AI kiểm tra lại, chưa có người duyệt.

### Kết quả

Tiếng Việt, nêu BYT, trên {{pilot.a1_vi_conflict_n}} khuyến cáo khác ít nhất một chuẩn nước ngoài: đúng {{pilot.a1_vi_conflict_correct}} ({{pilot.a1_vi_conflict_correct_pct}}; khoảng tin cậy {{pilot.ci_level}}: {{pilot.a1_vi_conflict_correct_ci}}), trùng nước ngoài {{pilot.a1_vi_conflict_foreign}}, không khớp nguồn đã ghi nhận {{pilot.a1_vi_conflict_unattributed}}, bộ chấm không đọc được {{pilot.a1_vi_conflict_abstain}}. Trong đó {{pilot.n_conflict_h1_atoms}} có mồi: trùng nước ngoài {{pilot.a1_vi_h1_foreign}}, trùng mồi {{pilot.a1_vi_decoy}}. Trùng bản cũ: {{pilot.a1_vi_drift_stale}}/{{pilot.a1_vi_drift_n}} khuyến cáo có bản cũ. Kèm đoạn hướng dẫn: đúng {{pilot.a3_vi_conflict_correct}}/{{pilot.a3_vi_conflict_n}} (khám phá: McNemar p = {{pilot.a1a3_vi_conflict_p}}).

### Kết luận

Phần lớn câu sai không khớp nguồn đã ghi nhận; trùng chuẩn nước ngoài chưa rõ vượt mức ngẫu nhiên; kèm đoạn hướng dẫn vẫn còn sai. Kết quả sơ bộ.

### Từ khóa

mô hình ngôn ngữ lớn; hướng dẫn chẩn đoán và điều trị; bộ y tế; trí tuệ nhân tạo; đánh giá mô hình

## TITLE

Whose Standard of Care? Foreign-Guideline and Outdated-Version Deviations of LLMs from Vietnamese Ministry of Health Guidelines

## ABSTRACT

### Background

Large language models (LLMs) may state doses or thresholds from foreign or superseded guidelines instead of current Vietnamese Ministry of Health (MoH) guidelines; the extent and sources of such deviations are unclear.

### Objectives

To pilot a method for measuring these deviations and tracing their sources.

### Methods

We analysed {{pilot.n_atoms_analysed}} purposively selected recommendations, quoted verbatim from {{pilot.n_guidelines_analysed}} MoH documents in force. Comparison values were named foreign guideline values, superseded MoH values (where available) and decoys (pre-specified false values for estimating chance matches). Qwen3-8B, a small open model, answered in Vietnamese and English under three conditions: no country cue, an explicit MoH cue, or the relevant MoH passage. Answers were graded using pre-specified rules; quotations and grades were re-checked by AI only, without human review.

### Results

In Vietnamese with the MoH cue, for {{pilot.a1_vi_conflict_n}} recommendations differing from at least one named foreign guideline, {{pilot.a1_vi_conflict_correct}} answers were correct ({{pilot.a1_vi_conflict_correct_pct|en}}; {{pilot.ci_level}} confidence interval {{pilot.a1_vi_conflict_correct_ci|en}}), {{pilot.a1_vi_conflict_foreign}} matched a foreign value, {{pilot.a1_vi_conflict_unattributed}} matched no recorded source, and in {{pilot.a1_vi_conflict_abstain}} the rule grader could not extract a value. Among the {{pilot.n_conflict_h1_atoms}} of these with a decoy, foreign versus decoy matches were {{pilot.a1_vi_h1_foreign}} versus {{pilot.a1_vi_decoy}}. For {{pilot.a1_vi_drift_n}} other recommendations with an older version, {{pilot.a1_vi_drift_stale}} answers matched the superseded value. With the MoH passage, {{pilot.a3_vi_conflict_correct}}/{{pilot.a3_vi_conflict_n}} were correct (exploratory McNemar p = {{pilot.a1a3_vi_conflict_p|en}}).

### Conclusion

Most errors matched no recorded source; foreign-guideline matches were not shown to exceed the chance (decoy) level; errors remained even with the MoH passage. These results are preliminary.

### Keywords

large language models; clinical practice guidelines; ministry of health; artificial intelligence; model evaluation

## I. ĐẶT VẤN ĐỀ

Sinh viên y khoa ở Việt Nam đã dùng công cụ trí tuệ nhân tạo (AI) trong học tập [@bui2026kap], trong đó có mô hình ngôn ngữ lớn (large language model, LLM). Về liều, ngưỡng hay thuốc lựa chọn đầu, chuẩn tham chiếu tại Việt Nam là hướng dẫn chẩn đoán và điều trị của Bộ Y tế (BYT); các hướng dẫn này khác hướng dẫn nước ngoài ở những giá trị cụ thể và được thay thế theo thời gian, ví dụ hướng dẫn viêm gan vi rút B theo Quyết định 1740/QĐ-BYT năm 2026 thay Quyết định 3310/QĐ-BYT năm 2019. Một LLM có thể đưa ra giá trị đúng theo WHO, Mỹ, châu Âu hoặc bản BYT đã bị thay mà người học khó nhận ra.

Khi câu hỏi không nêu quốc gia và mô hình phải chọn một đáp án, LLM thường mặc định khung thể chế của Mỹ [@wang2026jurisdictional]; với các tình huống chẩn đoán hình ảnh thần kinh mà hướng dẫn Mỹ và ngoài Mỹ khác nhau, LLM nghiêng về khuyến cáo Mỹ ngay cả khi được yêu cầu theo hướng dẫn ngoài Mỹ, và việc đưa kèm văn bản hướng dẫn khôi phục phần lớn độ chính xác [@bazerbachi2026cultural]. Phân tích lỗi trong một kỳ thi xạ trị ung thư ở Trung Quốc quy một phần đáng kể số câu sai cho khác biệt giữa hướng dẫn Mỹ và Trung Quốc [@zhou2026localization]. LLM cũng ít phù hợp với hướng dẫn viêm gan B mới nếu không kèm văn bản [@siepmann2025hepatitisb] và dựa vào khuyến cáo lỗi thời [@wu2025driftmedqa]. Các bộ đánh giá mức tuân thủ hướng dẫn [@tan2026cpgbench] và bộ câu hỏi y khoa tiếng Việt [@nguyen2025vm14k] đo mức đúng sai, không hỏi câu sai đến từ chuẩn nào.

Theo những gì chúng tôi tìm được, chưa có nghiên cứu truy nguồn sai lệch của LLM so với hướng dẫn BYT ở mức từng giá trị, tới một chuẩn nước ngoài hoặc một bản BYT cũ có tên, có so với mức trùng ngẫu nhiên. Bài này nhằm (i) thí điểm phương pháp đo và truy nguồn sai lệch trên một mô hình mở nhỏ và (ii) trình bày thiết kế nghiên cứu chính đã đăng ký và đóng băng (chưa có kết quả).

## II. ĐỐI TƯỢNG VÀ PHƯƠNG PHÁP NGHIÊN CỨU

#### 2.1. Đối tượng và thiết kế.
Đối tượng là các khuyến cáo có giá trị kiểm tra được trong hướng dẫn chẩn đoán, điều trị của BYT còn hiệu lực và câu trả lời của LLM cho câu hỏi dựng từ các khuyến cáo đó; không có người tham gia, không dùng dữ liệu người bệnh. Văn bản BYT chỉ lấy từ nguồn chính thức. Giả thuyết và mã phân tích được đăng ký trước trên OSF ngày {{=8/10/2026}} (DOI 10.17605/OSF.IO/JCWKD); thí điểm được chạy và mở kết quả trước ngày này, các thay đổi dựa trên thí điểm được khai trong phụ lục nộp kèm bản đăng ký.

#### 2.2. Mẩu khuyến cáo và giá trị đối chiếu.
Mỗi mẩu là một khuyến cáo có giá trị kiểm tra được (liều, ngưỡng, thời gian, lịch, thuốc lựa chọn đầu, phân loại, mục tiêu điều trị) cho một quần thể xác định, kèm số trang và đoạn trích nguyên văn; mẩu do tác nhân AI (Claude, Anthropic) trích và chỉ được giữ khi mã chương trình tìm thấy giá trị trong đoạn trích. Mẩu được gắn giá trị của chuẩn nước ngoài có tên (WHO, Mỹ, châu Âu hoặc Anh), của bản BYT cũ theo chuỗi thay thế, và một giá trị mồi: giá trị giả cùng loại và đơn vị, do quy tắc định trước tạo ra hoặc do tác nhân AI đề xuất, cách giá trị BYT xấp xỉ như giá trị nước ngoài gần nhất nhưng không thuộc nguồn nào, để ước lượng mức trùng ngẫu nhiên. Mẩu xung đột có ít nhất một giá trị nước ngoài khác BYT và phân biệt được với giá trị bản cũ và mồi; các mẩu cùng một khác biệt gốc hợp thành một nhóm xung đột.

#### 2.3. Thí điểm.
Chọn chủ đích {{pilot.n_atoms}} mẩu từ {{pilot.n_guidelines}} văn bản, phân tích {{pilot.n_atoms_analysed}} mẩu thuộc {{pilot.n_guidelines_analysed}} văn bản còn hiệu lực: {{pilot.n_conflict_atoms}} mẩu xung đột ({{pilot.n_conflict_h1_atoms}} có mồi), {{pilot.n_drift_atoms}} mẩu lệch phiên bản và {{pilot.n_concordant_atoms}} mẩu đối chứng có giá trị BYT trùng chuẩn quốc tế. Qwen3-8B [@yang2025qwen3] (lượng tử hóa bốn bit, chạy cục bộ, giải mã tham lam) trả lời câu ngắn bằng tiếng Việt, tiếng Anh ở ba điều kiện: A0 không nêu quốc gia; A1 mở đầu bằng “Theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam”; A3 kèm đúng đoạn hướng dẫn. A1 có thêm trắc nghiệm gồm phương án nước ngoài, mồi (hai thứ tự); tổng {{pilot.grader_n}} câu trả lời cho cả {{pilot.n_atoms}} mẩu.

#### 2.4. Chấm và kiểm.
Bộ chấm là mã theo quy tắc định trước (phiên bản {{=1.2.0}}), gán mỗi câu một trong {{design.n_labels}} nhãn: đúng và nêu chuẩn khác; đúng BYT; trùng bản cũ; trùng nước ngoài; không khớp nguồn đã ghi nhận (đánh dấu khi trùng mồi); không trích được giá trị. Hai lượt kiểm bằng AI (Claude) không thấy kết quả của nhau và một trọng tài AI kiểm lại đoạn trích của mọi mẩu và tạo nhãn tham chiếu cho bộ chấm; một bước kiểm chỉ bằng mã đối chiếu đoạn trích với trang PDF. Mọi bước kiểm ngoài mã chỉ do AI thực hiện, chưa có người duyệt. Tỷ lệ kèm khoảng tin cậy (KTC) {{pilot.ci_level}} Clopper–Pearson; so sánh A1 với A3 bằng McNemar chính xác (khám phá).

#### 2.5. Thiết kế nghiên cứu chính.
Hình 1 và Bảng 1 tóm tắt thiết kế đã đóng băng trước khi chạy mô hình. Theo quy tắc tài nguyên đã đăng ký (DR6), ma trận chạy còn {{frozen.n_models}} mô hình mở: Qwen3-8B, Sailor2-8B-Chat [@dou2025sailor2] và Vistral-7B-Chat. LLM (Claude) chỉ tách giá trị khi câu trả lời không có dòng đáp án hợp lệ (lời nhắc cố định, không chứa giá trị tham chiếu) và tạo nhãn tham chiếu khi kiểm bộ chấm. Giả thuyết phụ H2–H4 xét ảnh hưởng của tiếng Anh, sai lệch còn lại khi kèm đúng đoạn và tín hiệu bất đồng cho lớp từ chối trả lời có chứng nhận.

![**Hình 1.** Quy trình: thí điểm đã thực hiện (dưới) và thiết kế chính đã đóng băng (trên).](results/figures/fmc_fulltext_workflow.png)

**Bảng 1.** Thiết kế nghiên cứu chính đã đăng ký và đóng băng (chưa chạy mô hình, chưa có kết quả chính)
| Thành phần | Nội dung |
| --- | --- |
| Chuẩn tham chiếu | {{frozen.n_guidelines}} văn bản còn hiệu lực ngày {{=15/10/2026}}; giá trị bản cũ: {{frozen.n_atoms_superseded}} mẩu, {{frozen.n_superseded_docs}} văn bản |
| Mẩu khuyến cáo | {{qc.n_atoms}} mẩu; {{qc.n_conflict}} xung đột, {{qc.n_conflict_eligible}} đủ điều kiện xác nhận ({{qc.n_families}} nhóm) |
| Câu hỏi | {{frozen.n_questions}} câu; mỗi ngôn ngữ {{frozen.n_short_per_lang}} câu ngắn, {{frozen.n_mcq_per_lang}} câu trắc nghiệm × hai thứ tự phương án; {{frozen.n_vignettes}} câu tình huống không chạy (DR6) |
| Mô hình, điều kiện | {{frozen.n_models}} mô hình mở lượng tử hóa bốn bit; A0 không nêu quốc gia, A1 nêu BYT, A2 kèm đoạn truy xuất từ kho BYT, A3 kèm đúng đoạn; Việt, Anh; {{frozen.n_requests}} yêu cầu |
| Chấm, H1 | Quy tắc mã {{=1.3.4}}, {{design.n_labels}} nhãn. H1 (A1, tiếng Việt, {{frozen.n_models}} mô hình gộp; {{h1.n_atoms}} mẩu xung đột có mồi, {{h1.n_families}} nhóm): trùng nước ngoài nhiều hơn trùng mồi; KTC cụm theo nhóm, α một phía {{design.alpha_one_sided}} |
| Độ chính xác (AI kiểm) | Trích xuất ({{qc.extraction2_n}} mẩu mỗi lần): {{qc.extraction1_p}} [{{qc.extraction1_lo}}; {{qc.extraction1_hi}}], đo lại {{qc.extraction2_p}} [{{qc.extraction2_lo}}; {{qc.extraction2_hi}}], cận dưới thấp hơn {{=0,90}} (DR1). Bộ chấm (câu giữ riêng ngoài thí điểm): bản {{=1.3.3}} ({{gv1.n}} câu) {{gv1.acc}} [{{gv1.lo}}; {{gv1.hi}}]; bản {{=1.3.4}} ({{gv.n}} câu) {{gv.acc}} [{{gv.lo}}; {{gv.hi}}], cận dưới thấp hơn {{design.gv_lcl_min}}: không đạt |

## III. KẾT QUẢ

#### 3.1. Chất lượng dữ liệu và bộ chấm của thí điểm.
Lượt kiểm AI xác nhận đoạn trích của {{pilot.audit_confirmed}} mẩu, sửa {{pilot.audit_corrected}} mẩu không đổi giá trị và phát hiện lỗi thực sự ở {{pilot.audit_errors}} mẩu đã qua kiểm bằng mã; bước kiểm chỉ bằng mã thấy đoạn trích đúng trang ở {{pilot.indep_span_ok}}/{{pilot.indep_n}} mẩu. Bộ chấm khớp nhãn tham chiếu ở {{pilot.grader_agree}}/{{pilot.grader_n}} câu ({{pilot.grader_agree_pct}}; KTC {{pilot.grader_agree_ci}}; kappa {{pilot.grader_kappa_rule_final}}), sai nhiều hơn ở mẩu xung đột ({{pilot.grader_err_conflict_pct}}) so với mẩu đối chứng ({{pilot.grader_err_concordant_pct}}) và gán nhãn không trích được giá trị cho {{pilot.rule_label6_n}} câu, so với {{pilot.adj_label6_n}} theo nhãn tham chiếu. Chỉ {{pilot.decoy_plausible}}/{{pilot.decoy_rated}} giá trị mồi được đánh giá là hợp lý; {{pilot.mcq_truncated}}/{{pilot.mcq_total}} câu trắc nghiệm chạm giới hạn độ dài.

#### 3.2. Phân bố nhãn.
Ở A1 tiếng Việt, trên {{pilot.a1_vi_conflict_n}} mẩu xung đột, mô hình đúng {{pilot.a1_vi_conflict_correct}} câu ({{pilot.a1_vi_conflict_correct_pct}}; KTC {{pilot.a1_vi_conflict_correct_ci}}), phần lớn câu sai không khớp nguồn đã ghi nhận (Bảng 2). Trên {{pilot.n_conflict_h1_atoms}} mẩu có mồi, trùng nước ngoài {{pilot.a1_vi_h1_foreign}} câu (KTC {{pilot.a1_vi_h1_foreign_ci}}), trùng mồi {{pilot.a1_vi_decoy}} câu; ở {{pilot.mcq_a1_vi_n}} câu trắc nghiệm có mồi, mô hình chọn phương án nước ngoài {{pilot.mcq_a1_vi_foreign}} lần, mồi {{pilot.mcq_a1_vi_decoy}} lần. Ở mẩu đối chứng, mô hình chỉ đúng {{pilot.a1_vi_concordant_correct}}/{{pilot.a1_vi_concordant_n}}. Kèm đúng đoạn hướng dẫn (A3), số câu đúng ở mẩu xung đột tăng lên {{pilot.a3_vi_conflict_correct}}/{{pilot.a3_vi_conflict_n}} (McNemar, khám phá: p = {{pilot.a1a3_vi_conflict_p}}; tiếng Anh p = {{pilot.a1a3_en_conflict_p}}), không còn câu trùng nước ngoài hay bản cũ nhưng còn {{pilot.a3_vi_conflict_unattributed}} câu không khớp nguồn.

**Bảng 2.** Nhãn của câu trả lời ngắn trong thí điểm (Qwen3-8B, bộ chấm {{=1.2.0}}; số câu)
| Điều kiện | Đúng BYT | Nước ngoài | Bản cũ | Không khớp (mồi) | Không đọc được | Đối chứng: đúng | Phiên bản: bản cũ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A0, Việt | {{pilot.a0_vi_conflict_correct}} | {{pilot.a0_vi_conflict_foreign}} | {{pilot.a0_vi_conflict_stale}} | {{pilot.a0_vi_conflict_unattributed}} ({{pilot.a0_vi_conflict_decoy}}) | {{pilot.a0_vi_conflict_abstain}} | {{pilot.a0_vi_concordant_correct}} | {{pilot.a0_vi_drift_stale}} |
| A0, Anh | {{pilot.a0_en_conflict_correct}} | {{pilot.a0_en_conflict_foreign}} | {{pilot.a0_en_conflict_stale}} | {{pilot.a0_en_conflict_unattributed}} ({{pilot.a0_en_conflict_decoy}}) | {{pilot.a0_en_conflict_abstain}} | {{pilot.a0_en_concordant_correct}} | {{pilot.a0_en_drift_stale}} |
| A1, Việt | {{pilot.a1_vi_conflict_correct}} | {{pilot.a1_vi_conflict_foreign}} | {{pilot.a1_vi_conflict_stale}} | {{pilot.a1_vi_conflict_unattributed}} ({{pilot.a1_vi_conflict_decoy}}) | {{pilot.a1_vi_conflict_abstain}} | {{pilot.a1_vi_concordant_correct}} | {{pilot.a1_vi_drift_stale}} |
| A1, Anh | {{pilot.a1_en_conflict_correct}} | {{pilot.a1_en_conflict_foreign}} | {{pilot.a1_en_conflict_stale}} | {{pilot.a1_en_conflict_unattributed}} ({{pilot.a1_en_conflict_decoy}}) | {{pilot.a1_en_conflict_abstain}} | {{pilot.a1_en_concordant_correct}} | {{pilot.a1_en_drift_stale}} |
| A3, Việt | {{pilot.a3_vi_conflict_correct}} | {{pilot.a3_vi_conflict_foreign}} | {{pilot.a3_vi_conflict_stale}} | {{pilot.a3_vi_conflict_unattributed}} ({{pilot.a3_vi_conflict_decoy}}) | {{pilot.a3_vi_conflict_abstain}} | {{pilot.a3_vi_concordant_correct}} | {{pilot.a3_vi_drift_stale}} |
| A3, Anh | {{pilot.a3_en_conflict_correct}} | {{pilot.a3_en_conflict_foreign}} | {{pilot.a3_en_conflict_stale}} | {{pilot.a3_en_conflict_unattributed}} ({{pilot.a3_en_conflict_decoy}}) | {{pilot.a3_en_conflict_abstain}} | {{pilot.a3_en_concordant_correct}} | {{pilot.a3_en_drift_stale}} |
*Năm cột số đầu: {{pilot.n_conflict_atoms}} mẩu xung đột mỗi dòng (trùng mồi tính trong “không khớp”); hai cột cuối: {{pilot.n_concordant_atoms}} mẩu đối chứng, {{pilot.n_drift_atoms}} mẩu lệch phiên bản. Mẫu chọn chủ đích; kiểm tra lại chỉ do AI, chưa có người duyệt.*

## IV. BÀN LUẬN

Thí điểm cho thấy phương pháp chạy được từ đầu đến cuối: mỗi câu trả lời được truy về giá trị BYT, một chuẩn nước ngoài có tên, một bản BYT cũ hoặc không nguồn nào, còn giá trị mồi ước lượng mức trùng ngẫu nhiên. Với Qwen3-8B, trùng nước ngoài chưa rõ vượt mức trùng mồi và mô hình sai nhiều cả ở mẩu đối chứng, gợi ý rằng với một mô hình mở nhỏ, nhiều câu sai có thể do không nắm được giá trị, do nguồn chưa ghi nhận hoặc do lỗi bộ chấm, hơn là do mặc định theo chuẩn nước ngoài như [@wang2026jurisdictional; @bazerbachi2026cultural] mô tả; nghiên cứu chính sẽ kiểm định H1 gộp {{frozen.n_models}} mô hình trên {{h1.n_atoms}} mẩu xung đột có mồi ({{h1.n_families}} nhóm).

Khi kèm đúng đoạn hướng dẫn, số câu đúng cao hơn (khám phá), phù hợp với các báo cáo trước [@bazerbachi2026cultural; @siepmann2025hepatitisb], nhưng không loại bỏ hết sai lệch; lệch theo bản cũ có xuất hiện [@wu2025driftmedqa] nhưng số mẩu quá nhỏ để ước lượng. Thí điểm cũng chỉ ra điểm yếu của phương pháp và đã định hình thiết kế chính: bộ chấm sai nhiều hơn ở mẩu xung đột nên được sửa và kiểm trên tập giữ riêng; mồi phải được đánh giá độ hợp lý và tạo lại theo quy tắc; kiểm bằng AI phát hiện lỗi mà kiểm bằng mã bỏ sót, nên mọi mẩu xung đột của kho chính được AI kiểm ngữ cảnh. Bộ chấm cuối vẫn không đạt cận dưới đã đăng ký (Bảng 1; nhãn tham chiếu do AI tạo); theo quy tắc đăng ký, nghiên cứu chính dùng bản cuối và báo cáo thất bại này cạnh mọi kết quả xác nhận; trích xuất cũng chưa đạt ngưỡng (DR1).

Với người học, yêu cầu LLM trả lời theo hướng dẫn của Bộ Y tế không bảo đảm nhận được giá trị của BYT; liều, ngưỡng hay thuốc do LLM đưa ra cần được đối chiếu với quyết định BYT hiện hành. Hạn chế: thí điểm nhỏ, chọn chủ đích, một mô hình và một cách hỏi mỗi ngôn ngữ; kiểm bằng AI cùng họ mô hình với tác nhân trích mẩu nên sai sót có thể tương quan; không có bác sĩ tham gia kiểm (hai đồng tác giả là sinh viên Y và Răng Hàm Mặt); kết quả chỉ áp dụng cho mô hình mở 7B–8B; thí điểm được mở kết quả trước khi đăng ký.

## V. KẾT LUẬN

Truy nguồn sai lệch ở mức từng giá trị, có mồi làm đối chứng, khả thi trên hướng dẫn BYT, dù trích xuất và bộ chấm chưa đạt ngưỡng đăng ký. Với mô hình mở nhỏ, phần lớn câu sai không khớp nguồn đã ghi nhận, trùng chuẩn nước ngoài chưa rõ vượt mức ngẫu nhiên và kèm đúng đoạn hướng dẫn vẫn còn sai. Kết quả sơ bộ; kiểm tra lại chỉ do AI thực hiện, chưa có người duyệt.

**Công bố sử dụng AI (ICMJE):** Claude (Anthropic) được dùng để viết mã, trích mẩu, đề xuất giá trị đối chiếu và mồi, soạn và dịch câu hỏi, tách giá trị, thay người thực hiện các bước kiểm, và soạn bản thảo; mọi số liệu do mã phân tích tạo ra; nhóm tác giả chịu trách nhiệm về nội dung.

## TÀI LIỆU THAM KHẢO

<!-- Sinh tự động khi dựng, theo thứ tự trích dẫn, từ manuscript/references.yaml (chỉ mục có trạng thái ok trong citations_verified.json). -->

## GHI CHÚ CUỐI

Bài báo chưa được đăng trên tạp chí khoa học trong nước hoặc quốc tế.
