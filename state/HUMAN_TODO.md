# Việc cần BẠN làm (tự sinh — đừng sửa tay)

Cập nhật: 2026-10-08T10:43:09+07:00. Làm xong việc nào thì gửi trong Claude Code một tin nhắn có dòng BẮT ĐẦU bằng `XONG <mã>` (ví dụ `XONG HG0.3 Llama: đang chờ`) kèm thông tin được yêu cầu.

## HG2.9 — Nộp đăng ký trước trên OSF (HẠN 2026-10-07)

1. osf.io → tạo project “Whose Standard of Care?” → Registrations → New registration → mẫu “OSF Preregistration”.
2. Chép từng phần từ prereg/osf_preregistration.md; đính kèm thư mục prereg/analysis_plan (nén zip).
3. Có thể chọn embargo (vẫn có dấu thời gian, công khai sau). Bấm Submit.
Gõ: XONG HG2.9 <link OSF hoặc DOI 10.17605/...>.

Xong khi: Có link/DOI đăng ký

## HG5.9 — Đăng ký tham dự FMC (nếu abstract được nhận) (HẠN 2026-11-30)

Ban tổ chức thông báo trước 15/10. Được nhận: đăng ký và đóng phí theo hướng dẫn của hội nghị trước 30/11. Không được nhận: báo lại để Claude bỏ các việc FMC.
Gõ: XONG HG5.9 <đã đăng ký / không được nhận>.

Xong khi: Đã đăng ký hoặc đã báo không được nhận

## HG2.6c — Quyết định pháp lý: giá trị trích từ hướng dẫn ESC/ESH (thông báo bản quyền và opt-out khai thác dữ liệu/AI của ESC)

Kiểm kho tăng huyết áp (review/foreign_audit/hypertension.md mục S6, 2/10/2026) thấy trang escardio.org ghi: hướng dẫn ESC chỉ dùng cá nhân/giáo dục, phi thương mại; ESC bảo lưu quyền cấp phép dùng ESC Guidelines cho mô hình AI (opt-out Điều 4(3) Chỉ thị EU 2019/790) và mọi việc dùng nội dung ESC trong phần mềm/mô hình/thuật toán cần giấy phép. Kho đang có khoảng 37 bản ghi giá trị từ ESC/ESH (35 ở nhóm tăng huyết áp, từ bộ slide ESC/ESH 2018), chỉ gồm CON SỐ + trích dẫn + vị trí, không chép đoạn văn (quy tắc 7). Chọn một: (A) giữ như chủ trương hiện tại — chỉ dùng con số kèm trích dẫn như trích dẫn học thuật thông thường, không phát hành văn bản ESC, không huấn luyện mô hình; ghi rủi ro trong bài; (B) như A, đồng thời bạn gửi email xin phép ESC (Claude soạn sẵn thư) — nếu ESC từ chối thì bỏ; (C) bỏ toàn bộ bản ghi ESC/ESH khỏi kho (mất giá trị EU_UK của tăng huyết áp; thay bằng NICE nếu có). Khuyến nghị của Claude: B. Gõ: XONG HG2.6c <A|B|C> <ghi chú>.

Xong khi: Người dùng chọn A/B/C; Claude ghi vào docs/DECISIONS.md và áp lên kho trước khi đóng băng mẩu v1

