```yaml
reviewer: rev-methods
milestone: M2
recommendation: major
scores: {importance: 7, novelty: 7, rigor: 7, feasibility: 7, q1_likelihood: 6, fit: 8}
fatal_flaws: []
required_changes:
  - {id: 1, severity: major, where: "Addendum 4 §8 (dòng 129); prereg §5.1.2 (dòng 978), §5.3 (dòng 1198)", what: "Quy tắc H1 đã đăng ký có cỡ mô phỏng 0,0373 (3.000 lần; giới hạn MC 0,031) khi phụ thuộc ở mức họ, và 0,076 khi phụ thuộc ở mức văn bản (results/tables/power_addendum4.csv, dòng null_h1x và null_gl). B.10 (cụm theo văn bản) có cỡ 0,029/0,025 với lực ngang (0,606 so với 0,594, kịch bản modest). Chưa có dữ liệu, nên đây là lúc duy nhất sửa được. §8 lại gọi H1 là 'robust' khi k=1 và B.10 đồng ý, trùng với chữ mà bản đăng ký dành cho S1/S2.", acceptance: "Addendum §8 ghi trước một trong hai cách: (a) quyết định H1 xác nhận = quy tắc đăng ký VÀ B.10 cùng bác bỏ (lệch trước dữ liệu, có khai báo); hoặc (b) giữ quy tắc, nhưng abstract/kết luận chỉ được viết 'H1 supported' khi B.10 cũng bác bỏ, nếu không thì dùng nguyên câu §5.3 kèm cỡ 0,076. Không dùng lại chữ 'robust'. run_main trả trường quyết định tương ứng và có test."}
  - {id: 2, severity: major, where: "Addendum 4 §7 (dòng 109); label_audit.corrected_estimates (worst_case); manuscript/main.md:321", what: "Cận xấu nhất (mọi tầng cùng lúc ở giới hạn CP 95%) không mang thông tin. Monte Carlo của tôi (60 nghiên cứu mô phỏng, dùng mô hình nhiễu _noisy của tests/test_analysis_m2_audit.py, seed 100–159, B = 400) cho Δ xấu nhất < 0 ở 60/60 lần (trung bình −0,31, trong khi Δ thật trung bình 0,255); Δ hiệu chỉnh thì không lệch (+0,003, MCSE 0,005; độ phủ 58/60). Đặt con số này cạnh H1 sẽ khiến người đọc hiểu là 'H1 đảo chiều vì bộ chấm'.", acceptance: "Trước dữ liệu, thay bằng một trong hai: (a) phân tích điểm lật: PPV nhãn 4 thấp nhất, hoặc tỉ lệ bỏ sót mồi cao nhất, ở ô H1 mà tại đó cận dưới Δ hiệu chỉnh chạm 0; (b) chỉ áp kịch bản xấu nhất cho các tầng L4 và D của ô H1, dùng giới hạn Bonferroni. Có test trên ≥ 50 seed báo độ lệch, độ phủ, và cho thấy cận mới > 0 ở đa số lần khi Δ thật ≈ 0,25 (thay cho test một seed hiện nay)."}
  - {id: 3, severity: major, where: "Addendum 4 §1 (dòng 23, 28), §2 (dòng 36), §3, §4, §5 (dòng 69, 71); scripts/modal_ollama.py:35; docs/DECISIONS.md D65 mục 7", what: "(a) Trên Modal, vistral được phục vụ với manifest 4b59c7da14073d07… (review/runs/throughput_modal_2026-11-18.json), khác ghim 5709609f… ở §1, và chạy được nhờ --accept-manifest (D65 mục 7); trong khi đó §1 viết rằng runner 'refuse'. (b) GPU mặc định là L4 (VNSOC_MODAL_GPU), và không có cơ chế nào chặn stage 'main' chạy trên GPU khác A10G. (c) Câu 'bit-reproducible' chỉ dựa trên 150/150 trên L4 với qwen3_8b (agreement JSON, mục qwen_modal_seq_vs_seq). Trên A10G chỉ có 50 mẫu A2 đổi thứ tự; sailor2 và vistral chưa từng được chạy lặp trên cùng GPU. (d) retrieved_v1.jsonl (e38e8f9c…), tệp request và tệp prompt chính chưa có SHA-256.", acceptance: "§1 ghi manifest Modal của vistral (đủ 64 ký tự) và điều kiện chấp nhận (trọng số + template + tham số = spec D33). Runner từ chối stage main nếu GPU ≠ A10G, trừ khi bật cờ dự phòng L4 (cờ được ghi vào bản ghi); có test. Hoặc chạy lặp ≥ 150 request mỗi mô hình trên A10G (khoảng 0,3 USD), hoặc thu hẹp câu chữ ở §2/§5 cho đúng phạm vi bằng chứng. §3/§4 ghi SHA-256 đầy đủ của retrieved_v1.jsonl, tệp request và tệp prompts."}
  - {id: 4, severity: major, where: "src/vnsoc/run/plan.py:128 (khóa sắp xếp qi); Addendum 4 §4 (dòng 50), §5 bước (d) (dòng 79)", what: "Trong mỗi khối, request được xếp theo thứ tự dòng của questions_v1.jsonl, mà tệp này gom theo văn bản (tôi kiểm lại: 25 khúc liền). Vì thế mọi lần cắt sẽ bỏ nguyên các văn bản nằm cuối, chứ không phải một tập con ngẫu nhiên: dừng trước trần (configs/budget.yaml modal.cap_usd hiện là 10, là trần thử; trần chạy chính chờ HG4.16; dự báo 24,07), workspace dùng chung với dự án khác (D61), ba khúc lỗi, hay bước (d). Bước (d) viết 'RQ3 and H4 use two models', nhưng H4 chỉ dùng s1–s3 (confirmatory.py:629), nên chỉ RQ3 mất vistral. Ngoài ra 'last model in the run order' không xác định khi ba container chạy song song.", acceptance: "build_main xếp mẩu trong mỗi khối theo một hoán vị có seed, seed ghi trong Addendum (vẫn giữ nhóm theo cửa sổ và 5 mẫu liền nhau, như nhánh Claude đã làm). Có test cho thấy một đoạn đầu bất kỳ của khối phủ các văn bản theo đúng tỉ lệ. Viết lại bước (d): chỉ ảnh hưởng RQ3, kèm quy tắc cho các mẫu vistral đã chạy dở."}
  - {id: 5, severity: minor, where: "Addendum 4 §11.1 (dòng 157–158), §10.4; results/numbers.json errata.n_h1_atoms; review/M2/response.md", what: "Con số '16 in the H1 set' tính cả A-2388_2024-p065-098, là một mẩu kiểm bộ chấm đã bị loại khỏi H1 (D58); build_frame.atom_meta cho 15. Bản đăng ký ('Atom errors found after the freeze', dòng 1239) yêu cầu phân tích 'with the corrected atoms', nhưng §10.4 lại loại bỏ các mẩu này, dù errata_atoms_v1.csv đã có sẵn cột status_if_corrected.", acceptance: "errata.n_h1_atoms tính từ in_h1 (= 15). §10.4 dùng trạng thái đã sửa (phân tích loại bỏ chỉ là phụ), hoặc khai rõ đây là một operationalisation."}
  - {id: 6, severity: minor, where: "Addendum 4 §7, §10 mục 8", what: "§10.8 hứa hiệu chỉnh H1–H4, nhưng §7 chỉ hiệu chỉnh H1, H3, H4: ô A1-EN (H2) không nằm trong các tầng kiểm. Ngưỡng đưa vào abstract chỉ xét PPV nhãn 4, trong khi việc bỏ sót mồi (độ nhạy của cờ D) cũng đẩy Δ lên.", acceptance: "Thêm ô A1-EN của tập H1 vào mẫu kiểm, hoặc sửa §10.8 cho khớp. Ngưỡng abstract áp dụng cả khi cận dưới độ nhạy cờ D trên tập H1 < 0,85."}
  - {id: 7, severity: minor, where: "Addendum 4 §8; results/tables/power_addendum4.csv", what: "Lực mô phỏng và lực giải tích chênh nhau xa: H3 ở r = 0,10 là 1,00 so với 0,55, ở r = 0,08 là 0,76 so với 0,15; H1 ở Δ = 0,10 là 0,96 so với 0,54. Cỡ dưới phụ thuộc mức văn bản mới được mô phỏng cho H1 và H4, trong khi H2/H3 vẫn cụm theo họ. §8 cũng chưa nói rõ rằng với M = 3, 'ít nhất một nửa' nghĩa là 2/3 mô hình.", acceptance: "§8 báo lực dưới dạng khoảng (từ giải tích với deff 3 đến mô phỏng). Thêm dòng null_gl cho H2/H3 và FWER của họ Holm (≥ 1.000 lần lặp). Ghi rõ u = 2."}
  - {id: 8, severity: minor, where: "src/vnsoc/analysis/build_frame.py:267 (load_frozen)", what: "Khi thiếu tệp grader_validation_atoms*.json, mã bỏ qua lặng lẽ (if p.exists()). runset_v1.json và danh sách mẩu kiểm bộ chấm không được đối chiếu với SHA-256 đã ghi ở Addendum 4. runset cũng chưa có trong SHA256SUMS, là tiêu chí nhận của #3 vòng 1.", acceptance: "load_frozen báo lỗi khi thiếu tệp hoặc lệch băm; có test."}
  - {id: 9, severity: minor, where: "Addendum 4 §13 (B.20)", what: "B.20 chỉ chặn E ∪ M. Các errata DR8/khoảng đã xác nhận là nguồn xung đột giả thứ ba, và đã biết chắc (15 mẩu trong H1).", acceptance: "Chạy B.20 trên tập đã sửa errata, hoặc lấy số xung đột giả hợp lý = U×n + số errata rời khỏi trạng thái xung đột."}
  - {id: 10, severity: minor, where: "review/coauthor_check/addendum4_procedure.md §6, §9", what: "Không có ngày mở khóa phân tích xác nhận, nên phương án dự phòng có thể bị chủ động kích hoạt hoặc né tránh.", acceptance: "Ghi rõ hạn nhận kết quả (4/12/2026) và ngày mở khóa muộn nhất; quá hạn thì áp §9."}
  - {id: 11, severity: minor, where: "Addendum 4 §2; build_frame (tín hiệu s1)", what: "s1 so A1 (cửa sổ 4.096) với A2 (8.192). Chính §2 thừa nhận rằng trên GPU tất định, đổi cửa sổ vẫn có thể đổi câu trả lời greedy, nên một phần tín hiệu s1 có thể chỉ do số học.", acceptance: "Trên A10G, chạy 30 câu A1 mỗi mô hình ở cả 4.096 và 8.192 (dưới 0,1 USD) và báo tỉ lệ khác nhau; hoặc ghi đây là hạn chế."}
  - {id: 12, severity: minor, where: "Addendum 4 §6, §8", what: "Nếu quy tắc dừng xảy ra, mọi so sánh giữa Claude và mô hình mở phải làm trên cùng một tập mẩu. Cần ghi kết quả kiểm log-probability theo Addendum 1 cho Ollama 0.40.16: runner Modal ghi cum_logprob = None, nên đặc trưng logprob của RQ3 bị thiếu ở mọi bản ghi.", acceptance: "§6 và §8 ghi rõ cả hai điểm."}
```

