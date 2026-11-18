# Trả lời hội đồng M2 (vòng 1 → vòng 2)

Cập nhật: 18/11/2026 (bản đang làm; trạng thái ghi ở từng mục). Thiết kế sau sửa nằm ở bản nháp
`prereg/addenda/2026-11-18_addendum_4_pre_run.md` (tải lên OSF cùng Addendum 2–3 trước yêu cầu chạy chính đầu tiên).
Quyết định của tác giả ngày 18/11/2026 (D61): (1) thêm nhánh KHÁM PHÁ hai mô hình Claude qua API; (2) hai đồng tác giả
kiểm mẫu bằng người; (3) dùng thêm Modal (chờ tác giả duyệt trần + tài khoản).

Ký hiệu trạng thái: **XONG** · **ĐANG** (đang làm, có tệp) · **CHỜ** (chờ kết quả/người dùng).

## Yêu cầu major

| Mục | Việc đã làm | Tệp / bằng chứng | Trạng thái |
|---|---|---|---|
| rev-editor#1, rev-novelty#2 (kiểm bằng người) | Tác giả chọn để đồng tác giả kiểm: mẫu có seed ghi trước (A 100 mẩu H1 vs ảnh trang PDF, seed 20261118; B 200 câu trả lời kiểm bộ chấm gán nhãn mù, lấy dư nhãn 4/mồi/nhãn 6, seed 20261119; C 50 mồi, seed 20261120; chồng lấn 20 + 40 cho đồng thuận người–người); phiếu HTML offline không lộ nhãn AI; mã nhập + đồng thuận (coauthor.*); thủ tục tiếng Anh cho Addendum 4. CRediT 'validation' giữ vì đồng tác giả thực hiện kiểm. | `review/coauthor_check/`, `scripts/coauthor_check.py`, `scripts/analysis/coauthor_agreement.py`, `tests/test_coauthor_check.py` | ĐANG (gói xong — R2.4; chờ đồng tác giả, HG4.13) |
| rev-editor#2, rev-novelty#1, rev-methods#1 (kiểm nhãn sau chạy + hiệu chỉnh phân loại sai) | Hàm rút mẫu kiểm sau chạy phân tầng nhãn × mô hình × ô; hiệu chỉnh ma trận + bootstrap đồng thời + cận xấu nhất; test mô phỏng nhiễu nhãn; ngưỡng PPV nhãn 4 ghi trước | `src/vnsoc/analysis/label_audit.py`, Addendum 4 §7 | ĐANG |
| rev-editor#3, rev-novelty#3, rev-methods#6 (cỡ tập thật + lực M = 3) | Tính bằng mã từ data/frozen; mô phỏng lực với cấu trúc nhóm thật | `src/vnsoc/analysis/analysis_sets.py`, `power_addendum4.py`, Addendum 4 §8 | ĐANG |
| rev-editor#4 (lời tuyên bố vượt thiết kế) | Zenodo: README, giấy phép dữ liệu và mô tả metadata viết lại — hai lượt AI + trọng tài 'separate but not independent checks' (đều là agent Claude), không còn 'independent passes'; thêm cột `decoy_rule` (mirror_arith 131, agent_proposed 102, borrowed 52, mirror_geom 8, mirror_far 6); nêu Addendum 1–4, nhánh Claude khám phá, kiểm bằng người; `tests/test_release.py` qua. Bản thảo: sửa câu chữ (A0–A6, A0 to A4, RQ4 'not run (DR6)', 'No LLM judge', giới hạn Bazerbachi) | `release/zenodo_v1/`, `scripts/build_release.py`; `manuscript/main.md` (R2.8) | XONG (Zenodo; zip dựng lại khi chốt Addendum 4) / ĐANG (bản thảo) |
| rev-editor#5, rev-feasibility#8 (addendum lên OSF trước khi chạy) | Runner (laptop, Modal, batch Claude) từ chối yêu cầu `stage: main` khi cổng tải Addendum 2–4 lên OSF chưa xong; HUMAN_TODO liệt kê đủ ba addendum + tắt tự cập nhật Ollama (HG4.12) | `src/vnsoc/run/engine.py` (require_gate), `state/gates/HG4.12_machine.md` | XONG (mã) / CHỜ người dùng |
| rev-clinician#1 (DR8 giữa văn bản) | Quét bằng quy tắc 100% mẩu conflict (752): gắn cờ 92 mẩu — 49 có giá trị Bộ Y tế của văn bản hiện hành khác trùng giá trị nước ngoài (82 cặp; hợp tập DR8 thì 41 thành concordant, 16 thuộc H1) + 43 theo quy tắc phạm vi; bắt đủ 4 ví dụ và 11 mẩu sốt rét/cúm của reviewer bằng quy tắc chung; 3.111 trùng hợp bị loại có lý do (kiểm độ phủ); kiểm AI A/B/trọng tài đang chạy; errata + độ nhạy 10.4 | `scripts/workflows/errata_atoms.py`, `review/qc/dr8_crossdoc.csv`, `review/qc/errata_atoms/`, `tests/test_errata_atoms.py` (9 qua) | ĐANG (kiểm AI) |
| rev-clinician#2 (cặp partial khác khái niệm) | Khung mẫu 525 cặp partial gây xung đột (403 mẩu); rút 60 cặp phân tầng theo slot_type, tỉ lệ thuận, seed 20261121, + 2 ví dụ reviewer (không tính vào tỉ lệ; A-5904_2019-p001-166 ↔ WHO PEN thực ra là cặp full); kiểm AI A/B (đồng ý 55/62, κ 0,53) + trọng tài 7 mục → **8/60 cặp (13,3%; CP 95% 5,9–24,6%) khác khái niệm**, chủ yếu thuốc đầu tay 4/19; H1–H3 trên cặp full báo ngang kết quả chính (độ nhạy 10.1) | `review/qc/partial_pairs/final.csv` | XONG |
| rev-clinician#3 (nguồn bị thay thế / không phải hướng dẫn) | Gắn cờ ở mức nguồn (222 văn bản: 151 hiện hành, 27 bị thay thế, 15 cập nhật một phần, 29 unclear; 27 non_guideline; mỗi cờ 'bị thay thế' có căn cứ văn bản kế nhiệm/trang chính thức tra 18/11) rồi lan xuống 1.083 bản ghi của 752 mẩu conflict. Trong 663 mẩu conflict có câu hỏi: 50 chỉ xung đột qua nguồn bị thay thế; 71 chỉ qua non_guideline (41 nếu WHO Model Formulary là guideline); còn conflict khi bỏ cả hai loại: 539; chỉ giữ bản xác nhận hiện hành + guideline: 508. Con số 140 của reviewer tái lập được nhưng chỉ 22 mẩu thực sự bị thay thế (nhiều nguồn trước 2016 vẫn hiện hành: IMAI 2011, SEARO 2011…); con số 34 tái lập bằng regex nhưng 4 là JNC7 khớp nhầm chữ 'Pressure'. Đăng ký độ nhạy 'chỉ bản hiện hành + guideline' (Addendum 4 §10) | `data/interim/foreign_record_flags_v1.csv`, `results/tables/conflict_by_foreign_currency.csv`, `scripts/workflows/foreign_flags.py`, `tests/test_foreign_flags.py` (14 qua) | XONG (cờ); độ nhạy trong Addendum 4 |
| rev-clinician#4 (khoảng mã hóa thành điểm) | Quét 766 giá trị có dấu hiệu khoảng; 17 mã hóa lại được, 4 đổi trạng thái (A-2388_2024-p161-100 MMF 18–48 tháng → concordant; A-1019_2025-060, A-1840_2025-028 → concordant; A-5968_2021-p059-441 → conflict); kiểm AI cùng gói | `review/qc/range_as_point.csv` | ĐANG (kiểm AI) |
| rev-clinician#5 (MCQ ngược chiều/vô lý) | Quét 920 câu trắc nghiệm: 30 mục / 120 câu bị cờ (direction 5, logic 16, domain 9, licensing 1); bắt được A-1470_2024-013, A-5968_2021-p117-049 và ca MMF; kiểm AI A/B (đồng ý 26/30, κ 0,74) + trọng tài 4 mục → **18 mục erratum = 72 câu**; trắc nghiệm H1 báo có/không các câu này (độ nhạy 10.4) | `review/qc/mcq_scan.csv`, `review/qc/mcq_errata/`, `data/interim/errata_questions_v1.csv` | XONG |
| rev-clinician#6 (vignette theo khuôn) | A6 không chạy (DR6) → không kiểm thêm; đoạn giới hạn 'templated vignettes' (650/650 'bệnh viện huyện') cho bài báo | `review/M2/vignette_limitation.md` (khóa qerr.*) | XONG |
| rev-methods#2 (driver dựng khung phân tích) | build_frame từ RunRecord + bộ chấm + atoms_v1; loại 120 mẩu kiểm bộ chấm; split đóng băng, raise khi 'unassigned' | `src/vnsoc/analysis/build_frame.py`, `tests/test_analysis_m2_frame.py` | ĐANG |
| rev-methods#3 (estimand H4/RQ3) | Estimand = tập chạy D30 (như mã); RR_MH và rủi ro pool có trọng số nghịch đảo phân số lấy mẫu (khám phá); runset_v1.json vào bản băm | `src/vnsoc/analysis/weighted.py`; SHA-256 runset_v1.json 2a2ac781e1077bbe9863b742c38fb0e886dbe00b0063c45c739e41b8e7700e5b (Addendum 4) | ĐANG |
| rev-feasibility#1, #2, #7 (dự báo + phương án vượt) | Đo lại thông lượng ở cửa sổ đăng ký (4.096; A2 8.192) n = 30/ô trên câu của mẩu kiểm bộ chấm; dự báo trung bình + P90 (`vnsoc.run.forecast v2`); phương án vượt ghi trước (Addendum 4 §5). Lần đo 18/11 bị dừng vì máy quá tải (RAM, ổ C:) — đo lại khi máy rảnh | `scripts/bench_r22.py`, `src/vnsoc/run/forecast.py` | CHỜ (máy) |
| rev-feasibility#3 (seed mẫu A2) | Seed theo từng yêu cầu (SHA-256), greedy seed 0; bộ dựng chính sinh đủ 78.360 yêu cầu khớp run_plan.json; test 5 mẫu khác seed | `src/vnsoc/run/engine.py`, `plan.py`, `tests/test_runners.py` | XONG |
| rev-feasibility#4 (Modal chia khúc) | Khúc ≤ 500 yêu cầu/≈ 30 phút, ghi sau mỗi khúc, thử lại 3 lần, resume | `scripts/modal_ollama.py` | XONG (mã); chạy thử thật ở R2.10 |
| rev-feasibility#5 (vistral trên Modal) | Dựng bằng /api/create từ spec D33; kiểm blob trọng số; **đính chính**: a754ec11de43 là manifest của tag hf.co, blob trọng số là d7a2da04a18e… | `configs/models.yaml` local_engine, Addendum 4 §1 | XONG (mã) |
| rev-feasibility#6 (sổ chi Modal) | Sổ `state/modal_ledger.csv`, ước chi phí trước mỗi khúc, dừng trước trần; lần 26/10 ghi LOG với giá thật 0,137 USD từ billing | `docs/LOG.md`, `state/modal_ledger.csv` | XONG |
| rev-novelty#4 (Feng 2026: nhãn 4 chặt) | Phân tích độ nhạy 'nhãn 4 chặt' (không trùng giá trị Bộ Y tế nào cùng kiểu/đơn vị trong toàn bộ mẩu đóng băng); trích Feng 2026 | `src/vnsoc/analysis/sensitivity_m2.py`; `manuscript/references.yaml` (feng2026rightnumber) | ĐANG |
| rev-novelty#5 (tài liệu) | Kiểm và thêm Feng, ProbeGuard, Zhou, Gupta, BioPulse + 8 bài mới (13 mục, verify ok); lit-scout đến 11/2026; bảng định vị | `review/lit/2026-10b.md`, `2026-11.md`, `positioning_table.md` | XONG (R2.9) |
| rev-novelty#6 (tương đương Modal cho ô lấy mẫu) | Trước khi một mô hình chạy Modal: ≥ 100 greedy + ≥ 100 A2 lấy mẫu trên cả hai phần cứng, so nhãn và phân phối consistency (KS), mốc so laptop–laptop; H4/RQ3 có/không mô hình đó là phân tích độ nhạy | Addendum 4 §5, R2.10 | CHỜ (tác giả duyệt Modal) |

