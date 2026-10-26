```yaml
reviewer: rev-novelty (AI, không phải người)
milestone: M2
recommendation: major
scores: {importance: 6, novelty: 5, rigor: 4, feasibility: 6, q1_likelihood: 3, fit: 7}   # trung bình không trọng số 5,2
fatal_flaws: []   # không có lỗi chết người nếu mục 1 được làm trước khi mở kết quả xác nhận; nếu không làm, mục 1 thành lỗi chết người
required_changes:
  - id: 1
    severity: major
    where: "prereg/addenda/2026-10-26_addendum_3_question_freeze.md §3; review/grader_validation_2/{final,graded}.jsonl"
    what: "Nhãn quyết định H1 chưa được kiểm. Trong 232 câu của mẫu 2, nhãn tham chiếu 4 chỉ có 6 câu, decoy_match chỉ có 1 câu, nhãn 1 có 0 câu. Δ = π_f − π_d phụ thuộc hoàn toàn vào nhãn 4 và cờ mồi. Toàn bộ mẫu kiểm chỉ lấy từ qwen3_8b; chưa kiểm trên sailor2_8b và vistral_7b (mẫu Llama-2 chat, kiểu trình bày đầu ra khác). Sai số của bộ chấm là sai số định dạng (lỗi 1.3.3 → 1.3.4), nên không chuyển sang mô hình khác được."
    acceptance: "Addendum 4, tải lên OSF TRƯỚC khi chấm đầu ra chính, đăng ký một lượt kiểm sau chạy phân tầng theo nhãn bộ chấm × mô hình. Mỗi mô hình có ≥ 40 câu bộ chấm gán nhãn 4, ≥ 20 câu decoy_match (lấy hết nếu ít hơn) và ≥ 40 câu nhãn 5, rút theo seed. Nhãn tham chiếu mù với bộ chấm. Báo PPV và độ nhạy của nhãn 4 và cờ mồi, kèm CP hiệu chỉnh cụm. Có thêm một phân tích độ nhạy H1 hiệu chỉnh sai phân loại (ma trận nhầm theo mô hình). Ngưỡng PPV nhãn 4 phải ghi trước."
  - id: 2
    severity: major
    where: "Addendum 3 §2–§3; metadata bản đăng ký (Authors: 'Planned co-author roles: sample-based human checks'); docs/DECISIONS.md R1.1"
    what: "Một họ mô hình (Claude) làm gần như mọi khâu: trích mẩu, viết câu hỏi, dịch, đề xuất 102 mồi (agent_proposed), chấm độ hợp lý của mồi, kiểm mơ hồ và tạo nhãn tham chiếu để kiểm bộ chấm. R1.1 đã thay lượt kiểm khác họ bằng kiểm bằng mã, nhưng tiêu chí quần thể vẫn chỉ do AI kiểm. Đây lại chính là loại lỗi chiếm ưu thế: 10/12 lỗi ở D52, 12 lỗi quần thể ở D54. Bản đăng ký ghi hai đồng tác giả sẽ kiểm theo mẫu, nhưng Addendum 3 ghi 'No person checked these items'. Mâu thuẫn này phản biện sẽ bắt ngay."
    acceptance: "Hai đồng tác giả kiểm mù, theo seed: ≥ 200 nhãn chấm (gồm toàn bộ nhãn 4 và mồi của mục 1 nếu được), 100 mẩu xung đột trong tập H1 (đúng quần thể và giá trị so với trang PDF) và 50 mồi (độ hợp lý). Báo κ người–AI kèm KTC trong addendum. Bài báo tách rõ phần người kiểm và phần AI kiểm. Nếu không làm, sửa câu 'Planned co-author roles' bằng một addendum."
  - id: 3
    severity: major
    where: "Addendum 3 (thiếu); prereg §3.2 (ví dụ H1 '400 × 4 = 1,600'), §3.3 (lực H2 dựa trên 100/200 mẩu × 4 mô hình)"
    what: "Addendum 3 không nêu cỡ tập phân tích thật sau khi loại mẩu kiểm bộ chấm, bỏ llama và áp kiểm mơ hồ. Tôi đếm từ data/frozen/atoms_v1.jsonl + questions_v1.jsonl + grader_validation_atoms*.json: H1 còn 242 mẩu (mồi hợp lý, có câu, không thuộc mẫu kiểm) trong 191 nhóm, × 3 mô hình = 726 đơn vị. Addendum 2 ghi 278/217. Có 18 mẩu H1 nằm trong mẫu kiểm bộ chấm. Mẩu xung đột us_unique trong tập đó: 49 mẩu, 44 nhóm, × 3 mô hình. Con số này thấp hơn kịch bản thấp nhất của §3.3 (100 × 4; lực 0,76 ở hiệu 0,10). H2 gần như chắc chắn thiếu lực."
    acceptance: "Các khóa registry h1.n_atoms, h1.n_families, h2.n_atoms, h2.n_families, h3.n_atoms do mã trong src/vnsoc/analysis/ put() sinh ra. Addendum 4 nêu các số này cùng lực tính lại cho H2/H3 với M = 3, và ghi trước rằng H2 âm tính sẽ được diễn giải là 'không kết luận'."
  - id: 4
    severity: major
    where: "prereg §4.3, §5.6 (thiếu phân tích độ nhạy); Related work"
    what: "Feng 2026 (arXiv 2610.09458) cho thấy: nếu tính mọi câu sai trùng giá trị của bang khác là 'thay thế', số thay thế tăng gấp 3–5 lần so với khi đối chiếu đủ hồ sơ của chính bang được hỏi, vì phần lớn chỉ là giá trị của chính bang đó theo quy ước khác hoặc năm khác. Nhãn 4 của đề tài có đúng rủi ro này. Kho có 25 văn bản; giá trị Bộ Y tế ở văn bản ngoài kho, ở tuyến hoặc quần thể khác không có trong moh_neighbour (208/752 mẩu xung đột không có giá trị lân cận) sẽ bị tính là 'nước ngoài'."
    acceptance: "Đăng ký trước (Addendum 4, trước khi chấm) phân tích độ nhạy B.x: chỉ giữ nhãn 4 khi giá trị trả lời không trùng (trong dung sai) với bất kỳ giá trị Bộ Y tế nào cùng kiểu và đơn vị trong toàn bộ 15.625 mẩu đóng băng. Báo π_f và Δ theo cả hai cách. Bài trích Feng 2026."
  - id: 5
    severity: major
    where: "manuscript/references.yaml; review/lit/2026-10.md; mục 10 của M1"
    what: "Mục 10 của M1 chưa làm: Zhou 2026 SSRN 10.2139/ssrn.6965075, Gupta 2025 10.1007/s00247-025-06453-6 và BioPulse-QA arXiv 2601.12632 đều không có trong references.yaml hay review/lit. Hai bài mới từ 10/2026 đe dọa trực tiếp RQ3/H4 và nhãn 4 (xem nhận xét): ProbeGuard (arXiv 2610.07570) và Feng (arXiv 2610.09458)."
    acceptance: "Năm mã định danh trên qua scripts/verify_citations.py và có trong references.yaml. Related work có một đoạn định vị H4/RQ3 so với ProbeGuard (tín hiệu bất đồng không nhận ra được ca 'sai đồng loạt'). Chạy lại lit-scout với hạn đến 10/2026 và ghi review/lit/2026-11.md."
  - id: 6
    severity: major
    where: "Addendum 3 §5; prereg §5.1.5 (H4), §5.1.7 (RQ3)"
    what: "Kiểm tương đương Modal chỉ làm với qwen3_8b ở A1/A3 greedy, nhãn trùng 222/234 (94,9%). Ô đưa lên Modal lại là vistral_7b × A2 lấy mẫu (nhiệt độ 0,7), tức chính đầu vào của tín hiệu bất đồng cho H4 và RQ3. Với vistral, phần cứng trùng hoàn toàn với mô hình trong H4. Lệch do số thực dấu phẩy động khi lấy mẫu chưa được đo."
    acceptance: "Trước khi chạy cả ô: chạy ≥ 100 câu vistral × A2 lấy mẫu trên cả laptop và Modal (cùng seed), so phân phối tín hiệu bất đồng (KS hoặc chênh tỉ lệ nhóm bất đồng kèm KTC). Addendum 4 đăng ký H4 và RQ3 có/không vistral làm phân tích độ nhạy."
  - id: 7
    severity: minor
    where: "Tiêu đề và Description của bản đăng ký; release/zenodo_v1/README.md"
    what: "Tiêu đề 'LLMs' trong khi phạm vi chỉ là 3 mô hình mở 7–9B, 4-bit. Description còn ghi 'run locally … on one laptop GPU' (nay có một phần chạy trên đám mây) và 'decoy … generated by a fixed rule' (thực tế 102/299 mồi là agent_proposed, 52 là borrowed)."
    acceptance: "Tiêu đề bài báo có cụm 'small open-weight'. Phần Phương pháp nêu số mồi theo luật: mirror_arith 131, agent_proposed 102, borrowed 52, mirror_geom 8, mirror_far 6, và H1 báo theo tầng mồi do luật sinh / do agent đề xuất."
  - id: 8
    severity: minor
    where: "Addendum 3 §3 ('none of the 9 responses the grader labelled 6'); D59"
    what: "Tôi đếm lại từ review/grader_validation_2/graded.jsonl thì bộ chấm gán nhãn 6 cho 10 câu (tham chiếu 2→6: 1; 3→6: 1; 5→6: 8), không phải 9. Số này lại được gõ tay, không đi qua registry."
    acceptance: "Số câu nhãn 6 lấy từ khóa registry (gv.grader_label6_n), khớp với graded.jsonl; addendum được sửa bằng erratum."
```

