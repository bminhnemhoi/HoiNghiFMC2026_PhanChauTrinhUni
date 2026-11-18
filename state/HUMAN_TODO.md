# Việc cần BẠN làm (tự sinh — đừng sửa tay)

Cập nhật: 2026-11-18T20:26:54+07:00. Làm xong việc nào thì gửi trong Claude Code một tin nhắn có dòng BẮT ĐẦU bằng `XONG <mã>` (ví dụ `XONG HG0.3 Llama: đang chờ`) kèm thông tin được yêu cầu.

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

## HG4.16 — Duyệt Modal cho chạy chính: A10G tuần tự, trần USD, chạy từ 01/12/2026

Tài khoản: Modal workspace thong2206hiuu (profile vnsoc). Tháng 11/2026 đã dùng ~29,2/30 USD credit (28,73 cho dự án zaic-dm-*, phần còn lại là dự án này; đo 18/11 hết 1,10 USD). Credit tháng 12 nạp lại 01/12. Dự báo chạy chính (3 mô hình mở, 78.360 yêu cầu, A10G, 1 yêu cầu/lần để tái lập tuyệt đối): ~24 USD (P90 ~25); xấu nhất nếu không dùng lại được đệm prompt: ~39 USD. Đề xuất trần 30 USD (= credit tháng 12; runner tự dừng trước trần; kiểm vượt sau 10% mẫu). Việc cần làm: (1) chọn trần; (2) không chạy dự án zaic-dm-* trên workspace này trong 01–03/12 (để credit đủ); (3) nếu muốn cho phép vượt credit: kiểm thẻ thanh toán trên modal.com/settings (không bắt buộc với trần 30). Gõ: XONG HG4.16 30

Xong khi: Người dùng gõ XONG HG4.16 <trần USD> (ví dụ: XONG HG4.16 30); Claude ghi trần vào configs/budget.yaml modal.cap_usd, điền Addendum 4 §5 (trần + ngày) trước khi tải OSF (HG4.14), ghi DECISIONS

## HG4.17 — Đặt giới hạn chi tiêu Claude Console ≥ 36 USD (thay mức 25 USD đã cũ trong hướng dẫn HG4.11)

Dự báo nhánh Claude đã sửa sau chạy thử 18/11 (giới hạn 1.024 token): Haiku 1,44 + Sonnet 31,19 = 32,63 USD (P90 ~34), cộng 0,11 USD đã chi; trần API của dự án 40 USD. Nếu giới hạn Console thấp hơn (ví dụ 25 USD như hướng dẫn HG4.11 cũ), lô Sonnet sẽ bị nhà cung cấp chặn giữa khúc. Việc cần làm: platform.claude.com → Settings → Limits → đặt giới hạn chi tiêu tháng 36–40 USD. Không dán khóa vào chat. Gõ: XONG HG4.17 36

Xong khi: Người dùng gõ XONG HG4.17 <mức đã đặt, ≥ 36>; Claude kiểm bằng api_batch ping (miễn phí) và ghi vào state/gates

## HGM2 — Quyết định sau hội đồng M2 (vòng 2 CẦN SỬA 6,44/7,0; không lỗi chết người) — chấp nhận bản sửa, chọn tên bài, có thêm phần D hay không

Hội đồng AI vòng 2: CẦN SỬA (6,44/7,0; 0 lỗi chết người; 0 bác bỏ). Sau vòng 2 Claude đã sửa MỌI mục major (review/M2_r2/response.md): pin manifest vistral + chặn GPU/song song/tệp chưa đăng ký; băm mọi đầu vào chạy; thứ tự hàng đợi ngẫu nhiên có seed; dự báo sửa (28,7 USD, P90 29,9); errata kiểm lại lần 2 (51 mẩu, A/B κ 0,69); quy tắc 'chênh số nhỏ' sửa; điểm đảo chiều thay cận xấu nhất; nhãn 4 chặt đối xứng; quy tắc diễn đạt kết quả §16; mở khóa có ngày (04/12, muộn nhất 11/12); bật log-prob (bản đăng ký yêu cầu, trước đây bị thiếu); tái lập: chỉ qwen tuyệt đối, sailor2/vistral trùng nhãn 97–98%. LỰA CHỌN A (khuyến nghị): chấp nhận và đi tiếp → Claude chốt Addendum (R2.12) → bạn tải OSF (HG4.15, HG4.14) → chạy từ 01/12. Được: kịp lịch nộp 01/2027; mất: không có vòng phản biện thứ 3 của AI (quy trình không cho). LỰA CHỌN B: dừng để nhờ người thật (giảng viên hướng dẫn hoặc bác sĩ) đọc Addendum 4 trước khi tải OSF. Được: thêm một lớp kiểm của người; mất: lùi lịch, có thể không kịp chạy trong credit tháng 12. TÊN BÀI: 1 = tên đăng ký 'Whose Standard of Care? Jurisdictional Defaults, Guideline Staleness and Certified Abstention of LLMs on Vietnamese Ministry of Health Guidelines'; 2 (khuyến nghị) = 'Whose Standard of Care? Attributing Deviations of Small Open-Weight Language Models From Vietnamese Ministry of Health Guidelines to Foreign and Superseded Sources: Preregistered Audit Study'. PHẦN D (tùy chọn): thêm vào gói đồng tác giả ~30 bản ghi nước ngoài của tập H1 để người kiểm giá trị/đơn vị/quần thể theo URL đã lưu — được: phía nước ngoài có người kiểm (nguồn lỗi lớn nhất); mất: đồng tác giả thêm khoảng 1–1,5 giờ, Claude phải dựng lại gói zip trước khi bạn gửi (HG4.13). Không chọn D thì bài ghi rõ phía nước ngoài chỉ AI kiểm. Ví dụ: XONG HGM2 A tên=2 phầnD=không

Xong khi: Người dùng gõ một dòng: XONG HGM2 <A hoặc B> tên=<1 hoặc 2> phầnD=<có hoặc không>; Claude ghi quyết định vào review/M2_r2/response.md và DECISIONS, điền tên bài vào Addendum 4 §16 (R2.12)

