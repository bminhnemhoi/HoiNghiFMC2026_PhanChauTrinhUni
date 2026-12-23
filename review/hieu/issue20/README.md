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

## Kết quả bước 2 (17/12/2026): cả 7 mô hình đã chạy xong trên Modal

AI-assisted (Claude Code) chạy theo lệnh của Hiếu. Cổng đăng ký mở (Addendum 6 nộp OSF 15:09 ngày 16/12). Mỗi mô hình: 1210/1210 câu, không dòng trùng `request_id`, `gave_up` rỗng, không câu bị cắt dở, không có `.resend.json`, SHA-256 tính lại ở máy khớp tệp `.sha256`. **Không ai mở `.jsonl` để đọc đáp án và chưa chấm điểm.** Ba tệp mỗi mô hình nằm ở `C:\Users\ngoda\vnsoc_extension_out\` (ngoài repo), gửi riêng cho Minh.

| Mô hình | Phiên chạy | SHA-256 của `.jsonl` |
| --- | --- | --- |
| gemma3_12b | lượt 1 | `39432ce7fa28568f5c70db6c38131418e6de1d96d0073e2229d3bccccdd37461` |
| ministral3_14b | lượt 1 | `30f0debebde1d1fe2471f9ef3c1c25d6bf9325d9645e30c1d5f6da8bc27947d2` |
| phi4_14b | lượt 1 (chạy hai lần) | `c78f3e141e5eaf80c2296ea1fa5db5109c705b688f548654408b086468f9dac5` |
| gemma3_27b | lượt 2 | `6b79af3fae0f6b21c7bbd2075f53f5cb42e68694b2ac19ff8a4c8832f01e796f` |
| qwen35_9b | lượt 2 | `76565959457601d314d21465d6a8f35afa5770507c1ffe2861ea19dc918c70bc` |
| qwen35_27b | lượt 3 (bị ngắt một lần, chạy tiếp) | `88208daca9a3d26a80f5a25f79217231917eb615b57ca1ddfb79dd8b27454608` |
| medgemma_27b | lượt 4 (chỉ mô tả) | `8da0e57cfc4d006fbfd1811c92edc3e942798b2a0c229d68ef59b113aed4ce86` |

**Tốc độ thật so với ước lượng bước 1:** `qwen35_27b` chỉ khoảng 9 giây mỗi câu (khoảng 3,5 giờ GPU), không phải 8 giờ như ước từ một câu kiến thức chung; `phi4_14b` chậm hơn ước khoảng gấp đôi (khoảng 15 giây mỗi câu). Ước lượng từ một câu khi `--check` không đủ tin để đặt giới hạn thời gian.

**Chi phí thật** (`modal billing`, tháng 12/2026): các app `issue20-extension-run` tổng khoảng 22 USD, gồm bước 1, hai container `phi4_14b` chạy trùng và phiên `qwen35_27b` bị huỷ; credit của Modal bù hết, hoá đơn 0 USD. Sổ `modal_cost_ledger.csv` ở máy ghi cao hơn thực tế vì cộng hệ số 1,35 và không có các phần chạy trùng hay bị huỷ; lấy `modal billing` làm chuẩn.

**Sự cố và bài học:**
1. `phi4_14b` dừng ở 1114/1210 vì giới hạn thời gian của bộ bọc (ước lượng × 1,6) quá ngắn; nay giới hạn do trần chi phí quyết định (`mm = max_minutes`). Chạy tiếp 96 câu còn lại.
2. Sau khi một phiên làm việc đóng, container `phi4_14b` `--detach` vẫn chạy; tôi không nhận ra và khởi động một container thứ hai trên cùng Volume. Hai container ghi cùng một tệp. Tôi dừng bản cũ và chỉ kiểm `request_id` (537 dòng, 537 id khác nhau, 0 trùng, 0 dòng hỏng) trước khi chạy tiếp. **Trước mỗi lần chạy phải kiểm `modal app list` và chỉ chạy một tiến trình.** (`modal app list --json` có trường trạng thái trong mọi bản ghi; lọc bằng từ "stopped" trên toàn bản ghi là sai, đọc đúng cột `State`.)
3. Máy cục bộ: client `modal` kẹt vòng lặp `ConnectionResetError` khi mạng đứt và ghi log 5,3 GB vào thư mục tạm. Với run dài, lọc đầu ra (bỏ traceback) và giới hạn kích thước log; theo dõi bằng `modal app logs <app-id>` thay cho log cục bộ.
4. Sau khi tôi tắt client cục bộ, container `qwen35_27b` nhận tín hiệu huỷ ở câu 518 và dừng (log container ghi "Received a cancellation signal"; tôi chưa rõ cơ chế chính xác dù đã chạy `--detach`); chạy lại cùng lệnh thì tiếp tục từ phần đã ghi (692 câu còn lại). Vì vậy `stats.json` của `qwen35_27b` chỉ ghi phiên cuối (692 câu). Bước tải về và ghi sổ phải làm bằng tay khi client đã tắt.

Việc còn lại thuộc người: gửi riêng ba tệp mỗi mô hình cho Minh, dán bảy SHA-256 vào #20 (bản nháp bình luận ở `issue20_comment_draft.md`). Chấm điểm chỉ làm một lần khi cả bảy đã nộp.
