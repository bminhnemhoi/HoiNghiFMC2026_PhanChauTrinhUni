# Việc cần BẠN làm (tự sinh — đừng sửa tay)

Cập nhật: 2026-12-15T00:25:40+07:00. Làm xong việc nào thì gửi trong Claude Code một tin nhắn có dòng BẮT ĐẦU bằng `XONG <mã>` (ví dụ `XONG HG0.3 Llama: đang chờ`) kèm thông tin được yêu cầu.

## HG4.5 — Công bố Zenodo v1 và tải addendum lên OSF (HẠN 2026-11-13)

1. Làm theo state/gates/HG4.5_zenodo.md: mở bản nháp trên zenodo.org (hoặc tạo mới, tải file trong release/zenodo_v1/), kiểm tác giả, giấy phép, mô tả; bấm Publish.
2. Trên OSF: thêm prereg/addenda/addendum_1.md vào project (Files) và ghi chú trong phần registration updates.
3. (Tùy chọn) ghi chú arXiv ngắn “bộ dữ liệu + thí điểm” nếu kịp — hỏi Claude soạn.
Gõ: XONG HG4.5 <DOI Zenodo 10.5281/...>.

Xong khi: Có DOI Zenodo

## HG6.2 — Kiểm tay bộ tách đáp án (HẠN 2026-12-06)

Mở review/parser_check/sample.csv (500 dòng, 8–12 giờ): mỗi dòng có đầu ra gốc của mô hình và giá trị bộ tách đọc được. Cột correct = 1/0 (bộ tách đọc đúng giá trị mô hình đã trả lời hay không — KHÔNG chấm đúng/sai y khoa). Lưu thành review/parser_check/sample_checked.csv.
Gõ: XONG HG6.2.

Xong khi: Mẫu đã kiểm đủ

## HG7.3 — Trình bày tại FMC (12/12/2026) (HẠN 2026-12-12)

Tập slide manuscript/build/fmc/slides.md (bản đã điền số; Claude có thể xuất PPTX/PDF). Trình bày; ghi lại câu hỏi và góp ý của khán giả, người liên hệ (bác sĩ quan tâm).
Gõ: XONG HG7.3 <góp ý chính>. Nếu abstract không được nhận hoặc bạn không dự: XONG HG7.3 không tham dự.

Xong khi: Đã trình bày

## HG4.13 — Gửi gói kiểm cho 2 đồng tác giả (thong.zip, huong.zip) và nhận lại CSV kết quả — hạn đề xuất 04/12/2026

1) Mở review/coauthor_check/HUONG_DAN.md, ghi hạn gửi lại (đề xuất 17h00 04/12/2026) — hoặc ghi hạn trong tin nhắn. 2) Gửi review/coauthor_check/thong.zip cho Ngô Bình Thống (~4,8 giờ: 80 mẩu + 60 câu + 40 mồi) và review/coauthor_check/huong.zip cho Trần Đoàn Mai Hương (~4,9 giờ: 40 mẩu + 180 câu + 10 mồi) qua email/Zalo, kèm lời nhắn: giải nén, mở phieu.html bằng Chrome, làm theo HUONG_DAN.md, không dùng AI, không bàn nhau, gửi lại tệp ketqua_*.csv mới nhất. 3) Khi nhận được, lưu 2 tệp CSV vào review/coauthor_check/returned/ và gõ: XONG HG4.13 <tên 2 tệp>.

Xong khi: Người dùng gõ XONG HG4.13 <đường dẫn 2 tệp ketqua_*.csv đã lưu trong review/coauthor_check/returned/>; Claude chạy scripts/coauthor_check.py import và scripts/analysis/coauthor_agreement.py

