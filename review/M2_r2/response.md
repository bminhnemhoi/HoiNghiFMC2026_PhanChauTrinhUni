# Trả lời hội đồng M2 vòng 2 (18/11/2026)

Kết luận vòng 2: **CẦN SỬA** — điểm trung bình có trọng số 6,44 (ngưỡng 7,0), 0 lỗi chết người, 0 bác bỏ (`summary.md`). Theo quy trình không có vòng 3: các yêu cầu được sửa dưới đây, rồi tác giả quyết ở cổng **HGM2**. Hội đồng là AI; kết quả không thay cho phản biện của người.

Ký hiệu: **XONG** · **ĐANG** (đang làm, có tệp) · **CHỜ** (chờ người dùng). Số liệu lấy từ tệp; mọi thay đổi thiết kế ghi ở Addendum 4 (bản trước khi tải OSF) và D66.

## Major

| Mục | Đã làm | Bằng chứng | Trạng thái |
|---|---|---|---|
| rev-editor#1, rev-methods#3a–b, rev-feasibility#1, rev-novelty#2 (pin vistral, GPU mặc định) | Manifest Modal của vistral (4b59c7da14073d07…, đủ 64 hex) ghim là `manifest_alt`; runner chấp nhận đúng hai manifest, từ chối template khác spec; GPU lấy từ `configs/models.yaml modal_gpu: A10G`; yêu cầu chính bị từ chối nếu GPU khác, song song > 1, `--accept-manifest`, thiếu `--max-usd`, trước 01/12 hoặc tệp yêu cầu chưa đăng ký | Addendum 4 §1; `scripts/modal_ollama.py`; `configs/models.yaml`; `configs/budget.yaml modal.not_before` | XONG |
| rev-editor#2, rev-feasibility#2 (cổng, HG4.11, mở khóa) | (a) Task R2.12 (điền trần Modal + tên bài + errata v2 vào Addendum) phụ thuộc HG4.16, HGR2.4, HGM2 và chặn HG4.14; (b) cổng mới HG4.17: giới hạn Console ≥ 36 USD (HG4.11 cũ ghi 25 — công cụ trạng thái không sửa được hướng dẫn, nên cổng mới thay thế); (c) mở khóa = sự kiện ghi `state/gates/unlock.json` (`vnsoc.analysis.unlock`), chỉ sau khi nhập đủ hai tệp trả về hoặc từ 11/12/2026; hạn trả 04/12; mã đọc đầu ra chính từ chối trước sự kiện | Addendum 4 §12; Phụ lục A §6; `src/vnsoc/analysis/unlock.py`, `tests/test_unlock.py`; `build_frame.read_run_records` | XONG (cổng chờ người dùng) |
| rev-editor#3, rev-methods#3d (băm đầu vào chạy) | `configs/registered_inputs.yaml`: SHA-256 của retrieved_v1, requests/prompts/index chính, run_plan, tệp yêu cầu Claude, runset, danh sách mẩu kiểm bộ chấm, errata; runner (laptop, Modal, Claude) và `load_frozen` kiểm băm; bảng ở Addendum §4 | `src/vnsoc/run/engine.py` (verify_registered, require_registered_request_file); `tests/test_runners.py` | XONG |
| rev-editor#4, rev-methods#1 (quy tắc diễn đạt, cỡ test H1) | Addendum §8 + §16: quyết định đăng ký giữ nguyên; tóm tắt chỉ viết "H1 supported" khi cận dưới Δ > 0 ở cả B.10, nhãn 4 chặt đối xứng, errata đã sửa và k_i = 1; tỉ lệ quy nguồn luôn kèm bản chặt; H1 âm tính báo cận trên + lực 0,59; số Claude kèm câu giới hạn; "robust" chỉ dùng cho S1/S2; tên bài do tác giả chốt ở HGM2 | Addendum 4 §8, §16 | XONG (tên bài CHỜ) |
| rev-clinician#1 (errata trẻ sinh non; quy tắc DR8 chặt) | Kiểm lại cả 48 errata DR8 theo quy tắc chặt (văn bản kia phải nêu giá trị cho đúng nhóm; im lặng/không loại trừ là không đủ), quy trình A/B/trọng tài | `review/qc/errata_r2/`, `scripts/workflows/errata_r2.py`, `scripts/workflows/prompts/errata_r2_audit.md`; kết quả: 19/48 errata DR8 vòng 1 không đạt quy tắc chặt và bị loại (gồm A-1840_2025-023/024 trẻ sinh non, các mẩu thai kỳ, tuyến xã, CKD); A/B 64/75 (κ 0,69), trọng tài 11 | XONG |
| rev-clinician#2 (errata chưa khớp các kiểm khác) | (a) 16 mẩu có errata trắc nghiệm được quyết ở mức mẩu; (b) 5 mẩu rời xung đột khi bỏ cặp "khác khái niệm" (gồm cặp full A-5904_2019-p001-166) vào errata trực tiếp; cặp tranh cãi A-1154_2024-395 kiểm lại; (c) quy tắc "tối thiểu một phía đã thỏa" viết thành mã có test (`atom_rules.one_sided_satisfied`, 10 mẩu) và đưa vào kiểm AI | như trên; `data/interim/errata_atoms_v2.csv` (65 mẩu: 29 DR8, 2 DR8 cùng văn bản — gồm A-2388_2024-p129-003 KDIGO, 5 giá trị nước ngoài sai câu hỏi, 9 tối thiểu một phía, 15 giá trị nước ngoài nằm trong giới hạn Bộ Y tế — vòng 2b do trọng tài phát hiện, 5 cặp khác khái niệm, 1 khoảng, 1 lỗi mã hóa mức trần F-tb-282); 58 rời conflict; 19 thuộc H1 (15 rời conflict); Addendum §11.1, D67 | XONG |
| rev-clinician#3 (tầng "ít rủi ro") | Bỏ nhánh slot 'procedure' và thời gian giây/phút; loại mẩu acuity cao; đổi tên "chênh số nhỏ (quy tắc mã)"; còn 16/622 mẩu (8 thuộc H1); test BCG/corticoid (slot procedure, acuity cao) | `src/vnsoc/analysis/atom_rules.py`; Addendum §10.5; khóa `lowstakes.*` | XONG |
| rev-methods#2 (cận xấu nhất) | Thay bằng điểm đảo chiều: PPV nhãn 4 và tỉ lệ bỏ sót mồi tại đó Δ hiệu chỉnh / cận dưới của nó chạm 0; test nghiệm đóng; cận xấu nhất chỉ còn mô tả | `label_audit.tipping_points`; `tests/test_analysis_m2_audit.py`; Addendum §7 | XONG |
| rev-methods#3c, rev-feasibility#6, rev-novelty#4 (tái lập chỉ qwen/L4) | Chạy lặp 150 yêu cầu mỗi mô hình trên A10G: qwen 150/150 giống hệt; sailor2 văn bản 52,0% (nhãn 97,2%), vistral 80,7% (97,9%); container thứ ba trùng lượt gốc 30/30 → khác biệt giữa container. Câu chữ thu hẹp: tái lập ở mức nhãn; chỉ qwen tái lập tuyệt đối. Runner ghi GPU/driver/thư viện CUDA/mã container | Addendum §5; `review/runs/agreement_2026-11-18.json`; khóa `repro.*` | XONG |
| rev-methods#4 (thứ tự hàng đợi theo văn bản; bước (d)) | Thứ tự mẩu ngẫu nhiên có seed (QUEUE_SEED 20261001) trong mỗi khối, vẫn gom cửa sổ và 5 mẫu liền nhau; test; tệp yêu cầu dựng lại — 10% đầu khối greedy 4.096 của qwen (921/9.212 yêu cầu) phủ 22/25 văn bản, chênh tỉ trọng văn bản tối đa 4,2 điểm %; bước (d) viết lại: chỉ RQ3, theo từng mô hình | `src/vnsoc/run/plan.py`; `tests/test_runners.py`; Addendum §4, §5 | XONG |
| rev-feasibility#3 (hệ số đệm, bootstrap, sổ chi) | Đo trực tiếp đệm prompt cho sailor2/vistral (khớp sàn giải mã của phản biện); hệ số riêng 0,48/0,75/0,59; bootstrap một lần mỗi ô; dự báo 28,66 USD (P90 29,93); sổ ghi khởi động + 240 s chờ tắt; trần con từng job; trần Modal đề xuất ≥ 36 USD | `src/vnsoc/run/forecast.py` (+ test); `results/run_forecast.json`; Addendum §5 | XONG (trần CHỜ HG4.16) |
| rev-feasibility#4 (phương án vượt) | Viết lại: kích hoạt theo từng mô hình sau 10% mẫu A2 và sau mỗi khúc; (a) bỏ mẩu kiểm bộ chấm, (b) chuyển trần con dư, (c) tác giả nâng trần, (d) cắt mẫu A2 còn lại của mô hình đó (chỉ RQ3); bỏ bước kéo lịch; dự phòng L4 chỉ cho khối chưa bắt đầu, A2 greedy và mẫu cùng GPU | Addendum §5 | XONG |
| rev-novelty#1 (nhãn 4 chặt) | Biến thể đối xứng (mồi trùng giá trị Bộ Y tế cùng tham số cũng bị rút: 12/242 mồi so với 78/242 giá trị nước ngoài); thang quy nguồn khám phá (registered → N1 → param → slot → all); bản thảo sửa phạm vi 'param' | `sensitivity_m2.decoy_strict`, `h1_ladder` (+ test); khóa `strict4.n_h1_decoy_param`; Addendum §10.3; bản thảo (Methods (c), Limitations, Discussion đoạn Feng, Table 4, Figure 2B) | XONG |

