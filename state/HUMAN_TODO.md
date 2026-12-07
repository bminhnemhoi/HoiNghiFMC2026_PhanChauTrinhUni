# Việc cần BẠN làm (tự sinh — đừng sửa tay)

Cập nhật: 2026-12-07T23:48:08+07:00. Làm xong việc nào thì gửi trong Claude Code một tin nhắn có dòng BẮT ĐẦU bằng `XONG <mã>` (ví dụ `XONG HG0.3 Llama: đang chờ`) kèm thông tin được yêu cầu.

## HG3.13 — Kiểm lại lần hai 20% mẩu xung đột (độ tin cậy nội bộ) (HẠN 2026-11-22)

Sau ít nhất 7 ngày kể từ lượt 1: mở review/ui/conflicts.html ở chế độ “lượt 2” (mẫu ngẫu nhiên 20%, ẩn quyết định cũ), kiểm lại như lượt 1, xuất review/adjudication/conflicts_pass2.csv.
Gõ: XONG HG3.13.

Xong khi: Đủ mẫu 20%

## HG4.5 — Công bố Zenodo v1 và tải addendum lên OSF (HẠN 2026-11-13)

1. Làm theo state/gates/HG4.5_zenodo.md: mở bản nháp trên zenodo.org (hoặc tạo mới, tải file trong release/zenodo_v1/), kiểm tác giả, giấy phép, mô tả; bấm Publish.
2. Trên OSF: thêm prereg/addenda/addendum_1.md vào project (Files) và ghi chú trong phần registration updates.
3. (Tùy chọn) ghi chú arXiv ngắn “bộ dữ liệu + thí điểm” nếu kịp — hỏi Claude soạn.
Gõ: XONG HG4.5 <DOI Zenodo 10.5281/...>.

Xong khi: Có DOI Zenodo

## HG5.9 — Đăng ký tham dự FMC (nếu abstract được nhận) (HẠN 2026-11-30)

Ban tổ chức thông báo trước 15/10. Được nhận: đăng ký và đóng phí theo hướng dẫn của hội nghị trước 30/11. Không được nhận: báo lại để Claude bỏ các việc FMC.
Gõ: XONG HG5.9 <đã đăng ký / không được nhận>.

Xong khi: Đã đăng ký hoặc đã báo không được nhận

## HG7.3 — Trình bày tại FMC (12/12/2026) (HẠN 2026-12-12)

Tập slide manuscript/build/fmc/slides.md (bản đã điền số; Claude có thể xuất PPTX/PDF). Trình bày; ghi lại câu hỏi và góp ý của khán giả, người liên hệ (bác sĩ quan tâm).
Gõ: XONG HG7.3 <góp ý chính>. Nếu abstract không được nhận hoặc bạn không dự: XONG HG7.3 không tham dự.

Xong khi: Đã trình bày

## HG7.2P — Duyệt và gửi E-Poster trả lời email FMC — HẠN 17h00 30/11/2026

Xem manuscript/build/fmc/poster/ (PPTX + PDF), góp ý nếu cần; gửi file trả lời email FMC 17/10. Báo: XONG HG7.2P <ngày giờ gửi>

## HG1.13 — Duyệt và gửi toàn văn (.docx) trả lời email FMC — HẠN 17h00 10/11/2026

