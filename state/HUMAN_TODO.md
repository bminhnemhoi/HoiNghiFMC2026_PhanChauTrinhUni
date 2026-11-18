# Việc cần BẠN làm (tự sinh — đừng sửa tay)

Cập nhật: 2026-11-18T14:41:17+07:00. Làm xong việc nào thì gửi trong Claude Code một tin nhắn có dòng BẮT ĐẦU bằng `XONG <mã>` (ví dụ `XONG HG0.3 Llama: đang chờ`) kèm thông tin được yêu cầu.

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

## HGR2.4 — Quyết định: đồng tác giả kiểm mẫu trước chạy chính, hay khai lệch

Xem review/coauthor_check/README.md. Lựa chọn A: hai đồng tác giả kiểm mẫu (khoảng 6–8 giờ mỗi người, trước 12/11), được chuẩn tham chiếu có người và giữ đúng bản đăng ký dòng 44, đây là điểm yếu lớn nhất hội đồng nêu. Lựa chọn B: không kiểm, Addendum 4 khai lệch, bỏ vai 'validation' khỏi CRediT; nhanh hơn nhưng khó qua phản biện Q1. Báo: XONG HGR2.4 A|B <ghi chú>

## HG1.12 — Gửi abstract hoàn thiện (.docx) trả lời email FMC — HẠN 17h00 01/11/2026

Mở email FMC ngày 17/10 (conference@pctu.edu.vn) → Reply, đính kèm 2 file trong manuscript/build/fmc/final/, dán nội dung email Claude soạn sẵn (manuscript/build/fmc/final/email_reply.txt). Nếu chưa điền Google Form 'Presenting Author Information' thì điền luôn. Báo: XONG HG1.12 <ngày giờ gửi>

## HG7.2P — Duyệt và gửi E-Poster trả lời email FMC — HẠN 17h00 30/11/2026

Xem manuscript/build/fmc/poster/ (PPTX + PDF), góp ý nếu cần; gửi file trả lời email FMC 17/10. Báo: XONG HG7.2P <ngày giờ gửi>

## HG1.13 — Duyệt và gửi toàn văn (.docx) trả lời email FMC — HẠN 17h00 10/11/2026

