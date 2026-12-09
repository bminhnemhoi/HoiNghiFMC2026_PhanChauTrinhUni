# Việc cần BẠN làm (tự sinh — đừng sửa tay)

Cập nhật: 2026-12-08T22:58:23+07:00. Làm xong việc nào thì gửi trong Claude Code một tin nhắn có dòng BẮT ĐẦU bằng `XONG <mã>` (ví dụ `XONG HG0.3 Llama: đang chờ`) kèm thông tin được yêu cầu.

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

## HG4.18 — Duyệt Addendum 5 (khám phá A5.1–A5.5) để tải OSF trước mở khóa — hạn 10/12/2026

Đọc review/prerun_2026-12-08/addendum5_draft.md (1 trang). A5.1 giá trị nước ngoài/cũ còn giữ khi đưa đúng đoạn MoH (A1→A3) so với giá trị không rõ nguồn; A5.2 mô hình nêu được giá trị nước ngoài khi được nhắc tên hướng dẫn nước ngoài có dùng nó dưới gợi ý Bộ Y tế không (đáp phản biện 'mô hình nhỏ chỉ không biết'); A5.3 phân loại câu L5 bằng luật mã (mồi, đơn vị ×10^k, gần đúng...); A5.4 độ tin cậy log-prob của câu nước ngoài; A5.5 FENG value của GT-FENG v3 từ số đã đăng ký. Tất cả khám phá, không đổi giả thuyết/quy tắc. Phải tải trước khi mở khóa (dự kiến 10–11/12).

Xong khi: Người dùng gõ XONG HG4.18 A (duyệt cả 5) hoặc XONG HG4.18 bỏ=A5.x,... ; Claude đăng ký SHA-256 vào configs/registered_inputs.yaml, viết prereg/addenda/2026-12-0X_addendum_5_exploratory.md, tải OSF bằng scripts/osf_upload_addenda.py trước unlock, ghi DECISIONS

## Việc Claude bị chặn, cần bạn gỡ

- **T5.2** Mô hình mở — A0, A1 (mọi mẩu × VI/EN) + trắc nghiệm A1: Chờ: (1) sailor2_8b chạy chính đang chạy nền trên Modal (15.000/26.120 lúc 22:52, còn ~4–5 giờ, rồi PC 242); (2) lệnh kiểm 'vnsoc.check runs data/runs/open' cần RunRecord do results_main collect tạo, chỉ chạy được SAU sự kiện mở khóa (cần CSV đồng tác giả HG4.13, hạn 10/12, hoặc từ 11/12). Người dùng: giữ laptop mở tới khi sailor2 xong (HG4.12), nhắc Thống/Hương gửi kết quả. Claude: khi sailor2 xong ghi LOG + stats.json; sau mở khóa chạy collect rồi 'vs unblock T5.2' và 'vs done T5.2'.
