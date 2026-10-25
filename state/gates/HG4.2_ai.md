# HG4.2 — Kiểm 100 tình huống A6 (đã kiểm bằng AI, chờ tác giả xác nhận)

Không có bác sĩ (HG3.9, DR12). Bản đăng ký: "At least 100 vignettes checked by the AI audit, for A6" — 100 tình huống A6
(review/qc/vignettes_sample.csv, random.Random(20261001)) đã được kiểm theo giao thức §3.1: lượt A theo bảng kiểm,
lượt B đọc trang PDF trước, trọng tài AI quyết 12 câu bất đồng/unsure. Đây là kiểm bằng AI, không phải người.

- Kết quả: review/qc/vignette_final.csv — 92 đạt, 7 không đạt, 1 chưa chắc (CP 95% của tỉ lệ đạt [0,86; 0,97]);
  A–B đồng ý 93/100 (kappa 0,55).
- Bảng theo mẫu HG4.2 (cột ok, nguoi_kiem = AI, ghi chú): review/qc/vignettes_checked.csv.
- Lỗi chính: tình huống chép nhãn khoảng quần thể thay dữ kiện ca bệnh; bối cảnh "bệnh viện huyện" lệch tuyến điều trị
  của văn bản. Câu không đạt bị gỡ khỏi bộ câu hỏi (question_batches.py apply-audit; results/tables/question_audit_removed.csv).
- A6 là phân tích khám phá (RQ4); không ảnh hưởng H1–H4.

Nếu chấp nhận kiểm AI thay người cho HG4.2, gõ một dòng bắt đầu bằng:
`XONG HG4.2 chấp nhận kiểm AI 100 tình huống A6 (92/100 đạt)`
Nếu muốn tự xem lại (khuyến khích xem 8 câu không đạt/chưa chắc), mở review/qc/vignettes_checked.csv trước.
