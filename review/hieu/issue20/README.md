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