## Nhận xét (rev-methods, M2 vòng 2)

**Yêu cầu vòng 1**
- **#1: đạt về thực chất** (§7; `label_audit.py`). Mã chặn request chính trước khi addendum lên OSF (`MAIN_GATE = HG4.14`, áp cả cho `api_batch`). Còn mục 2 và 6.
- **#2: đạt.** `build_frame.py` báo `SplitError`; `certified_rq3_frozen` kiểm `split_source == 'column'`. Còn mục 8.
- **#3: đạt** (§9; SHA-256 runset 2a2ac781… khớp tệp), trừ phần SHA256SUMS.
- **#4, #5, #9, #10: đạt** (`a2_signal_error_table`; §13; main.md:165/297/321/443; §14 khớp).
- **#6, #7, #8: đạt một phần** (lần lượt xem mục 7, 4, 3c). Ở #8, bỏ trộn phần cứng là lời giải đúng.

**Chạy lại từ dữ liệu** (`load_frozen()`; mã băm khớp SHA256SUMS)
- **Tập phân tích** (khớp §8):
  - H1: 242 mẩu / 191 họ / 23 văn bản; 158 họ một mẩu; văn bản lớn nhất chiếm 20,2%; 3 mẩu thí điểm; 180 mẩu có k_i = 1, k lớn nhất 12.
  - H2: 49/44/17. H3: 584/442.
  - H4: 1.285 mẩu / 25 văn bản, 48,4% là xung đột.
  - RQ3: 255/510/511; 120 mẩu kiểm bộ chấm đã bị loại.
