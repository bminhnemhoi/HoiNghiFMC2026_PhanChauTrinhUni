# Biên bản phiên làm việc 23–24/12/2026 (Claude Fable 5.2)

Người lập: trợ lý AI (Claude Opus 5.6), lúc 04:50 ngày 24/12/2026, sau khi phiên Fable 5.2 dừng vì hết hạn mức. Mọi lượt "kiểm độc lập" dưới đây do agent AI làm. Chưa người nào duyệt các phần này.

## 1. Việc đã làm và chất lượng

| Phần | Kết quả | Bằng chứng | Đánh giá |
|---|---|---|---|
| Chạy thử Kaggle T4 | 3 mô hình khớp mọi pin; 0,19 giờ GPU; 0 USD; chỉ câu hỏi ngoài nghiên cứu | `review/method_upgrade_2026-12-23/smoke_t4_result.md` | Xong |
| Quy tắc câu chữ E1–E4 trước khi chấm (D108) | Có câu cố định cho mọi kết cục Hiếu nêu ở issue #27 | `manuscript/jamia/interpretation_rules_addendum6.md` | Xong; tác giả chưa đọc duyệt |
| Bản ngắn theo giới hạn IJMI (D110) | Thân bài 3.984 → 2.849 từ; tóm tắt 273/300; 4 bảng; 4 hình | `review/ijmi_2026-12-24/cut_log.md`, `cut_verify.md` | Tốt: 47 phát hiện đã xử lý, 4 không áp dụng có ghi lý do |
| Mười tài liệu tham khảo mới (D111) | Cả mười `ok` ở bộ kiểm trích dẫn | `review/method_upgrade_2026-12-23/refs_added.md` | Tốt; mới đọc tóm tắt, chưa trích trong bài |
| Driver phụ và cổng Addendum 7 (D112) | 42 khóa; 121 test | `review/method_upgrade_2026-12-23/extension_companion_verify.md` | Tốt: 28 phát hiện đã xử lý; chưa chạy trên dữ liệu thật |
| Kế hoạch phân tích dữ liệu đã lưu (S1–S7) và nháp Addendum 7 (D113) | 93 mục đăng ký đã rà; 22 mục chưa báo cáo, 35 báo cáo một phần | `stored_upgrades_spec_v2.md`, `addendum7_draft_stored.md`, `stored_upgrades_v2_verify.md` | Tốt: 34 phát hiện đã xử lý; chưa tính phân tích nào |
| Mã phân tích phiên cue (D113) | Đã vá theo 12 phát hiện; test đi kèm | `cue_analysis_verify.md` | Khá: bản vá chưa được kiểm độc lập |
| Runner và kernel Kaggle phiên cue (D113) | Đã dựng, chưa chạy | `cue_runner_review.md` | **Chưa đạt:** 7 lỗi lớn, chưa sửa lỗi nào |
| Mô phỏng thiết kế phiên cue | Kết quả cho quy tắc cũ | `cue_design_sim.md` (đã gắn cảnh báo) | **Đã cũ:** phải chạy lại |

## 2. Kiểm tra lúc lưu

- **Test:** 2.601 trên 2.601 test qua, không test nào lỗi hay bị bỏ qua (toàn bộ bộ test, chia năm phần, 04:27–04:54).
- **Sổ số liệu:** 1.997 số; `numbers verify` báo đúng 34 chỗ trống, đều là `ext.*` chờ chấm phần mở rộng; không có số gõ tay.
- **Tệp đăng ký:** băm của hai nhóm "analysis" và "runs" không đổi; `data/frozen/`, `prereg/` không bị sửa.
- **Mã:** ruff qua. **Kế hoạch:** hợp lệ, 88 task.
- **Riêng tư:** không có khóa, tài khoản hay đầu ra làm mù trong các commit. Không câu hỏi nghiên cứu nào đã gửi ra ngoài; không tốn thêm tiền API hay giờ GPU sau lần chạy thử 23/12.
- **Chưa chạy:** lượt kiểm toán độc lập của lệnh `/verify` (agent integrity-auditor).

