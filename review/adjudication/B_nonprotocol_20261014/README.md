# Lượt B KHÔNG đúng giao thức (14/10/2026) — lưu để minh bạch, KHÔNG dùng

Prompt `scripts/workflows/prompts/conflict_adjudication.md` (bản trước 14/10 ~21:50) không có chỉ dẫn riêng cho lượt B, trong
khi bản đăng ký §3.1 "AI audit protocol" quy định lượt B "hoài nghi và đọc trang PDF / ảnh trang TRƯỚC giá trị đã ghi".
Các tệp ở đây là lượt B chạy với prompt chung như A: 19 lô confnum (757 mẩu) và phần dở của confdrug (agent bị dừng).
Đồng thuận A–B cũ (kappa kết luận 0,56) và 7 lô trọng tài referee_confnum__01–07 được chọn từ cặp A–B cũ này.
Lượt B được chạy lại theo đúng giao thức (lệnh `adjudication.py blind/full`); quyết định của trọng tài vẫn là quyết định
độc lập theo bảng tiêu chí và được dùng cho mẩu mà A và B (mới) bất đồng. Xem docs/DECISIONS.md D49.
