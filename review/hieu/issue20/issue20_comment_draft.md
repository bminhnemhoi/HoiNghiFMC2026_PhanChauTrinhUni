# Bản nháp bình luận cho issue #20 (chưa đăng; Hiếu xem và tự dán)

> Bản nháp do AI (Claude) soạn. Hiếu kiểm lại số liệu trước khi dán.

---

Chạy xong cả 7 mô hình của Addendum 6, bước 2.

**Lưu ý: tôi chạy trên Modal (`T4:2`, tài khoản cá nhân), không phải Kaggle**, nên hai bình luận trước của Minh về Kaggle không áp dụng cho các lượt này. Cấu hình vẫn theo `configs/extension.yaml` và `extension/run_extension.py` (manifest và trọng số khớp, không có dòng `STOP`).

SHA-256 của `<model>.jsonl` (mỗi mô hình đủ 1210/1210 câu, không dòng trùng, `gave_up` rỗng, không có `.resend.json`):

| Mô hình | SHA-256 |
| --- | --- |
| gemma3_12b | `39432ce7fa28568f5c70db6c38131418e6de1d96d0073e2229d3bccccdd37461` |
| ministral3_14b | `30f0debebde1d1fe2471f9ef3c1c25d6bf9325d9645e30c1d5f6da8bc27947d2` |
| phi4_14b | `c78f3e141e5eaf80c2296ea1fa5db5109c705b688f548654408b086468f9dac5` |
| gemma3_27b | `6b79af3fae0f6b21c7bbd2075f53f5cb42e68694b2ac19ff8a4c8832f01e796f` |
| qwen35_9b | `76565959457601d314d21465d6a8f35afa5770507c1ffe2861ea19dc918c70bc` |
| qwen35_27b | `88208daca9a3d26a80f5a25f79217231917eb615b57ca1ddfb79dd8b27454608` |
| medgemma_27b | `8da0e57cfc4d006fbfd1811c92edc3e942798b2a0c229d68ef59b113aed4ce86` |

Tôi tính lại SHA-256 ở máy và khớp với tệp `.sha256`. Tôi không mở `.jsonl` để đọc đáp án và không chấm điểm.

**Hai lần chạy bị ngắt, đã chạy tiếp từ phần đã ghi (cơ chế resume của `run_extension.py`):**
- `phi4_14b`: lần đầu dừng ở 1114/1210 vì giới hạn thời gian trong wrapper của tôi quá ngắn; lần hai chạy nốt 96 câu. Ngoài ra có một lần Modal preempt.
- `qwen35_27b`: container bị huỷ ở câu 518 khi tôi tắt client cục bộ; chạy lại 692 câu còn lại. Vì vậy `stats.json` chỉ ghi phiên cuối (692 câu).
- Sự cố của tôi: một lần tôi vô tình chạy hai container `phi4_14b` cùng lúc trên cùng Volume. Tôi dừng bản cũ và kiểm `request_id` trên tệp (537 dòng, 537 id khác nhau, 0 trùng) trước khi chạy tiếp. Kết quả cuối vẫn 1210/1210, không trùng.

**Chi phí (Modal billing, tháng 12):** các app của #20 khoảng 22 USD; credit của Modal đã bù, hoá đơn 0 USD. Phần lớn là `phi4_14b` (chạy lại và chạy trùng) và bước kiểm tra; `qwen35_27b`, mô hình chậm nhất, khoảng 4 USD. Không còn lượt chạy Modal nào đang mở cho #20.

Ba tệp mỗi mô hình (`.jsonl`, `.stats.json`, `.sha256`) tôi gửi riêng cho Minh qua [Drive/Zalo — Hiếu điền]; **không đưa `.jsonl` lên GitHub**.
