# Việc cần BẠN làm (tự sinh — đừng sửa tay)

Cập nhật: 2026-10-14T21:26:42+07:00. Làm xong việc nào thì gửi trong Claude Code một tin nhắn có dòng BẮT ĐẦU bằng `XONG <mã>` (ví dụ `XONG HG0.3 Llama: đang chờ`) kèm thông tin được yêu cầu.

## HG3.5 — Kiểm tra 100% mẩu xung đột theo bảng tiêu chí (lượt 1) (HẠN 2026-11-01)

Việc lớn nhất của bạn (40–70 giờ trong khoảng 18/10–1/11, tức 3–5 giờ mỗi ngày; trên đường găng). Mở review/ui/conflicts.html bằng trình duyệt, đọc review/adjudication_rubric.md.
Với từng mẩu xung đột: đúng bệnh? đúng quần thể? đúng can thiệp? giá trị có điều kiện đi kèm bị bỏ sót? giá trị nước ngoài đúng quần thể tương ứng? → pass/fail + lý do.
Xuất CSV từ UI và lưu thành review/adjudication/conflicts_pass1.csv. Có thể làm từng phần; Claude tính tiến độ khi bạn hỏi.
Gõ: XONG HG3.5 đã kiểm <n> mẩu.

Xong khi: 100% mẩu xung đột có quyết định pass/fail

## HG3.6 — Kiểm chất lượng trích xuất trên 200 mẩu phân tầng (HẠN 2026-10-27)

Mở review/qc/extraction_sample.csv (200 dòng). Với mỗi dòng đối chiếu PDF: giá trị, đơn vị, quần thể, can thiệp có đúng không (cột correct = 1/0, ghi lỗi). Lưu thành review/qc/extraction_sample_checked.csv.
Gõ: XONG HG3.6.

Xong khi: 200/200 dòng đã kiểm

## HG3.7 — Kiểm 100 cặp ghép giá trị nước ngoài (HẠN 2026-10-29)

Mở review/qc/pairs_sample.csv (100 dòng): mở link nguồn nước ngoài, kiểm giá trị + quần thể + phiên bản (cột correct = 1/0). Lưu thành review/qc/pairs_sample_checked.csv.
Gõ: XONG HG3.7.

Xong khi: 100/100 cặp đã kiểm

## HG3.9 — Bác sĩ duyệt mẩu xung đột — hoặc xác nhận không có bác sĩ (HẠN 2026-11-05)

Có bác sĩ: gửi review/clinician_packet/ cho bác sĩ, nhận lại file đã điền và lưu thành review/clinician/returned.csv. Gõ: XONG HG3.9 bác sĩ <tên, chuyên khoa> đã duyệt <n> mẩu.
Không có bác sĩ: gõ XONG HG3.9 không có bác sĩ (bài nhắm JMIR Med Inform/IJMI và nêu giới hạn).

Xong khi: Có file bác sĩ trả về, hoặc xác nhận không có bác sĩ

## HG5.9 — Đăng ký tham dự FMC (nếu abstract được nhận) (HẠN 2026-11-30)

Ban tổ chức thông báo trước 15/10. Được nhận: đăng ký và đóng phí theo hướng dẫn của hội nghị trước 30/11. Không được nhận: báo lại để Claude bỏ các việc FMC.
Gõ: XONG HG5.9 <đã đăng ký / không được nhận>.

Xong khi: Đã đăng ký hoặc đã báo không được nhận