Đọc manuscript/build/fmc/fulltext/*.docx (và PDF), góp ý trước 8/11 nếu cần sửa; gửi bằng cách trả lời email FMC 17/10 (nội dung email trong manuscript/build/fmc/fulltext/email_reply.txt). Báo: XONG HG1.13 <ngày giờ gửi>

## HG4.12 — Chuẩn bị máy trước chạy chính: ổ D: trống >= 15 GB, tắt tự cập nhật Ollama, hoãn Windows Update

Làm theo state/gates/HG4.12_machine.md (khoảng 15 phút). Gõ: XONG HG4.12 <số GB trống trên D:>.

Xong khi: Người dùng gõ XONG HG4.12 <GB trống trên D:>; Claude kiểm dung lượng và phiên bản Ollama 0.40.16

## HG4.13 — Gửi gói kiểm cho 2 đồng tác giả (thong.zip, huong.zip) và nhận lại CSV kết quả — hạn đề xuất 04/12/2026

1) Mở review/coauthor_check/HUONG_DAN.md, ghi hạn gửi lại (đề xuất 17h00 04/12/2026) — hoặc ghi hạn trong tin nhắn. 2) Gửi review/coauthor_check/thong.zip cho Ngô Bình Thống (~4,8 giờ: 80 mẩu + 60 câu + 40 mồi) và review/coauthor_check/huong.zip cho Trần Đoàn Mai Hương (~4,9 giờ: 40 mẩu + 180 câu + 10 mồi) qua email/Zalo, kèm lời nhắn: giải nén, mở phieu.html bằng Chrome, làm theo HUONG_DAN.md, không dùng AI, không bàn nhau, gửi lại tệp ketqua_*.csv mới nhất. 3) Khi nhận được, lưu 2 tệp CSV vào review/coauthor_check/returned/ và gõ: XONG HG4.13 <tên 2 tệp>.

Xong khi: Người dùng gõ XONG HG4.13 <đường dẫn 2 tệp ketqua_*.csv đã lưu trong review/coauthor_check/returned/>; Claude chạy scripts/coauthor_check.py import và scripts/analysis/coauthor_agreement.py

## HG4.14 — Tải Addendum 2, 3, 4 (kèm Phụ lục A) lên OSF TRƯỚC yêu cầu chạy chính đầu tiên — chỉ làm khi Claude báo Addendum 4 đã chốt

Khi Claude báo đã chốt: mở https://osf.io/jcwkd → Files, tải lên 4 tệp: prereg/addenda/2026-10-25_addendum_2_atom_freeze.md, prereg/addenda/2026-10-26_addendum_3_question_freeze.md, prereg/addenda/2026-11-18_addendum_4_pre_run.md, review/coauthor_check/addendum4_procedure.md (Phụ lục A). Ghi lại link từng tệp (OSF lưu ngày giờ tải làm dấu thời gian). Gõ: XONG HG4.14 <4 link>.

Xong khi: Người dùng gõ XONG HG4.14 <link OSF của từng tệp>; Claude ghi link + dấu thời gian OSF vào state/gates/HG4.14.txt; runner chính chỉ chạy sau cổng này

## HG4.15 — Tải NGAY Addendum 2 và 3 (đã chốt từ 25–26/10) lên OSF — lấy dấu thời gian sớm

Mở https://osf.io/jcwkd → Files → Upload: prereg/addenda/2026-10-25_addendum_2_atom_freeze.md và prereg/addenda/2026-10-26_addendum_3_question_freeze.md (đã chốt; đính chính của Addendum 3 nằm trong Addendum 4, tải sau ở HG4.14). Ghi link từng tệp. Gõ: XONG HG4.15 <link addendum_2> <link addendum_3>.

Xong khi: Người dùng gõ XONG HG4.15 <link OSF addendum_2> <link addendum_3>

## Việc Claude bị chặn, cần bạn gỡ

- **T5.2** Mô hình mở — A0, A1 (mọi mẩu × VI/EN) + trắc nghiệm A1: Chờ HG4.14: Addendum 2–4 + Phụ lục A phải lên OSF trước yêu cầu chính đầu tiên (runner chặn). Cần một trong hai: (a) người dùng bật Claude in Chrome (/chrome) để Claude tải lên; (b) thêm OSF_TOKEN (osf.full_write) vào .env để chạy scripts/osf_upload_addenda.py; hoặc người dùng tự tải 4 tệp ở state/gates/HG4.14_files.txt lên https://osf.io/s9exr rồi gõ XONG HG4.14 <link>. Mọi thứ khác đã sẵn: launch_main.py check chỉ còn thiếu HG4.14.