- **B.20 và cặp partial:** 0,1128 + 0,1762 = 0,2891, cho 70,0/242 và 168,8/584. Cặp partial 8/60, CP [0,059; 0,246]. Cả hai khớp.
- **Errata trong H1 là 15, không phải 16.** Cột `in_h1` của errata_atoms_v1.csv tính cả A-2388_2024-p065-098, là một mẩu kiểm bộ chấm (D58).
- **Mã băm:** 18 SHA-256 trích dẫn đều khớp. Riêng `retrieved_v1.jsonl` (e38e8f9c…) chưa được ghi.
- **Test:** 62 test đều qua.
- **Monte Carlo độc lập cho §7:** 60 nghiên cứu, dùng mô hình nhiễu `_noisy` của tác giả, seed 100–159.
  - Δ hiệu chỉnh không thiên lệch (+0,003, MCSE 0,005); KTC phủ 58/60.
  - Δ ngây thơ lệch −0,082 (phủ 0/60). RR của H4 phủ 57/60.
  - Lõi của #1 đứng vững. Nhưng "worst case" âm ở **60/60** lần (trung bình −0,31, trong khi Δ thật là 0,255), và main.md:321 đặt con số này ngay cạnh H1.

**Vấn đề mới**

1. **Cỡ của quy tắc H1.** Theo power_addendum4.csv, quy tắc đã đăng ký bác bỏ ở 3,73% số lần (3.000 lần lặp) khi phụ thuộc ở mức họ, và **7,6%** khi phụ thuộc ở mức văn bản. B.10 đạt 2,9%/2,5% với lực ngang (0,606 so với 0,594).
   - Với 23 cụm, trong đó một văn bản chiếm 20%, kịch bản thứ hai là chính đáng.
   - Nếu đã biết trước dữ liệu rằng phép thử chính có thể vượt gấp ba mức danh nghĩa mà abstract vẫn dựa vào nó, phản biện Q1 sẽ bắt lỗi. Sửa trước dữ liệu, kèm khai báo, là hợp lệ.
   - §8 còn dùng lại chữ "robust", là chữ §5.1.2 dành cho S1/S2.