## 3. Việc còn dở, theo thứ tự

1. Sửa 14 phát hiện của runner (`cue_runner_review.md`), mỗi lỗi lớn kèm một test. Quan trọng nhất: cổng phải đòi đủ băm đầu vào; câu GI/EX/EN trong tệp câu hỏi phải khớp câu đã duyệt; loại `configs/project.yaml` (có ba email) khỏi gói Kaggle.
2. Chạy lại mô phỏng cho cả hai quy tắc; cập nhật `cue_session_spec.md` mục 7–9; viết `experiments/cue/plan_v1.md`; kiểm độc lập. Kịch bản có sẵn: `scripts/workflows/cue_fix_and_review.js` (bước "Apply" cho mã phân tích đã xong phần lớn, kiểm lại trước khi chạy).
3. Ghép một bản Addendum 7 duy nhất (phần dữ liệu đã lưu, D108, ba điểm của D112, kế hoạch phiên cue) và lập `configs/addendum7.yaml`.
4. Sau khi Addendum 7 đã nộp: chấm phần mở rộng một lần (T6.10), rồi `scripts/analysis/extension_companion.py results`.
5. Cài phân tích S1–S7; tạo khóa cho năm nhóm số còn để "—" trong Bảng 3.
6. Dựng phụ lục S1–S8 cho bản ngắn; trích mười tài liệu mới vào bản dài.
7. Trả lời Hiếu ở issue #27 (chưa đăng).

## 4. Việc chỉ tác giả làm được

1. Gộp PR #8 của Hiếu.
2. Đưa 21 tệp của Hiếu từ thư mục Drive `FMC_2027` về `data/runs/extension/raw/`, không mở tệp `.jsonl`.
3. Duyệt ba câu tiếng Việt GI, EX, EN; chọn quy tắc ba hay hai điều kiện và mức A/A 98,75% hay 95% (`configs/cuespec.yaml`).
4. Quyết ba điểm của D112 và các chỗ trong ngoặc vuông của nháp Addendum 7, rồi nộp OSF trước khi chấm phần mở rộng (mục tiêu 2/1/2027).
5. Xác nhận từ hướng dẫn IJMI: chú thích và bảng tóm tắt có tính vào giới hạn không; tiêu đề các mục tóm tắt; kiểu tài liệu tham khảo.
6. Chạy hay bỏ LIK-1 (hạn 27/12); chọn tạp chí cho bản dài; chốt tác giả và CRediT.
7. Gõ `XONG HG4.19 …`, `XONG HG7.3 …`; HG6.2 và HG4.13 vẫn mở.
8. Ba địa chỉ email của nhóm đang công khai trong `configs/project.yaml` trên GitHub: quyết định giữ hay gỡ.
9. Dọn ổ D: `D:\tmp` chiếm 18 GB, ổ còn khoảng 0,6 GB (đã về gần 0 lúc 01:58).

## 5. Bản sao an toàn

- Git: nhánh `t8/gpu-cue-session` (PR #28).
- Ổ C, thư mục `C:\Users\Admin\vnsoc_backup\2026-12-24_0425`:
  - `repo_all_branches.bundle`: toàn bộ lịch sử git (khôi phục: `git clone repo_all_branches.bundle <thư mục>`);
  - `data_runs/`: đầu ra mô hình, 239 tệp, 417 MB, khớp số tệp và số byte với bản gốc; phần làm mù khớp SHA-256. Quy tắc làm mù áp dụng cho cả bản sao: không mở `data_runs/extension/` và `data_runs/backup_D104/`;
  - các tệp chưa commit lúc 04:25.
- Chưa sao lưu: `data/raw`, `data/interim`, `data/processed`, `data/cache` (không nằm trong git, chỉ có trên ổ D).