## Yêu cầu minor

| Mục | Việc đã làm | Trạng thái |
|---|---|---|
| rev-editor#6 | Gộp vào rev-novelty#6 (R2.10); bài nêu phần cứng của từng mô hình | CHỜ |
| rev-editor#7 | Bảng mô tả tập H1 vs xung đột đủ điều kiện còn lại (`results/tables/h1_vs_rest.csv`); bài diễn đạt H1 là ước lượng trên tập có mồi | ĐANG |
| rev-editor#8 | Ô tóm tắt + Limitations nêu DR1 không đạt hai lần, độ chính xác ghép, κ quần thể, KTC bộ chấm tầng xung đột (qua khóa) | ĐANG (R2.8/T4.8) |
| rev-editor#9 | `manuscript/tripod_llm_checklist.md`; Table 1 định vị | ĐANG |
| rev-clinician#7 | Cột low_stakes theo quy tắc mã định trước; H1–H3 loại tầng này (khám phá) | ĐANG |
| rev-clinician#8 | Đếm rò khuôn mẫu bằng regex: 392/3.738 câu (10,5%) có ít nhất một mẫu (khóa qerr.*); nêu là hạn chế | XONG |
| rev-clinician#9 | Bài và abstract nêu không có người kiểm lâm sàng; nhận định lâm sàng gắn 'AI audit' | ĐANG (R2.8) |
| rev-methods#4 | Bảng lỗi bộ chấm theo nhóm tín hiệu trong mẫu kiểm sau chạy (ô A2) và RR_MH tính lại trên nhãn tham chiếu — đăng ký trong Addendum 4 §7 | ĐANG |
| rev-methods#5 | Công thức số xung đột giả B.20 = cận trên CP một phía của hợp (lỗi trích xuất tầng xung đột) ∪ (lỗi ghép) | ĐANG |
| rev-methods#7 | Thứ tự hành động khi vượt, kích hoạt theo giờ đo sau 24 giờ so với P90, mù với đầu ra (Addendum 4 §5) | ĐANG |
| rev-methods#8 | Mốc lặp lại laptop–laptop: đo sơ bộ 18/11 (qwen3 greedy, cùng thiết lập, hai lần nạp): 26/30 giống hệt; chạy lại đủ 234 yêu cầu mẫu 1 khi máy rảnh | ĐANG |
| rev-methods#9 | Bài ghi 'not validated' cạnh π_d, nhãn 1, nhãn 6; mẫu kiểm sau chạy lấy dư decoy_match và nhãn 6 | ĐANG |
| rev-methods#10 | SHA-256 đầy đủ của grader_validation_atoms*.json ghi trong Addendum 4 §14 | XONG |
| rev-feasibility#9 | Runner thoát khi phiên bản/manifest/blob lệch; kiểm máy chủ 11434 không giữ mô hình; ghi biến môi trường + tỉ lệ VRAM; test giả lập lệch phiên bản. Phát hiện 18/11: Ollama đã tự nâng lên 0.40.16 → đăng ký lại 0.40.16 | XONG |
| rev-feasibility#10 | Resume bỏ dòng cuối hỏng, chạy lại yêu cầu lỗi tối đa 3 lần (test); hướng dẫn hoãn Windows Update (HG4.12) | XONG |
| rev-feasibility#11 | Sửa câu 'same request body and greedy decoding'; greedy A2 và mẫu A2 của một mô hình chạy cùng phần cứng (phân phần cứng theo nguyên mô hình) | XONG (Addendum 4 §14) |
| rev-feasibility#12 | Ổ D: hiện còn < 1 GB → HG4.12 (≥ 15 GB trước chạy chính); T5.4 quyết trong Addendum 4 §15; T5.5/T5.6 thay bằng nhánh Claude; sổ chi API có từ khi chạy thử Claude | CHỜ người dùng |
| rev-novelty#7 | Tiêu đề có 'small open-weight'; Description/README sửa (laptop + Modal; mồi theo luật và do agent đề xuất, số theo khóa) | ĐANG (R2.8) |
| rev-novelty#8 | Số câu nhãn 6 lấy từ khóa gv.grader_label6_n (đếm lại từ graded.jsonl: 10, không phải 9); erratum ở Addendum 4 §14 | ĐANG |
