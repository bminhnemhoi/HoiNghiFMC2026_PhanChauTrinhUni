```yaml
reviewer: rev-novelty (AI, không phải người) — vòng 2
milestone: M2
recommendation: minor
scores: {importance: 6, novelty: 5, rigor: 6, feasibility: 7, q1_likelihood: 4, fit: 7}   # trung bình không trọng số 5,8
fatal_flaws: []   # không có; nếu mục 1–2 chưa vào Addendum 4 lúc tải lên OSF thì khuyến nghị thành major
required_changes:
  - id: 1
    severity: major
    where: "Addendum 4 §10.3; manuscript/main.md Methods 'Sensitivity Analyses Added Before the Runs' (c), Limitations (khóa strict4.n_h1_foreign_equals_moh), Discussion (đoạn Feng), Abstract/Conclusions Option A; src/vnsoc/analysis/sensitivity_m2.py h1_strict"
    what: "Mục #4 vòng 1 mới đạt một phần, và các file mâu thuẫn nhau. Tôi chạy atom_rules.matches_moh_elsewhere trên data/frozen với phạm vi đã đăng ký 'param'. Kết quả: 78/242 mẩu H1 có giá trị nước ngoài xung đột trùng một giá trị Bộ Y tế cùng tham số ở chỗ khác, trong khi chỉ 12/242 mồi gặp trường hợp này. Như vậy nhãn 4 đăng ký có sẵn một độ lệch nâng π_f nhiều hơn π_d, đúng chiều có lợi cho H1. Có bốn lỗi: (a) bản thảo định nghĩa nhãn 4 chặt là 'same kind and unit anywhere' và in khóa phạm vi 'all', ra 206/242 (85,1%), trái với Addendum (param, 78/242 = 32,2%); (b) h1_strict giữ nguyên π_d ('decoy baseline unchanged'), không đối xứng; (c) không có thang bậc quy nguồn như Hình 3 của Feng, nhưng Discussion lại viết nhãn 4 chặt là 'counterpart of their most complete attribution level'; (d) câu 'traced to named foreign systems' ở Option A không phụ thuộc kết quả của phân tích chặt."
    acceptance: "Trước khi tải Addendum 4: (1) Methods (c) và Limitations dùng đúng định nghĩa param cùng khóa strict4.n_h1_param/share_h1_param; (2) đăng ký biến thể đối xứng: bỏ cờ khớp mồi khi giá trị mồi trùng giá trị Bộ Y tế cùng tham số, có khóa registry đếm số mồi như vậy (tôi đếm được 12); (3) đăng ký bảng π_f, π_d, Δ theo các bậc: đăng ký → N1 → param → slot → all; (4) ghi trước quy tắc câu chữ: Option A chỉ dùng khi cận dưới của Δ > 0 ở cả bản đăng ký lẫn bản param đối xứng, nếu không thì dùng câu trung tính 'matched values used by foreign guidelines, some of which MoH uses for other populations or documents'; câu về H1 trong abstract mang điều kiện 'robust' của §8; (5) sửa câu so sánh với Feng trong Discussion."
  - id: 2
    severity: major
    where: "Addendum 4 §1 (bảng pin, 'Runner rules'); configs/models.yaml local_engine.pins.vistral_7b; docs/DECISIONS.md D65(7); scripts/modal_ollama.py (--accept-manifest)"
    what: "Addendum ghim manifest vistral 5709609f… và nói runner từ chối khi manifest khác pin. D65(7) lại ghi manifest trên Modal là 4b59c7da1407… (dựng lại từ spec trong container), được chấp nhận bằng --accept-manifest. Mọi yêu cầu chính của vistral chạy trên Modal, nên quy tắc đã đăng ký sẽ chặn lượt chạy, hoặc bị vượt bằng một cờ không khai báo."
    acceptance: "Addendum 4 §1 ghi đủ SHA-256 manifest Modal của vistral và điều kiện chấp nhận (blob d7a2da04…, template và tham số trùng, kiểm bằng mã); configs/models.yaml ghi cùng giá trị; có test cho trường hợp manifest lệch nhưng trọng số và template đúng."
  - id: 3
    severity: minor
    where: "manuscript/main.md: Table 1 (dòng This study), đoạn 'We therefore designed…', Preregistration and Deviations, Limitations (đoạn mô hình), Conclusions (cả Option A và B)"
    what: "Bản thảo ghi 'run locally', 'part of the matrix is served on a cloud GPU', 'some cells may be served on a cloud GPU… laptop-to-laptop repeats are the reference'. Addendum 4 §5 và Methods lại ghi mọi yêu cầu chính chạy trên Modal A10G, laptop không phục vụ yêu cầu nào."
    acceptance: "Grep main.md không còn các cụm trên cho lượt chạy chính; mô tả thống nhất là 'self-hosted open weights on a rented cloud GPU'; mốc so sánh là chạy lại trên cùng loại GPU."
  - id: 4
    severity: minor
    where: "Addendum 4 §5 'Reproducibility' (i); review/M2/response.md (rev-methods#8); review/runs/agreement_2026-11-18.json"
    what: "Kết quả 150/150 giống hệt chỉ có với qwen3_8b trên L4 (qwen_modal_seq_vs_seq; tệp qwen3_8b.jsonl là L4 theo qwen_L4seq_vs_A10Gseq). Phần cứng chạy chính là A10G và có ba mô hình. Vì vậy câu 'a replay … reproduces every output' và câu trả lời 'đo trên chính phần cứng chạy chính' nói rộng hơn dữ liệu."
    acceptance: "Chạy lại 150 yêu cầu cho mỗi mô hình trên A10G ở hai container (ước dưới 0,5 USD), đưa kết quả vào JSON và khóa repro.*; hoặc sửa câu chữ cho khớp với phạm vi đã đo."
  - id: 5
    severity: minor
    where: "Addendum 4 §8 (RQ3 255/510/511) so với khóa rq3.n_cal = 507 trong Methods; §10.5 ('622 conflict atoms with a question') so với §11.2 ('663 conflict atoms with a question')"
    what: "Cùng một mô tả mà dùng hai mẫu số khác nhau. Tôi đếm từ data/frozen: 663 là mọi mẩu xung đột có câu hỏi, gồm cả 40 mẩu kiểm bộ chấm; bỏ 120 mẩu kiểm bộ chấm thì còn 623. Các số của độ nhạy 10.2 (50/71/539/508) vì thế được tính cả trên những mẩu không bao giờ vào phân tích."
    acceptance: "Mỗi số ghi rõ tập mà nó đếm; độ nhạy 10.2 báo thêm số mẩu rời xung đột trong tập H1 (242) và H3 (584), lấy qua registry; RQ3 thống nhất một con số (510 hay 507), có nêu 3 mẩu không phân biệt được."
  - id: 6
    severity: minor
    where: "manuscript/main.md Introduction, Table 1, Discussion; manuscript/references.yaml"
    what: "(a) Bốn bài đã có trong references.yaml nhưng bài báo không trích: hasan2026english (arXiv 2605.30481; hỏi bằng tiếng Anh làm tăng 'global substitution', bằng chứng địa phương không xóa được), gabriel2026safety (2607.17270; theo hướng dẫn quốc gia Nigeria, Hausa và tiếng Anh, mô hình 4–9B lượng tử chạy tại chỗ), liu2026guidelineconflicts (10.2196/preprints.110584), fu2026sinousdrugqa (10.1371/journal.pone.0343858). (b) zhou2026localization (overlap 'cao') chưa có dòng trong Table 1. (c) Hai bài mới chưa có: EM-BENCH 10.64898/2026.10.27.26366650 và MEB arXiv 2611.13562. (d) Câu tóm tắt Wang & Suresh bỏ chiều ngôn ngữ: tiếng Trung dẫn tới khung Trung Quốc. (e) 'signals of guideline conflict' thực ra là tín hiệu bất đồng chung (A1↔A2, VI↔EN, trích dẫn). Bất đồng VI–EN chịu ảnh hưởng của recall@5 tiếng Anh chỉ 41,9%. (f) Câu 'not been measured value by value' phải nhắc ChronoEvo (điều kiện full-evidence) ngay tại chỗ."
    acceptance: "Các bài trên được trích đúng chỗ (H2, A3, danh sách benchmark quốc gia); Table 1 thêm dòng Zhou 2026 và Hasan 2026; verify_citations.py báo 'ok' cho hai bài mới; các câu (d)–(f) được sửa."
  - id: 7
    severity: minor
    where: "review/coauthor_check/addendum4_procedure.md (Annex A §3); Addendum 4 §12"
    what: "Người kiểm chỉ phủ phía Bộ Y tế (phần A), nhãn (phần B) và mồi (phần C). Phía nước ngoài, thứ quyết định nhãn 4, chưa có ai kiểm: độ chính xác cặp 0,900 [0,824–0,951] là do AI kiểm, và 162/1.083 bản ghi đã bị thay thế."
    acceptance: "Thêm phần D trước khi tải lên: khoảng 30 bản ghi nước ngoài của tập H1, rút theo seed, kiểm giá trị, đơn vị, quần thể và năm phiên bản theo URL và vị trí đã lưu. Nếu không làm, Limitations ghi rõ phía nước ngoài không có người kiểm."
```

