# HG2.9 — Nộp đăng ký trước trên OSF (hạn kế hoạch 7/10 đã qua — nộp càng sớm càng tốt)

**Vì sao vẫn gấp:** giá trị khoa học của bản đăng ký nằm ở chỗ có dấu thời gian TRƯỚC khi đóng băng kho (15/10/2026),
đóng băng mẩu/câu hỏi và TRƯỚC mọi đầu ra của nghiên cứu chính. Trễ vài ngày so với hạn nội bộ không làm hỏng điều đó,
miễn là nộp trước các mốc trên. Addendum 1 đã khai việc đầu ra thí điểm được mở trước khi tải lên OSF.

## Bước 1 — Quyết định 17 mục còn chờ (bạn quyết, Claude không quyết thay)

Mỗi mục đã có phương án mặc định viết sẵn trong bản đăng ký (chi tiết và phương án khác: `review/prereg/response.md`).
Claude khuyến nghị **chấp nhận toàn bộ mặc định**.

| Mục | Mặc định (tóm tắt) |
|---|---|
| D13 | F^MCQ tính mọi ô có token `foreign:`; k^MCQ = số ô nước ngoài |
| D14 | Lớp thuốc nêu không kèm dạng: chấm với từng thành viên, khác nhau → nhãn 5 `underspecified` |
| D15 | Mồi làm tròn chỉ nhận khi khoảng cách nằm trong 0,8–1,25 × khoảng cách chưa làm tròn |
| D16 | Phía thử trước của ô đệm trắc nghiệm: đồng xu có seed 20260926 |
| D17 | Câu điều kiện/dự phòng ở mẩu phân loại chấm theo phương án (b) |
| D18 | OSF "Foreknowledge": *Authors have observed the data, but have not performed the proposed analyses* |
| D19 | Kiểm bộ chấm trên tập giữ riêng (20 mẩu × 3 tầng, ≥ 0,90 và cận dưới ≥ 0,85); mẩu này loại khỏi H1–H4 |
| D20 | Mẩu thí điểm: không dùng kiểm bộ chấm, loại khỏi RQ3, vẫn ở H1–H4; B.1 báo cạnh H1/H3 |
| D21 | Phạm vi "mô hình mở chạy tại chỗ" (không mô hình thương mại); tiêu đề giữ nguyên |
| D22 | Tỉ lệ lỗi quy được nguồn là kết cục mô tả chính đi cùng H1 (không kiểm định) |
| D23 | Phân tích "giá trị biết được" theo ngày cắt dữ liệu là độ nhạy B.26 (không phải phân tích chính) |
| D24 | Kế hoạch diễn giải khi H1/H3 âm tính (không đổi giả thuyết/tập phân tích) |
| D25 | Kiểm toán AI kép + trọng tài thay kiểm tay; báo đồng thuận; kiểm bằng mã 100% |
| D26 | Chạy laptop: Ollama GGUF 4-bit, num_ctx 4096; trắc nghiệm tối đa 384 token; DR6/DR10/DR11 theo laptop |
| D27 | Đồng tác giả (sinh viên, không phải bác sĩ) — vai trò như ghi trong response.md |
| D28 | Phạm vi kho: chỉ văn bản thuộc các họ bệnh của đề cương (configs/corpus_scope.yaml) |
| D30 | Lấy mẫu tập chạy (bạn đã đồng ý 27/9) |

**Bạn chỉ cần gõ một dòng** trong chat, ví dụ: `HG2.9: chấp nhận mọi mặc định D13–D30` (hoặc nêu mục muốn đổi).
Claude sẽ chạy `scripts/prereg_finalize.py accept` (gỡ dấu "[pending author confirmation…]", ghi lời bạn vào
response.md), chụp lại mã băm `scripts/prereg_snapshot.py --pdf`, và dựng gói tải lên `logs/osf_upload/`.

## Bước 2 — Nộp trên OSF (chỉ bạn làm, bằng tài khoản của bạn)

1. osf.io → đăng nhập → tạo project "Whose Standard of Care?" (nếu chưa có).
2. Registrations → New registration → mẫu **"OSF Preregistration"**.
3. Chép từng phần từ `logs/osf_upload/osf_preregistration.md` (bảng ở đầu tệp chỉ rõ mục nào vào ô nào; phần
   "About this file" KHÔNG dán).
4. Đính kèm `logs/osf_upload/analysis_plan.zip` (gói phân tích + SHA256SUMS + addendum) và
   `prereg/osf_preregistration.pdf`.
5. Mục Foreknowledge: chọn theo D18. Có thể đặt embargo (vẫn có dấu thời gian). Bấm Submit.
6. Gõ trong chat: `XONG HG2.9 <link OSF hoặc DOI 10.17605/...>`.

Sau khi bạn báo xong, Claude lưu bản bất biến + mã băm (T2.11) và ghi bằng chứng vào `state/gates/HG2.9_osf.txt`.