## Minor

| Mục | Đã làm | Trạng thái |
|---|---|---|
| rev-editor#5 | Mẩu kiểm bộ chấm xếp cuối thứ tự nhánh Claude (`claude_arm.atom_order(last=…)`, test) | XONG |
| rev-editor#6 | Bản ghi Claude: temperature null, max_tokens 1.024, lý do dừng chuẩn hóa (max_tokens→length), mã mô hình API (`collect.py`, test) | XONG |
| rev-editor#7 | Chạy lặp A10G cả 3 mô hình; bản thảo bỏ các câu laptop/"part of the matrix" | XONG |
| rev-editor#8 | Câu H2 viết điều kiện; README Zenodo: đồng tác giả "are scheduled to check" (zip dựng lại, SHA cf1dfa24…) | XONG |
| rev-editor#9 | Addendum §14: đính chính câu "No LLM is used as a judge" (bộ tách đáp án, nhãn tham chiếu AI của kiểm nhãn); bỏ tên workspace khỏi Addendum | XONG |
| rev-editor#10 | §7: cỡ mẫu dự kiến, tập con 60 câu (20 L4 + 10 mồi + 30 khác, seed 20261123), B = 10.000 (mã mặc định đổi theo) | XONG |
| rev-clinician#4 | §10.4: MCQ của mẩu errata cũng bị loại | XONG |
| rev-clinician#5, rev-novelty#7 | Phạm vi kiểm của người ghi rõ (phía nước ngoài và ghép cặp chỉ AI kiểm; phần B không phát hiện lỗi bảng tham chiếu) — Phụ lục A §8, Addendum §12; phần D (người kiểm 30 bản ghi nước ngoài) là lựa chọn của tác giả ở HGM2 | XONG (lựa chọn CHỜ) |
| rev-clinician#6 | "bound" → "probe" (bản thảo) | XONG |
| rev-clinician#7 | Câu "concordant không phải liều đúng" trong Methods; không dùng "correct dose"/"safe" (grep sạch) | XONG |
| rev-clinician#8 | Phạm vi nhãn 4 chặt khớp §10.3 (khóa param 78/242; mồi 12/242) | XONG |
| rev-clinician#9 | Phụ lục A §5: đồng thuận theo từng người kiểm; 'AI clinician reviewer' → vai AI | XONG (Phụ lục) |
| rev-methods#5 | errata.n_h1_atoms tính từ khung phân tích (loại mẩu kiểm bộ chấm): v1 là 15; v2 là 19 (15 rời conflict); §10.4 dùng trạng thái đã sửa làm phân tích chính, phân tích loại bỏ báo bên cạnh | XONG |
| rev-methods#6 | H2 không hiệu chỉnh (ghi rõ); ngưỡng abstract thêm độ nhạy cờ mồi | XONG |
| rev-methods#7 | Lực báo dạng khoảng (giải tích deff 3 → mô phỏng); u = 2 trên M = 3 | XONG |
| rev-methods#8 | `load_frozen` báo lỗi khi thiếu danh sách mẩu kiểm bộ chấm hoặc lệch băm đăng ký; `verify_frozen` kiểm mọi dòng SHA256SUMS (đính chính dòng 5904_2019) | XONG |
| rev-methods#9 | B.20 báo thêm trên tập sau sửa errata (§13) | XONG |
| rev-methods#10 | Ngày mở khóa: hạn trả 04/12, muộn nhất 11/12/2026 | XONG |
| rev-methods#11 | Thử cửa sổ A1 trên A10G: 90/90 giống hệt → ghi hạn chế nhỏ cho s1 | XONG |
| rev-methods#12 | So sánh Claude–mô hình mở trên mẩu chung; log-prob thiếu ở Claude. **Phát hiện kèm theo:** runner chưa từng yêu cầu log-prob (bản đăng ký §2.5 yêu cầu, Addendum 1 hứa kiểm) — đã bật `logprobs`, kiểm trên A10G 30/30, đầu ra không đổi; `logprob_answer` = trung bình log-prob đoạn đáp án | XONG |
| rev-feasibility#5 | Số câu chạm trần theo từng GPU (A10G: sailor2 8/30 mẫu A2) | XONG |
| rev-feasibility#7 | HG4.16 chặn T5.2/T5.3; ngày sớm nhất trong cấu hình + runner; T5.5 (chờ người dùng miễn) và phụ thuộc T5.6C vào HG4.5 ghi trong HGM2 | XONG (một phần CHỜ) |
| rev-feasibility#8 | Nhánh Claude bắt đầu ngay sau HG4.14 + HG4.11/HG4.17; dự phòng API còn ~5 USD (P90 3,7) | XONG |
| rev-feasibility#9 | Thử ngắt–chạy tiếp thật ở khúc 1 của lượt chạy chính đầu tiên (đã ghi vào kế hoạch chạy) | CHỜ (lượt chạy) |
| rev-novelty#3 | Bản thảo thống nhất "self-hosted open weights on a rented cloud GPU" (grep sạch 'run locally', 'part of the matrix', 'laptop-to-laptop') | XONG |
| rev-novelty#5 | Mẫu số ghi rõ tập (DR3 622; 663 gồm mẩu kiểm bộ chấm) | XONG (Addendum) |
| rev-novelty#6 | Đã trích hasan2026english, gabriel2026safety, liu2026guidelineconflicts, fu2026sinousdrugqa; Zhou 2026 thêm vào Table 1; ChronoEvo trích tại câu 'value by value'; Wang & Suresh: phát hiện ngôn ngữ khôi phục (ghi TODO đối chiếu bản gốc). Không thêm dòng Hasan vào Table 1 (ghi chú tài liệu không đủ chi tiết từng ô — không đoán); EM-BENCH, MEB chưa có trong references.yaml (chồng lấn thấp) | XONG (một phần có lý do) |
