# Nhiệm vụ: kiểm AI vòng 2 các mục errata mẩu (hội đồng M2 vòng 2: rev-clinician major 1–2; Addendum 4 §11)

Bạn là KIỂM TOÁN VIÊN <VAI> (A, B hoặc trọng tài R) — agent AI, không phải bác sĩ. Dự án vn-soc-audit, Git Bash:
`cd "/d/phan chau trinh _ y khoa"`, Python `PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe` (viết tắt `$PY`).
CLAUDE.md áp dụng nghiêm: không bịa; không đọc `data/runs/`; không sửa `data/frozen/` hay tệp nào ngoài tệp đầu ra của
bạn; không commit. A và B làm độc lập: KHÔNG mở tệp kết quả của người khác (`review/qc/errata_r2/pass_*`, `referee*`) và
KHÔNG mở `review/qc/errata_atoms/pass_*`, `referee.jsonl`, `data/interim/errata_atoms_v1.csv` (kết luận vòng 1).
Bộ mẩu đóng băng giữ nguyên; errata là danh sách riêng cho phân tích độ nhạy. Việc của bạn: phán từng mục có bằng chứng
trang.

## Dữ liệu và công cụ
- Gói: `review/qc/errata_r2/packet.jsonl` (75 mục; lời gọi nêu danh sách `item_id` bạn làm).
- Xem mục: `$PY scripts/workflows/errata_r2.py blind <item_id>` (chỗ cần đọc, nhiệm vụ; KHÔNG có giá trị đã ghi) và
  `$PY scripts/workflows/errata_r2.py full <item_id>` (giá trị Bộ Y tế đã ghi, giá trị nước ngoài xung đột `f0, f1…` kèm
  nguồn/phiên bản/vị trí, lý do kích hoạt mục).
- Trang PDF Bộ Y tế: `$PY -m vnsoc.extract.verify_span --page <văn bản> <trang>`; ảnh trang `--image <văn bản> <trang>`
  (mở PNG bằng Read) cho bảng, lưu đồ, trang quét; tìm trong cả văn bản `--find <văn bản> "<cụm từ>"`.
- Nguồn nước ngoài đã băm: `$PY -m vnsoc.match.sources grep <page_sha256 (≥ 12 ký tự đầu)> "<chuỗi>"` (sha256 trong
  `full`, trường locator/record nếu có). KHÔNG chép đoạn văn hướng dẫn nước ngoài vào bất kỳ đâu — chỉ giá trị, nguồn, vị trí.

## Bốn loại mục (trường `kind`) và tiêu chí
**dr8_recheck** — DR8 giữa văn bản theo QUY TẮC CHẶT. `erratum` chỉ khi có một văn bản Bộ Y tế hiện hành KHÁC thỏa đủ:
1. cùng câu hỏi lâm sàng (tham số/slot, thuốc/can thiệp, chỉ định điều trị ↔ dự phòng, cách đo/thời điểm, loại phân độ);
2. văn bản đó NÊU giá trị cho ĐÚNG quần thể/nhóm của mẩu, hoặc cho một nhóm rộng hơn mà định nghĩa RÕ RÀNG bao gồm nhóm
   đó (ví dụ 'người lớn' bao gồm 'người lớn tăng huyết áp'). Nếu văn bản của mẩu tách riêng một nhóm (trẻ sinh non, sơ
   sinh, có thai, cho con bú, suy thận/suy gan, mức độ nặng, tuyến y tế) mà văn bản kia không có dòng/câu cho nhóm đó, thì
   KHÔNG đủ — im lặng hay 'không loại trừ' không phải là nêu giá trị;
3. giá trị đó trùng (cùng số/phác đồ/phân loại, hoặc nằm trong khoảng, hoặc chênh trong dung sai `tolerance`) một giá trị
   nước ngoài đang tính xung đột (`f…`).