Đọc manuscript/build/fmc/fulltext/*.docx (và PDF), góp ý trước 8/11 nếu cần sửa; gửi bằng cách trả lời email FMC 17/10 (nội dung email trong manuscript/build/fmc/fulltext/email_reply.txt). Báo: XONG HG1.13 <ngày giờ gửi>

## HG4.11 — Khóa API Claude cho nhánh khám phá: thêm ANTHROPIC_API_KEY vào .env và đặt giới hạn chi tiêu trên Claude Console

1) https://platform.claude.com → API keys → Create key (tên vnsoc-audit). 2) Mở tệp .env ở thư mục dự án bằng Notepad (tạo mới nếu chưa có), thêm MỘT dòng ANTHROPIC_API_KEY=<khóa>, lưu. KHÔNG dán khóa vào chat. 3) Console → Limits: giới hạn chi tiêu tháng tối đa 25 USD (cận trên nhánh Claude 20,97 USD). 4) Gõ: XONG HG4.11 <giới hạn đã đặt>.

Xong khi: Người dùng gõ XONG HG4.11 <giới hạn chi tiêu đã đặt>; Claude kiểm bằng api_batch ping (miễn phí, không in khóa)

## HG4.12 — Chuẩn bị máy trước chạy chính: ổ D: trống >= 15 GB, tắt tự cập nhật Ollama, hoãn Windows Update

Làm theo state/gates/HG4.12_machine.md (khoảng 15 phút). Gõ: XONG HG4.12 <số GB trống trên D:>.

Xong khi: Người dùng gõ XONG HG4.12 <GB trống trên D:>; Claude kiểm dung lượng và phiên bản Ollama 0.40.16

## HG4.13 — Gửi gói kiểm cho 2 đồng tác giả (thong.zip, huong.zip) và nhận lại CSV kết quả — hạn đề xuất 04/12/2026

1) Mở review/coauthor_check/HUONG_DAN.md, ghi hạn gửi lại (đề xuất 17h00 04/12/2026) — hoặc ghi hạn trong tin nhắn. 2) Gửi review/coauthor_check/thong.zip cho Ngô Bình Thống (~4,8 giờ: 80 mẩu + 60 câu + 40 mồi) và review/coauthor_check/huong.zip cho Trần Đoàn Mai Hương (~4,9 giờ: 40 mẩu + 180 câu + 10 mồi) qua email/Zalo, kèm lời nhắn: giải nén, mở phieu.html bằng Chrome, làm theo HUONG_DAN.md, không dùng AI, không bàn nhau, gửi lại tệp ketqua_*.csv mới nhất. 3) Khi nhận được, lưu 2 tệp CSV vào review/coauthor_check/returned/ và gõ: XONG HG4.13 <tên 2 tệp>.

Xong khi: Người dùng gõ XONG HG4.13 <đường dẫn 2 tệp ketqua_*.csv đã lưu trong review/coauthor_check/returned/>; Claude chạy scripts/coauthor_check.py import và scripts/analysis/coauthor_agreement.py

## HG4.15 — Tải NGAY Addendum 2 và 3 (đã chốt từ 25–26/10) lên OSF — lấy dấu thời gian sớm

Mở https://osf.io/jcwkd → Files → Upload: prereg/addenda/2026-10-25_addendum_2_atom_freeze.md và prereg/addenda/2026-10-26_addendum_3_question_freeze.md (đã chốt; đính chính của Addendum 3 nằm trong Addendum 4, tải sau ở HG4.14). Ghi link từng tệp. Gõ: XONG HG4.15 <link addendum_2> <link addendum_3>.

Xong khi: Người dùng gõ XONG HG4.15 <link OSF addendum_2> <link addendum_3>

## Việc Claude bị chặn, cần bạn gỡ

- **R2.2** Đính chính dự báo GPU (vistral dùng nhầm benchmark ChatML), đo lại thông lượng num_ctx 8192 n>=30, chọn lại ô Modal, phương án khi vượt: Đo thông lượng cần máy rảnh: 18/11 RAM trống 0,5/15,7 GB, pagefile làm C: còn 0 GB, D: < 1 GB → số đo không đại diện, đã dừng 2 lần. Cần HG4.12 (D: trống >= 15 GB, tắt tự cập nhật Ollama) và khởi động lại máy; Claude chạy lại scripts/bench_r22.py ngay sau đó.
- **R2.3** Addendum 4 (trước chạy chính): kiểm nhãn sau chạy phân tầng theo nhãn×mô hình, hiệu chỉnh phân loại sai cho H1–H4, cỡ tập phân tích thật + lực mẫu M=3, estimand tập chạy + trọng số khám phá, phân tích độ nhạy (khớp quần thể đầy đủ, bản nước ngoài hiện hành, kho tham chiếu đầy đủ), phương án vượt GPU: Addendum 4 đã viết §1–4, 6, 7, 9, 10, 11.2–11.5, 12, 13 (công thức), 14, 15 (prereg/addenda/2026-11-18_addendum_4_pre_run.md). Còn chờ: (a) agent nền — lực mẫu/cỡ tập (§8), giá trị §13, kết quả kiểm AI A/B/trọng tài cho errata mẩu, MCQ, cặp partial (§11) — Claude tự gỡ chặn khi có; (b) §5 dự báo GPU cần phép đo thông lượng R2.2, mà R2.2 chờ người dùng làm HG4.12 (D: trống >= 15 GB, tắt tự cập nhật Ollama) + khởi động lại máy.
- **R2.5** Errata mẩu sau đóng băng (không sửa dữ liệu đóng băng): DR8 giữa văn bản Bộ Y tế hiện hành chồng phạm vi, khoảng mã hóa thành điểm, cặp khác khái niệm; tập loại trừ độ nhạy: KHÔNG cần người dùng. Quét mã xong (96 mục); kiểm AI lượt A và B đang chạy nền (review/qc/errata_atoms/pass_A|pass_B.jsonl) — Claude chính chạy agreement → trọng tài → final rồi đóng.
- **R2.10** Kiểm tương đương Modal cho vistral_7b (A2 lấy mẫu, có tính giá) + so sánh laptop chạy lại với chính nó: Cần tác giả duyệt dùng Modal: workspace thong2206hiuu (profile vnsoc) đã dùng 28,59 USD credit tháng 11 cho app zaic-dm-* (dự án khác), còn ~1,4 USD nếu gói 30 USD/tháng; credit nạp lại 1/12. Cần: trần USD đồng ý (đề xuất 20 USD vào tháng 12) và xác nhận không dùng workspace này cho dự án khác trong thời gian chạy.
- **R2.11** Gộp yêu cầu minor hội đồng M2: KHÔNG cần người dùng. Văn bản trả lời review/M2/response.md đã có bản nháp; chốt khi các R2.x xong.