## Nhận xét

**1. Yêu cầu vòng 1.**
- #1 đạt: Addendum 4 §7 (mẫu phân tầng nhãn × mô hình × ô, seed 20261122; ngưỡng cận dưới PPV nhãn 4 < 0,85; hiệu chỉnh ma trận và cận xấu nhất). Nhãn tham chiếu vẫn do Claude gán, đã nêu.
- #2 đạt ở mức kế hoạch: Annex A (A: 100 mẩu H1; B: 200 câu, đủ 41 câu nhãn 4/mồi/nhãn 6; C: 50 mồi; ngưỡng §7; dự phòng §9). Chưa có kết quả (HG4.13); phía nước ngoài chưa ai kiểm (mục 7).
- #3 đạt: các khóa h1.n_atoms = 242, h2.n_atoms = 49, h3.n_atoms = 584 sinh bằng mã. Lực H2 0,79/0,07; nếu âm tính thì ghi "không kết luận".
- #4 mới đạt một phần (mục 1).
- #5 đạt: 13 mục `ok`, có đoạn về ProbeGuard, có review/lit/2026-11.md.
- #6 đạt về nguyên tắc (một loại GPU, A10G); bằng chứng chạy lại giống hệt chỉ có trên L4 (mục 4).
- #7, #8 đạt (gv.grader_label6_n = 10).

