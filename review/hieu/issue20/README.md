# Issue #20, bước 1 (thử máy), chạy trên Modal của Hiếu thay cho Kaggle

AI-assisted (Claude Code). Chạy ngày 16/12/2026 bằng `modal_extension.py` (bộ bọc, chỉ gọi `extension/run_extension.py --model <khóa> --pull --check`; không gửi câu hỏi nghiên cứu, không đọc câu trả lời nào). 2 × Tesla T4 15 GB, Ollama 0.40.21, mô hình xóa sau mỗi lần kiểm. Cả bảy mô hình khớp manifest và trọng số đăng ký (`OK: … as registered`, không có dòng `STOP`).

| Mô hình | tokens_per_s | load_s | hours_at_100_tokens |
| --- | --- | --- | --- |
| gemma3_12b | 21.9 | 69.3 | 1.5 |
| ministral3_14b | 24.8 | 63.9 | 1.4 |
| phi4_14b | 21.4 | 8.5 | 1.6 |
| gemma3_27b | 12.9 | 28.5 | 2.6 |
| qwen35_9b | 35.8 | 27.3 | 0.9 |
| qwen35_27b | **4.2** | 31.4 | **8.0** |
| medgemma_27b | 13.0 | 16.6 | 2.6 |

Tổng ước lượng: 18.6 giờ GPU. `qwen35_27b` một mình 8.0 giờ (gấp hơn ba lần gemma3_27b cùng cỡ), vượt khoảng "5–6 giờ" trong issue #20. Đây là số từ **một** câu kiến thức chung, nên chỉ là ước lượng; độ dài câu trả lời thật có thể khác.

Chi phí Modal (nếu bước 2 chạy ở đây): 2 × 0,59 × 1,35 ≈ 1,59 USD/giờ theo hệ số của `scripts/modal_ollama.py` → khoảng 29,6 USD cho 18,6 giờ (25,5 USD nếu bỏ `medgemma_27b`). Bước 1 tốn khoảng 0,5 USD (215 giây + 968 giây GPU × 1,59 USD/giờ, tính theo hệ số trên; hóa đơn thật xem ở trang Billing của Modal).

Tệp: `check_output.txt` (nguyên các dòng kiểm), `modal_extension.py` (bộ bọc, không đổi tệp nào của repo).

## Bước 2 (chạy thật) trên Modal: `modal_extension_run.py`

Chuẩn bị sẵn, **chưa chạy câu hỏi nghiên cứu nào**. Cách dùng ở đầu tệp. Tóm tắt:

- Mỗi mô hình một container 2 × T4 chạy đúng `extension/run_extension.py` của repo (giữ mọi chốt chặn của nó); tệp kết quả nằm trên một Modal Volume, commit mỗi 2 phút, nên dừng hay bị ngắt thì chạy lại cùng lệnh là tiếp tục. Xong mỗi mô hình, ba tệp `.jsonl`, `.stats.json`, `.sha256` được tải về `~/vnsoc_extension_out` (ngoài repo) và SHA-256 được tính lại. Bộ bọc không mở hay in tệp `.jsonl`.
- **Cổng:** từ chối khởi động khi chưa có `prereg/addenda/addendum_6_filed.json` khớp với văn bản Addendum 6 (đã thử: báo `STOP`, không khởi động container). Sau khi Minh nộp OSF thì `git pull` rồi chạy.
- **Chi phí:** trần `--cap-usd` (mặc định 15) tính từ thời gian thật của từng container; không khởi động mô hình kế tiếp nếu ước lượng vượt trần; mỗi container có giới hạn thời gian cứng. Ước lượng theo mô hình in ra bởi `--dry-run`.
- **Đã thử đường dẫn** bằng `--plumbing-test` (chỉ `--check`): Volume, tải về và sổ chi phí chạy đúng (`gemma3_12b`: 20.9 token/giây, 242 giây, khoảng 0,36 USD theo sổ; sổ tính cả thời gian dựng và tải về nên cao hơn chi phí GPU thuần).
- Gợi ý chia lượt theo bảng ở trên: lượt 1 `gemma3_12b,ministral3_14b,phi4_14b` (khoảng 4,5 giờ, khoảng 8 USD); lượt 2 `gemma3_27b,qwen35_9b` (khoảng 3,5 giờ, khoảng 6,4 USD); lượt 3 `qwen35_27b` (khoảng 8 giờ, khoảng 14,6 USD, nên đặt `--cap-usd` cao hơn mặc định); lượt 4 `medgemma_27b` (chỉ mô tả, khoảng 4,8 USD). Dùng `modal run --detach` cho lượt dài.
- Chưa thử: chạy dài thật, chạy tiếp sau khi bị ngắt, và tải về tệp lớn (chỉ thử được sau khi cổng mở).