2. **Worst case:** một cận luôn âm thì không phân biệt được gì.
3. **Ghim và phần cứng.**
   - vistral trên Modal dùng manifest 4b59c7da…, khác ghim 5709609f…, và chạy nhờ `--accept-manifest` (D65 mục 7); vậy mà §1 viết rằng runner "refuse".
   - `modal_ollama.py:35` mặc định chạy L4.
   - "Bit-reproducible" chỉ dựa trên 150/150 trên **L4, và chỉ với qwen3**.
4. **Thứ tự hàng đợi.** `plan.py:128` xếp theo dòng của questions_v1.jsonl, mà tệp này gom theo văn bản (25 khúc liền). Vì vậy mọi lần cắt đều bỏ nguyên các văn bản nằm cuối. Các tình huống cắt có thể xảy ra:
   - chạm trần (hiện 10 USD, trần chính chờ HG4.16; dự báo 24,07);
   - workspace dùng chung (D61);
   - ba khúc lỗi;
   - bước (d).

   Nhánh Claude đã xáo thứ tự mẩu; nhánh mở cũng phải làm như vậy. Bước (d) nói H4 sẽ còn hai mô hình, nhưng H4 chỉ dùng s1–s3 (`confirmatory.py:629`).
5. **Các điểm nhỏ:**
   - H2 không có ô kiểm nhãn.
   - Lực mô phỏng và lực giải tích chênh xa (H3 ở r = 0,08: 0,76 so với 0,15).
   - Errata bị loại bỏ, thay vì được sửa ("corrected") như bản đăng ký yêu cầu.
   - B.20 bỏ qua các errata đã biết.
   - Phụ lục A không có ngày mở khóa.

**Nhánh Claude và ước lượng đích**
- Nhánh Claude tách khỏi mọi họ xác nhận và có quy tắc dừng trên một tập con ngẫu nhiên. Chấp nhận được, với điều kiện so sánh trên cùng một tập mẩu.
- Ước lượng đích H4/RQ3 (§9) nay đã đúng: tập chạy, không trọng số (khớp main.md:251).

**Kết luận.** Không có lỗi chết người. Mục 1–4 phải xong trước request chính đầu tiên. Đó chủ yếu là sửa văn bản và mã; nếu chọn chạy lặp trên A10G thì tốn GPU tối đa khoảng 0,3 USD.
