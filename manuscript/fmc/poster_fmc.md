# E-Poster FMC 2026 — mã đề tài P5 (nguồn chữ, tiếng Việt)

<!-- Dựng bằng scripts/build_fmc_poster.py (xem docstring): mỗi mục "## " là một ô của mẫu poster, thứ tự cố định trong script. -->
<!-- Gạch đầu dòng "- ", dòng con "  - ", in đậm "**…**", hình "![chú thích](đường dẫn)" vẽ lại từ registry khi dựng. -->
<!-- Mọi số là khóa của results/numbers.json hoặc hằng số có trong configs; tác giả, đơn vị, email lấy từ configs/project.yaml. -->
<!-- Số liệu thí điểm thống nhất với manuscript/fmc/abstract_fmc_final.md; không có kết quả chạy chính; AI kiểm, chưa có bác sĩ duyệt. -->
<!-- Mục TÀI LIỆU THAM KHẢO chỉ ghi khóa của manuscript/references.yaml theo thứ tự trích dẫn; chỉ nhận mục status ok. -->

## TIÊU ĐỀ

Chuẩn điều trị của ai? Sai lệch của LLM theo chuẩn nước ngoài và<br>phiên bản cũ so với hướng dẫn chuyên môn của Bộ Y tế Việt Nam

## ĐẶT VẤN ĐỀ VÀ MỤC TIÊU NGHIÊN CỨU

- Sinh viên y khoa Việt Nam đã dùng AI trong học tập [1].
- Mô hình ngôn ngữ lớn (LLM) có thể trả lời theo chuẩn của nước khác [2, 3] hoặc theo kiến thức y khoa đã cũ [4, 5], thay vì hướng dẫn hiện hành của Bộ Y tế (BYT). Theo những gì đã tìm được, chưa có báo cáo về mức độ và nguồn gốc các sai lệch này so với hướng dẫn BYT.
- **Mục tiêu:** thí điểm phương pháp đo sai lệch của LLM so với hướng dẫn BYT hiện hành và truy nguồn từng câu sai: chuẩn nước ngoài có tên, bản BYT cũ, hay không nguồn nào đã ghi nhận.

## ĐỐI TƯỢNG VÀ PHƯƠNG PHÁP NGHIÊN CỨU

![Hình 1. Quy trình đo và truy nguồn sai lệch. Số trong hình là của kho đóng băng cho nghiên cứu chính (đã đăng ký trước, chưa có kết quả); thí điểm theo cùng quy trình với Qwen3-8B và các điều kiện A0, A1, A3.](results/figures/fmc_poster_flow.png)

- **Thí điểm:** {{pilot.n_atoms_analysed}} khuyến cáo (liều, ngưỡng, thuốc, lịch) chọn chủ đích từ {{pilot.n_guidelines_analysed}} văn bản BYT hiện hành, trích nguyên văn kèm số trang: {{pilot.n_conflict_atoms}} khác ít nhất một chuẩn nước ngoài có tên (xung đột), {{pilot.n_drift_atoms}} khác bản BYT cũ, {{pilot.n_concordant_atoms}} giống chuẩn nước ngoài (đối chứng).
- **Mồi:** giá trị giả đặt trước cho {{pilot.n_conflict_h1_atoms}} khuyến cáo xung đột, để ước lượng mức trùng ngẫu nhiên.
- **Mô hình:** Qwen3-8B (mô hình mở, chạy trên máy cá nhân), hỏi bằng tiếng Việt và tiếng Anh: **A0** không nêu quốc gia; **A1** nêu rõ theo hướng dẫn hiện hành của BYT; **A3** kèm đúng đoạn hướng dẫn BYT.
- **Chấm:** quy tắc định trước, so giá trị trả lời với giá trị BYT, nước ngoài, bản cũ và mồi; không dùng LLM gán nhãn. Khoảng tin cậy (KTC) {{pilot.ci_level}} Clopper–Pearson; A1 so với A3: McNemar chính xác (khám phá).
- **Kiểm chất lượng:** việc kiểm tra lại đoạn trích và kết quả chấm chỉ do AI thực hiện (hai lượt không thấy kết quả của nhau, một trọng tài), chưa có người duyệt.

## KẾT QUẢ

![Hình 2. Truy nguồn câu trả lời của Qwen3-8B trong thí điểm: số câu trả lời, mỗi khuyến cáo một câu ở mỗi điều kiện (VI: tiếng Việt; EN: tiếng Anh). (a) Khuyến cáo xung đột với chuẩn nước ngoài; bên phải: tỷ lệ đúng, KTC {{pilot.ci_level}} Clopper–Pearson. (b) Khuyến cáo có bản BYT cũ khác giá trị. Nhãn do bộ chấm theo quy tắc gán; kiểm tra lại chỉ do AI, chưa có người duyệt.](results/figures/fmc_poster_pilot.png)