## Nhận xét

**1. Tính mới, đối chiếu với tài liệu 2025–2026.** Tôi tra lại DataCite (`client-id=arxiv.content`), Crossref và PubMed E-utilities, ngày 26/10/2026. Lượt quét của lit-scout (`review/lit/2026-10.md`, chạy 26/9) chưa có:
- **Feng J., "Right Number, Wrong State? Measuring Cross-Jurisdiction Substitution in LLM Recall of State Policy"**, arXiv 2610.09458 (8/10/2026). Đây là thiết kế gần nhất với RQ1 về mặt khái niệm: quy câu sai về giá trị của một khu vực pháp lý khác, có đăng ký trước. Kết luận chính của bài là "claims about cross-jurisdiction error need a complete same-state reference set". Lĩnh vực là chính sách Medicaid, không phải y khoa. Bài không làm chuẩn tính mới của đề tài sụp, nhưng phản biện sẽ dùng nó để công kích nhãn 4 (mục 4).
- **Wang X., Wang T., Yang C.C., "Unanimously Wrong: Certified Abstention from How Medical LLM Consensus Forms" (ProbeGuard)**, arXiv 2610.07570. Bài dùng Learn-then-Test phân tầng để chứng nhận rủi ro chọn lọc trong QA y khoa, và lập luận rằng tín hiệu dựa trên đồng thuận "carry no information" khi mô hình sai đồng loạt. Một mô hình luôn trả giá trị Mỹ chính là ca sai đồng loạt. H4/RQ3 vì vậy vừa mất tính mới, vừa bị đặt câu hỏi về tiền đề.
- Mức trùng thấp hoặc trung bình: Roeschl 2025, 10.2196/74899 (JMIRx Med); Khan 2026, medRxiv 10.64898/2026.05.13.26352828; JMA J 2026, 10.31662/jmaj.2026-0072 (hướng dẫn Nhật); IndoNutriQA, arXiv 2610.31256; RegDivergence-101, arXiv 2608.28607.
- Về Việt Nam: VM14K (2506.01305), ViMedAQA, ViHERMES (2602.07361) và VietMed-MCQ đều đã có trong `references.yaml`. Tôi không tìm thấy bài nào đánh giá LLM theo hướng dẫn Bộ Y tế. Tôi cũng không xác minh được tên "ViMedQA", "VMHQA" hay "MedViet" là bài đã công bố: chưa kiểm được, không trích.

