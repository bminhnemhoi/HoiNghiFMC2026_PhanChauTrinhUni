# Lỗi bộ đọc/chấm do agent trích mẩu nghiên cứu chính báo (sửa trước R1.2b và đóng băng bộ chấm)

| Ngày | Văn bản | Vấn đề | Ảnh hưởng |
|---|---|---|---|
| 1/10 | 1740/2026 tr.1–21 | thiếu quy đổi mIU/mL ↔ IU/L (1 mIU/mL = 1 IU/L) | câu đúng '≥ 10 mIU/mL' bị chấm nhãn 5 (mẩu 016, 021) |
| 1/10 | 1740/2026 tr.20 | cat_options của P-hbv-04 đọc 'ALT > ULN (ít nhất 2 lần đo…)' thành 2×ULN | mẩu p001-021-077 dùng lại cat_options |
| 1/10 | 1740/2026 tr.36 | đơn vị 'log10 IU/mL' (qHBsAg) chưa đổi được; lớp chữ mất số mũ ('10 7' = 10^7); '2000 - 20000' bị xóa '2000' vì tưởng là năm | tr.36 không tạo được mẩu |
| 1/10 | 5904/2019 tr.54 | đơn vị/cụm chưa đọc: 'nang', 'ngày N viên/ống', 'chia N lần', 'N liều' | 15 dòng unit_gap |
| 1/10 | 5904/2019 tr.50 | tên thuốc viết sai 'amoxillin'; nhóm 'kháng betalactamase' | drug_table_gap |