**2. Tìm tài liệu (18/11/2026).** 21 truy vấn DataCite (`client-id=arxiv.content`), khoảng 13 truy vấn Crossref (gồm preprint), 5 truy vấn PubMed (edat 2025–2026), 4 lượt tìm web bằng tiếng Anh và tiếng Việt. Mọi ID dưới đây tôi đã mở bản ghi hôm nay.
- Trùng cao/vừa, đã trích: Feng arXiv 2610.09458v2; AusClinBench 2610.31993; ProbeGuard 2610.07570; ChronoEvo 2610.30631; Bazerbachi 10.1007/s00330-026-12634-0; Wang & Suresh 2606.00333; Zhou 10.3389/fonc.2026.1808714.
- Trùng vừa, có trong references.yaml nhưng bài chưa trích. Hasan (arXiv 2605.30481) gần H2 nhất: hỏi bằng tiếng Anh làm tăng "global substitution", bằng chứng địa phương không xóa được. Thêm Gabriel 2607.17270, Liu 10.2196/preprints.110584, Fu 10.1371/journal.pone.0343858.
- Mới, trùng thấp:
  - EM-BENCH 10.64898/2026.10.27.26366650: chấm tất định theo ACEP, 149 cấu hình.
  - MEB arXiv 2611.13562: tài liệu tiếng Trung, tiêu chí gắn với đoạn nguồn có phiên bản.
  - Khanmohammadi 2606.15910: Learn-then-Test cho VQA y khoa không chứng nhận được gì ở mức 5% (cảnh báo cho RQ3).
  - Asaria 2608.26121: tín hiệu không cần nhãn bỏ sót câu "sai mà tự tin".
  - Johnson & Gaissmaier 10.2196/87034: lệch so với USPSTF chủ yếu do mô hình né đưa khuyến nghị.
