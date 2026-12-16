# Bộ chạy mô hình mới (Addendum 6)

Mỗi mô hình trả lời 1.210 câu ngắn (242 mẩu hướng dẫn × 5 cách hỏi). Không cần dữ liệu riêng, không cần khóa API. Đề cương: [`prereg/addenda/2026-12-16_addendum_6_extension.md`](../prereg/addenda/2026-12-16_addendum_6_extension.md).

**Thứ tự:** Addendum 6 phải nộp lên OSF trước, rồi mới gửi câu hỏi. Cho đến khi repo có tệp `prereg/addenda/addendum_6_filed.json`, script chỉ chạy được ở chế độ kiểm (`--check`: tải mô hình, đối chiếu trọng số, đo tốc độ bằng một câu kiến thức chung, không gửi câu hỏi nghiên cứu). Có tệp đó rồi thì `git pull` và chạy thật.

## Phân công

| Phiên | Mô hình (`MODELS`) | Máy | Ước lượng |
|---|---|---|---|
| Minh, laptop | `gemma3_4b`, `qwen35_4b`, `medgemma_4b`, `llama31_8b` | RTX 4050 6 GB | 0,5–1,5 giờ mỗi mô hình |
| Hiếu 1 | `gemma3_12b`, `ministral3_14b`, `phi4_14b` | Kaggle T4 ×2 | khoảng 5–6 giờ |
| Hiếu 2 | `gemma3_27b`, `qwen35_9b` | Kaggle T4 ×2 | khoảng 5–6 giờ |
| Hiếu 3 | `qwen35_27b` | Kaggle T4 ×2 | khoảng 5–6 giờ |
| Hiếu 4 | `medgemma_27b` | Kaggle T4 ×2 | khoảng 4 giờ |

Giờ trên Kaggle là ước lượng, chưa đo. Nếu thiếu thời gian, ưu tiên theo thứ tự phiên 1 → 2 → 3; `medgemma_27b` chỉ dùng để mô tả.

## Chạy trên Kaggle

1. Đăng nhập Kaggle, xác minh số điện thoại (để dùng GPU và Internet).
2. *Create → New Notebook → File → Import Notebook*, chọn `extension/kaggle_extension.ipynb`.
3. *Settings*: Accelerator **GPU T4 x2**, Internet **On**, notebook để **Private**.
4. Trước khi Addendum 6 nộp OSF: để `CHECK_ONLY = True`, chạy thử cả 7 mô hình một lần. Phần lớn thời gian là tải mô hình. Gửi lại các dòng có `tokens_per_s` và `hours_at_100_tokens` để chia lại phiên theo tốc độ đo được.
5. Sau khi nộp: đặt `CHECK_ONLY = False`, sửa `MODELS` theo bảng trên rồi **Save Version → Save & Run All**. Có thể đóng trình duyệt.
6. Xong thì tải `out.zip` ở tab *Output*.

Phiên bị ngắt giữa chừng: thêm output của phiên đó làm *Input* của notebook rồi chạy lại. Câu đã có sẽ không chạy lại.

## Chạy trên máy có GPU

Cần Ollama đúng bản 0.40.21, Python 3.10 trở lên, `pip install requests pyyaml`.

```
python extension/run_extension.py --list
python extension/run_extension.py --model gemma3_12b --pull --check
python extension/run_extension.py --model gemma3_12b --out out
python extension/resend_incomplete.py --model gemma3_12b --out out
```

Lệnh cuối tìm các câu bị máy chủ cắt dở mà không báo lỗi (thiếu `done_reason`) rồi gửi lại, tối đa ba lần tính cả lần đầu (D104). Chạy lệnh này trước khi xóa mô hình; không có câu nào bị cắt thì lệnh không gửi gì. Kiểm mọi tệp: `python extension/resend_incomplete.py --check --out out`.

## Gửi kết quả

- Gửi **riêng** cho Minh (Drive hoặc Zalo) cả ba tệp của mỗi mô hình: `.jsonl`, `.stats.json`, `.sha256` (và `.resend.json` nếu có). Không đưa tệp `.jsonl` lên GitHub hay Kaggle công khai.
- Dán nội dung tệp `.sha256` vào issue để có dấu vết thời gian.
- **Không mở tệp `.jsonl` để đọc câu trả lời và không tự chấm.** Câu trả lời chỉ được chấm một lần, khi đủ chín mô hình.

## Khi script báo `STOP`

Script từ chối chạy khi tệp câu hỏi, bản Ollama hoặc trọng số khác giá trị đã đăng ký. Đừng sửa giá trị trong `configs/extension.yaml`: dán nguyên dòng `STOP` vào issue. Nếu dòng `STOP` nói "chưa có bản ghi nộp OSF" thì chỉ cần chờ Minh nộp xong rồi `git pull`.