## KẾT QUẢ (TIẾP)

- **Tiếng Việt, nêu BYT (A1),** {{pilot.a1_vi_conflict_n}} khuyến cáo xung đột:
  - đúng {{pilot.a1_vi_conflict_correct}} ({{pilot.a1_vi_conflict_correct_pct}}; KTC {{pilot.ci_level}}: {{pilot.a1_vi_conflict_correct_ci}});
  - trùng nước ngoài: {{pilot.a1_vi_conflict_foreign}}; không khớp nguồn nào đã ghi nhận: {{pilot.a1_vi_conflict_unattributed}}; bộ chấm không trích được giá trị: {{pilot.a1_vi_conflict_abstain}}.
- **Nước ngoài so với mồi** ({{pilot.n_conflict_h1_atoms}} khuyến cáo có mồi): {{pilot.a1_vi_h1_foreign}} so với {{pilot.a1_vi_decoy}} câu trả lời.
- **Bản BYT cũ:** {{pilot.a1_vi_drift_stale}}/{{pilot.a1_vi_drift_n}} câu trả lời trùng giá trị đã bị thay thế.
- **Kèm đoạn hướng dẫn (A3):** đúng {{pilot.a3_vi_conflict_correct}}/{{pilot.a3_vi_conflict_n}}; so với A1: McNemar p = {{pilot.a1a3_vi_conflict_p}} (khám phá).
- **Tiếng Anh:** A1 đúng {{pilot.a1_en_conflict_correct}}/{{pilot.a1_en_conflict_n}}, A3 đúng {{pilot.a3_en_conflict_correct}}/{{pilot.a3_en_conflict_n}} (McNemar p = {{pilot.a1a3_en_conflict_p}}, khám phá).

## BÀN LUẬN

- Phần lớn câu sai không khớp nguồn nào đã ghi nhận: sai lệch không chỉ do “mặc định theo chuẩn nước ngoài” [2, 3]; có thể do nhớ sai hoặc theo nguồn chưa được ghi nhận.
- Trùng nước ngoài ít, chưa tách khỏi mức trùng mồi: thí điểm quá nhỏ để kết luận.
- Trùng bản BYT cũ có xảy ra, phù hợp với các báo cáo về kiến thức y khoa lỗi thời trong LLM [4, 5].
- Kèm đúng đoạn BYT: đúng nhiều hơn (khám phá) nhưng vẫn còn sai.
- **Hạn chế:** mẫu nhỏ, chọn chủ đích, một mô hình; việc kiểm tra lại chỉ do AI thực hiện, chưa có người duyệt; các tác giả là sinh viên, không phải bác sĩ. Ở kho chính, độ chính xác trích khuyến cáo và bộ chấm (tham chiếu do AI gán) chưa đạt ngưỡng đăng ký ở cận dưới KTC ({{qc.extraction2_lo}} < {{=0,90}}; {{gv.lo}} < {{design.gv_lcl_min}}).

## KẾT LUẬN VÀ KIẾN NGHỊ

- **Kết luận:** trên mẫu thí điểm, Qwen3-8B thường trả lời khác hướng dẫn BYT hiện hành, kể cả khi được yêu cầu theo BYT; phần lớn câu sai không khớp nguồn đã ghi nhận; trùng chuẩn nước ngoài chưa rõ vượt mức ngẫu nhiên; kèm đoạn hướng dẫn vẫn còn sai. Kết quả sơ bộ; việc kiểm tra lại chỉ do AI thực hiện, chưa có người duyệt.
- **Kiến nghị:** đối chiếu liều, ngưỡng do LLM đưa ra với văn bản BYT hiện hành (số hiệu, năm ban hành); trong giáo dục y khoa, rèn thói quen hỏi lại nguồn; nghiên cứu chính (đã đăng ký trước, ba mô hình mở) cần bác sĩ duyệt các khuyến cáo đã trích trước khi dùng kết quả cho lâm sàng.

## TÀI LIỆU THAM KHẢO

- bui2026kap
- wang2026jurisdictional
- bazerbachi2026cultural
- vladika2025factsfade
- wu2025driftmedqa

## LIÊN HỆ

Mã nguồn: github.com/bminhnemhoi/HoiNghiFMC2026_PhanChauTrinhUni
Đăng ký trước (OSF): osf.io/jcwkd

## CÔNG BỐ DÙNG AI

Công bố dùng AI (ICMJE): Claude (Anthropic) hỗ trợ viết mã, trích khuyến cáo, đề xuất giá trị đối chiếu và mồi, soạn và dịch câu hỏi, kiểm AI thay các bước kiểm của người, và soạn poster; nhãn chấm do bộ chấm theo quy tắc gán; các tác giả chịu trách nhiệm toàn bộ nội dung.