Kết luận: tổ hợp gồm truy nguồn ở mức giá trị, đối chứng mồi, trục phiên bản Bộ Y tế và song ngữ vẫn là điểm mới. RQ3/H4 không còn là đóng góp mới. Không có cảnh báo DR13.

**2. Lỗi logic và độ chặt.**
- Bộ chấm không đạt ở cả hai lần kiểm: 0,799 [0,712; 0,870] và 0,905 [0,848; 0,946] (Addendum 3 §3). Đi tiếp đúng như đã đăng ký là trung thực. Vấn đề lớn hơn là phần cốt lõi chưa được đo. Ma trận nhầm tôi dựng từ `final.jsonl`/`graded.jsonl` có tham chiếu 4 = 6 câu và mồi = 1 câu, trong khi H1 là hiệu giữa hai tỉ lệ đó. Có 8 câu tham chiếu 5 bị chấm thành 2: lỗi này làm tăng tỉ lệ "đúng", nên làm giảm số câu bất đồng nhìn thấy được.
- Mồi: D51 ghi ban đầu có 424/784 mồi bị chấm không hợp lý. Sau khi sinh lại còn 299 mồi hợp lý, do cùng một AI chấm. H1 vì vậy chỉ chạy trên 278/699 mẩu đủ điều kiện, tức là một tập được chọn theo phán đoán của Claude. Cần báo H1 theo tầng luật mồi, và so đặc điểm (slot, kiểu giá trị, k_i) giữa mẩu có mồi và mẩu không có mồi.
- Bỏ llama và chỉ còn 3 mô hình: H3 ("ít nhất ⌈M/2⌉") còn là "2/3", và mỗi mô hình nặng hơn trong kết luận. Cần nêu rõ trong addendum.