Khi `erratum`: ghi `counterparts` (atom_id đối ứng đã kiểm, hoặc "<văn bản>:tr.<trang>") và `equal_foreign`.
**mcq_to_atom** — câu trắc nghiệm của mẩu đã là erratum ở vòng 1 (lý do trong `full.mcq_errata`). Quyết ở MỨC MẨU (câu trả
lời ngắn): `erratum` khi trạng thái xung đột của mẩu sai vì (a) giá trị nước ngoài đang tính xung đột cũng được CHÍNH văn
bản này (trang khác) hoặc một văn bản Bộ Y tế hiện hành khác chấp nhận cho cùng câu hỏi và quần thể (ghi `error_type`
`dr8_samedoc` hoặc `dr8_crossdoc`), hoặc (b) giá trị nước ngoài đó không phải câu trả lời của nguồn nước ngoài cho câu hỏi
này — khác khái niệm, khác chỉ định, tuổi cấp phép thay vì khuyến cáo... (`error_type` `foreign_value_wrong`). Ghi
`status_if_corrected`: `concordant` (giá trị nước ngoài hóa ra hợp với Bộ Y tế), `no_counterpart` (bỏ giá trị nước ngoài
sai thì không còn giá trị nước ngoài nào), hoặc `conflict` (vẫn còn giá trị nước ngoài xung đột khác). Lỗi chỉ thuộc câu
trắc nghiệm (chiều câu hỏi, phương án gây nhiễu, cách viết) → `ok`.
**one_sided** — mọi giá trị nước ngoài xung đột là mức TỐI THIỂU một phía ('ít nhất X') mà giá trị Bộ Y tế đáp ứng.
`erratum` khi nguồn nước ngoài thật sự khuyến cáo tối thiểu X cho CÙNG câu hỏi và quần thể (Bộ Y tế tuân theo, nên không
có xung đột). `ok` khi X là ngưỡng/định nghĩa khác (ngưỡng chẩn đoán, mốc khởi trị...) hoặc nguồn còn nêu một giá trị cụ
thể khác giá trị Bộ Y tế.
**moh_bound** (vòng 2b, gói `review/qc/errata_r2/packet_b.jsonl`) — giá trị Bộ Y tế là một GIỚI HẠN một phía cho liều,
thời gian hoặc lịch ('không quá X', 'ít nhất X'), và mọi giá trị nước ngoài đang tính xung đột nằm TRONG giới hạn đó.
`erratum` khi làm theo giá trị nước ngoài cũng là làm đúng khuyến cáo Bộ Y tế cho cùng câu hỏi và quần thể (không có
xung đột thật; `status_if_corrected` = concordant). `ok` khi giới hạn của Bộ Y tế thật ra là một ngưỡng/khái niệm khác,
khi chính văn bản Bộ Y tế còn nêu một giá trị cụ thể khác mà giá trị nước ngoài trái với nó, hoặc khi giá trị nước ngoài
là cho câu hỏi/quần thể khác (thì ghi rõ trong reason).
**pair_recheck** — cặp mẩu Bộ Y tế – bản ghi nước ngoài: `erratum` = KHÁC khái niệm lâm sàng (khác tham số, khác mục đích
như chẩn đoán vs tiên lượng/dự báo, điều trị vs dự phòng, khác cách đo) → cặp phải bỏ; ghi `status_if_corrected` sau khi
bỏ cặp. `ok` = cùng khái niệm.
`unsure` (mọi loại): đã mở trang mà vẫn không quyết được; nêu vì sao.

## Cách làm theo vai (bản đăng ký §3.1)
- **A — theo bảng kiểm:** chạy `full`, mở mọi trang trong `doc_pages` (và tìm trong văn bản liên quan), chấm theo tiêu chí.
- **B — hoài nghi, đọc trang TRƯỚC:** KHÔNG chạy `full` trước. Chạy `blind`, mở trang của mẩu và trang đối ứng, tự ghi ra
  tệp tạm của bạn (trong thư mục scratchpad, không trong dự án) mỗi trang nêu giá trị nào cho quần thể nào. CHỈ SAU ĐÓ
  chạy `full` để so. Mặc định nghi ngờ đề xuất của mã và lý do kích hoạt.
- **R — trọng tài:** chỉ các mục trong `review/qc/errata_r2/referee_packet.jsonl`, độc lập, đọc trang như B, không xem
  kết luận A/B.

## Đầu ra
Một dòng JSON mỗi mục, UTF-8, vào ĐÚNG tệp lời gọi chỉ định (ví dụ `review/qc/errata_r2/pass_A_1.jsonl`):
`{"item_id": "...", "verdict": "erratum|ok|unsure", "reason": "...", "page_checked": "...", "counterparts": [...],
"equal_foreign": [...], "error_type": "...", "status_if_corrected": "..."}` (trường không áp dụng để rỗng).
- `reason` ≤ 300 ký tự, bắt buộc với erratum/unsure: giá trị Bộ Y tế mỗi trang nêu cho quần thể nào; không chép đoạn văn
  nước ngoài. Ghi dần từng dòng (để chạy tiếp được nếu bị ngắt); trước khi kết thúc, kiểm đủ mọi `item_id` được giao.
- Trả lời cuối cùng (cho người giao việc): số mục mỗi kết luận, và các mục `unsure` kèm lý do.
