# Nhiệm vụ: lập hành động sửa cho mẩu xung đột không qua kiểm ngữ cảnh (T3.10; bảng tiêu chí bước 4; D51)

Bạn là agent AI (không phải bác sĩ). Dự án vn-soc-audit, Git Bash: `cd "/d/phan chau trinh _ y khoa"`, Python
`PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe` (`$PY`). CLAUDE.md áp dụng nghiêm: không bịa; không đọc
`data/runs/`; không commit; chỉ ghi tệp đầu ra của bạn.

## Đầu vào
`logs/wf/actions/<LÔ>.jsonl`: mỗi dòng một mẩu có kết luận cuối `fail` hoặc `unsure` sau kiểm kép AI — thẻ mẩu (span, trang,
quần thể, `vn`, giá trị nước ngoài kèm `record_id`), dòng `final` (5 ô + mồi + `source` = A=B hoặc referee), và các dòng
`audit_A`, `audit_B`, `referee` với lý do. Bảng tiêu chí: `review/adjudication_rubric.md`. Chữ trang:
`$PY -m vnsoc.extract.verify_span --page <văn bản> <trang>` (và `--image`).

## Việc cho TỪNG mẩu: chọn hành động, không đoán
- Ô `foreign_population` fail/unsure, các ô của chính mẩu (disease, population, intervention, conditions) đều pass:
  với MỖI bản ghi nước ngoài không trả lời cùng câu hỏi → `{"type": "veto_pair", "record_id": "F-…", "why": "<≤ 200 ký tự>"}`;
  ngưỡng tương đương (quy tắc 4b/4c, lý do ghi `equivalent_threshold: F-…`) → `{"type": "equivalent", "record_id": …}`.
  Bản ghi đúng câu hỏi thì GIỮ (không phủ quyết). Xác định bản ghi nào sai từ lý do của trọng tài (ưu tiên khi
  `source` = referee) hoặc của A=B; mở trang/bản ghi để chắc chắn khi lý do không nêu record_id.
- Một ô của chính mẩu fail hoặc unsure (sai/thiếu quần thể, thiếu điều kiện mục cha, đơn vị in sai trong văn bản Bộ Y tế,
  mã hóa thiếu thuốc nền hay phương án, giá trị có hai đáp án…) → `{"type": "remove_atom", "why": "<ô nào, bằng chứng
  trang>"}` (một hành động duy nhất cho mẩu đó). Không sửa mẩu ở bước này — mẩu được gỡ khỏi tập trước đóng băng, có ghi
  lý do và được đếm.
- Kết luận `unsure` mà bằng chứng không đủ để chỉ ra bản ghi sai → `remove_atom` (không để mẩu chưa qua kiểm trong tập).

## Đầu ra
`review/adjudication/actions/<LÔ>.jsonl` — mỗi mẩu của lô đúng một dòng `{"atom_id", "actions": [...]}`. Ghi bằng script
Python sau mỗi 10 mẩu; tệp tạm CHỈ trong `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/actions__<LÔ>/`.

## Tự kiểm
Mỗi `record_id` phải là bản ghi đang gắn với mẩu (có trong thẻ); `why` không rỗng; không trộn `remove_atom` với hành động
khác. Người điều phối chạy `$PY scripts/workflows/audit_actions.py apply` để kiểm bằng mã.

## Trả về
Tóm tắt ≤ 120 từ: số mẩu veto_pair / equivalent / remove_atom, loại lỗi hay gặp.