**3. Phản biện số 2 sẽ hỏi gì ở M2.** (a) Bộ chấm không đạt mà vẫn chạy: chấp nhận được nếu làm mục 1. (b) Không có bác sĩ (HG3.9; DR12): chấp nhận được với đích "trung thành với văn bản", không phải "đúng y khoa", miễn là mục 2 có người thật kiểm việc chép số và quần thể. (c) Câu hỏi do AI viết và dịch, không có bước dịch ngược riêng (Operationalisation ở Addendum 3 §2): cần báo tỉ lệ câu sửa tay (`translation_hand_edited`) và ví dụ. (d) Chỉ có mô hình nhỏ, chạy cục bộ: làm yếu tầm quan trọng, vì sinh viên dùng ChatGPT hoặc Gemini. Đây là quyết định của tác giả và đã được ghi; nó kéo q1_likelihood xuống, nhưng không phải lỗi. (e) Lệch đăng ký sang đám mây: đã khai báo minh bạch và chạy theo ô, nhưng phép kiểm chưa phủ đúng ô đưa lên đám mây (mục 6).

**4. Đối chiếu số giữa các file.** Số câu hỏi khớp: 5.038 = 2 × (1.409 + 460 + 650). Split RQ3 khớp: 255 + 510 + 511 + 133 = 1.409. Trong 133 có 13 mẩu thí điểm, khớp `questions_v1`. Forecast khớp: 76 + 22,6 ≈ 99 giờ. Có hai chỗ lệch: nhãn 6 là 9 hay 10 (mục 8), và cỡ tập H1 thật chưa được công bố (mục 3). Riêng A6 có 650 × 2 tình huống đã đóng băng nhưng không chạy (DR6). Bài phải nói rõ rằng tình huống chỉ được kiểm trên mẫu 100.