- Việt Nam: không có bài nào đánh giá LLM theo hướng dẫn Bộ Y tế. PubMed "LLM AND Vietnam" ra 27 bài, không bài nào về hướng dẫn lâm sàng. V-Bench (VinUni) chỉ có tin báo ngày 6/7/2026, không có DOI: chưa kiểm được, không trích.
- Giới hạn: Crossref chỉ xem 40–60 kết quả đầu mỗi truy vấn; không tìm OpenReview, ACL Anthology.
- Không có cảnh báo DR13. Các câu "to our knowledge" đứng được, trừ mục 6e–f.

**3. Phải sửa trước yêu cầu chạy chính đầu tiên.**
(a) Nhãn 4 chặt. Tôi chạy `atom_rules.matches_moh_elsewhere` trên dữ liệu đóng băng, phạm vi đăng ký `param`:
  - 78/242 mẩu H1 có giá trị nước ngoài trùng một giá trị Bộ Y tế cùng tham số ở chỗ khác;
  - chỉ 12/242 mồi gặp trường hợp này.

  Như vậy quy tắc chính có sẵn một độ lệch nâng π_f nhiều hơn π_d, đúng cơ chế Feng mô tả và có lợi cho H1. Ở phạm vi rộng, cả hai phía cùng bão hòa (206 mẩu, 163 mồi), nên thu hẹp phạm vi là đúng; yêu cầu "cùng kiểu và đơn vị" của tôi ở vòng 1 quá rộng. Có ba lỗi còn lại:
  - bản thảo định nghĩa sai phạm vi và in 206/242;
  - `h1_strict` giữ nguyên π_d;
  - Option A không phụ thuộc kết quả của phân tích chặt.

  Sửa theo mục 1.
(b) Kích thước kiểm định của H1 là 0,037 (0,076 khi các câu phụ thuộc theo văn bản). Câu về H1 trong abstract phải mang điều kiện "robust" của §8.
(c) Pin vistral sẽ không khớp trên Modal (mục 2).

**4. Lệch giữa các file.**
- Bản thảo ghi "run locally", "part of the matrix"; Addendum §5: mọi yêu cầu chạy trên A10G.
- RQ3 ghi 510 ở Addendum, 507 ở bản thảo.
- Mẫu số lúc 663, lúc 622: tôi đếm thì 663 gồm cả 40 mẩu kiểm bộ chấm.
- Câu tóm tắt Wang & Suresh bỏ mất chiều ngôn ngữ: khi buộc chọn một đáp án, 53,3% câu tiếng Trung theo khung Trung Quốc. H2 kiểm đúng chiều này.

**5. Kết luận.** Không có lỗi chết người. Mục 1–2 chỉ cần sửa văn bản, một phép đếm và một dòng cấu hình, xong trước 1/12 được. q1_likelihood vẫn thấp: chỉ có mô hình nhỏ, bộ chấm không đạt hai lần, và mọi kiểm chứng ngoài mã đều do một họ AI làm.
