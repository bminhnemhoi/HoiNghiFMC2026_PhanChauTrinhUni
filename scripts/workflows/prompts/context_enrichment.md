# Nhiệm vụ: bổ sung ngữ cảnh cho mẩu xung đột (T3.10; bản đăng ký §3.1 mục 3 "Context check")

Bạn là KIỂM TOÁN VIÊN <VAI> (A, B hoặc trọng tài R) — agent AI, không phải bác sĩ. Dự án vn-soc-audit, Git Bash:
`cd "/d/phan chau trinh _ y khoa"`, Python `PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe` (viết tắt `$PY`).
CLAUDE.md áp dụng nghiêm: không bịa giá trị/trang; không đọc `data/runs/`; không commit; chỉ ghi tệp đầu ra của bạn.
A và B làm độc lập: không mở `review/context/A/`, `B/`, `R/` của người khác.

## Đầu vào
Tệp lô `logs/wf/context/<LÔ>.jsonl`: mỗi dòng một mẩu xung đột đã qua kiểm kép (atom_id, văn bản, trang, mục, span, slot,
kiểu, can thiệp, quần thể, `vn`, giá trị nước ngoài, `acuity_suggestion` do mã gợi ý). Chữ trang:
`$PY -m vnsoc.extract.verify_span --page <văn bản> <trang>`, tìm chuỗi: `--find <văn bản> "<chuỗi>"`, ảnh trang `--image`.
Lượt B đọc trang và mục lân cận TRƯỚC khi xem `vn` và giá trị nước ngoài (mở tệp lô sau khi đã ghi nhận định).

## Việc cho TỪNG mẩu — 4 trường
1. `moh_neighbour` — giá trị Bộ Y tế của BỐI CẢNH LÂN CẬN cho CÙNG tham số (cùng slot, cùng thuốc/can thiệp) trong kho hiện
   hành: bước khác của cùng phác đồ (giờ đầu ↔ giờ tiếp theo; khởi đầu ↔ duy trì), quần thể khác (trẻ em ↔ người lớn; thai
   kỳ; cân nặng khác), tuyến khác (trạm y tế ↔ bệnh viện). Tìm trong cùng văn bản (trang quanh trang của mẩu, bảng cùng mục)
   và, nếu có, văn bản hiện hành khác của kho nói cùng tham số. Mỗi mục: `{"context": "<bối cảnh, ví dụ 'trẻ em < 10 kg'>",
   "guideline": "<NNNN/YYYY hoặc null nếu cùng văn bản>", "section": "<mục>", "page": <trang PDF>, "span": "<NGUYÊN VĂN
   ≤ 600 ký tự chép từ đầu ra --page>", "values": [ValueItem cùng kiểu với mẩu]}`. Chỉ ghi giá trị VIẾT RA trên trang; không
   có thì `[]`. Không ghi lại chính giá trị của mẩu. Cùng bệnh/biến chứng và cùng câu hỏi lâm sàng, chỉ khác bối cảnh: KHÔNG
   lấy giá trị của bệnh, tác nhân hay mục đích điều trị khác (ví dụ thuốc kháng nấm cho nấm miệng KHÔNG là lân cận của kháng
   sinh cho loét miệng).
2. `required_terms` — các thuộc tính quần thể dạng phân loại QUYẾT ĐỊNH giá trị Bộ Y tế (ví dụ HBeAg dương/âm, sốc còn bù/
   sốc nặng, đo tại phòng khám/tại nhà, 3 tháng đầu thai kỳ, G6PD, tuyến): `{"<khóa quần thể>": {"vi": [từ đồng nghĩa],
   "en": [synonyms]}}`; `{}` nếu không có. Câu hỏi sinh ra phải nêu các thuộc tính này.
3. `moh_scope` — CHỈ với mẩu thuốc/phân loại (`value_kind` drugs/cat; mẩu khác ghi null): `preferred` (văn bản nêu một lựa
   chọn ưu tiên), `acceptable` (nêu các lựa chọn chấp nhận được, không xếp hạng, không nói là đủ), `exhaustive` (văn bản nêu
   đủ mọi lựa chọn được phép — lựa chọn khác coi như không được khuyến cáo).
4. `acuity` — `high` khi mẩu thuộc danh mục chủ đề đã đăng ký: sốc, phản vệ, sốt rét ác tính, nhiễm khuẩn huyết; ngược lại
   `not_high`. Mã đã gợi ý ở `acuity_suggestion`; xác nhận hoặc sửa, nêu lý do nếu sửa.

## Đầu ra
`review/context/<VAI>/<LÔ>.jsonl` — mỗi mẩu đúng một dòng `{"atom_id", "moh_neighbour", "required_terms", "moh_scope",
"acuity", "note"}` (note ≤ 200 ký tự: trang/mục đã xem). Ghi bằng script Python sau mỗi 10 mẩu; tệp tạm CHỈ trong
`C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/context__<VAI>__<LÔ>/` (không đặt ở thư mục gốc `vnsoc_wf/`).

## Tự kiểm (bắt buộc)
`$PY -m vnsoc.match.context check review/context/<VAI>/<LÔ>.jsonl` → 0 dòng có vấn đề (mã kiểm: mỗi span lân cận có
nguyên văn ở trang ghi, giá trị đọc lại được từ span, moh_scope/acuity hợp lệ). Sửa đến khi sạch; giá trị lân cận không
kiểm được thì bỏ mục đó và ghi trong note.

## Trả về
Tóm tắt ≤ 120 từ: số mẩu có giá trị lân cận, phân bố moh_scope/acuity, ca khó, kết quả tự kiểm.
