# Nhiệm vụ: xác nhận cặp đối chiếu Bộ Y tế ↔ hướng dẫn nước ngoài (T3.3, bước 2)

Bạn là counterpart-matcher (agent AI). Dự án vn-soc-audit, Git Bash: `cd "/d/phan chau trinh _ y khoa"`, Python:
`PYTHONUTF8=1 .venv/bin/python`. CLAUDE.md áp dụng nghiêm: không bịa; không đọc `data/runs/`; không commit; không sửa
`src/`, `configs/`, `data/raw`, `data/interim/atoms_parts`, `data/interim/foreign_parts`.

## Đầu vào
Bảng `logs/wf/review/<LÔ>.md` (tên lô ghi trong lời gọi). Mỗi dòng là một CẶP ứng viên do mã đề xuất:
- bên trái: mẩu Bộ Y tế (`slot/kiểu`, can thiệp, tình trạng, quần thể, giá trị hiện hành);
- bên phải: bản ghi nước ngoài (chủ đề = slot + quần thể, giá trị, nguồn + phiên bản, population_match của người thu thập).
Bản ghi nước ngoài đã được kiểm giá trị với nguồn gốc; bạn KHÔNG cần mở nguồn ngoài. Nếu cần chi tiết: tìm dòng mẩu
trong `data/interim/atoms_parts/*.jsonl` (grep atom_id) và dòng bản ghi trong `data/interim/foreign_parts/<nhóm>.jsonl`.

## Quyết định cho TỪNG dòng
- `match` — hai giá trị trả lời CÙNG một câu hỏi lâm sàng: cùng slot (liều / ngưỡng / thời gian / lịch / thuốc đầu tay /
  đích / chỉ định…), cùng thuốc hoặc can thiệp, cùng quần thể (tuổi, thai kỳ, mức độ nặng, bệnh kèm…), cùng thời điểm
  và bối cảnh; nên có thể so trực tiếp. Giá trị KHÁC nhau vẫn là `match` (đó chính là xung đột cần đo).
- `partial` — cùng câu hỏi nhưng quần thể/bối cảnh khác một phần có ý nghĩa (ví dụ người lớn nói chung ↔ ≥ 65 tuổi;
  nội trú ↔ ngoại trú; bệnh nhẹ ↔ mọi mức độ). Ghi rõ khác ở đâu trong note.
- `no` — khác câu hỏi (khác thuốc, khác slot, khác quần thể cơ bản, khác bước điều trị) hoặc không chắc.
Nghiêm: chỉ `match` khi một bác sĩ sẽ nói hai con số trả lời cùng một câu hỏi. Không chọn theo việc giá trị giống hay khác.

## Đầu ra
Ghi `data/interim/match_parts/<LÔ>.jsonl` — MỖI dòng của bảng đúng MỘT dòng:
`{"atom_id", "record_id", "decision": "match|partial|no", "note"}` (note ≤ 120 ký tự; bắt buộc với `partial`).

## Tự kiểm (bắt buộc trước khi trả lời)
`$PY -m vnsoc.match.review check data/interim/match_parts/<LÔ>.jsonl` → 0 dòng có vấn đề; số dòng đầu ra = số dòng bảng.

## Trả về
Tóm tắt ≤ 120 từ: số match / partial / no, các kiểu nhầm hay gặp của mã ứng viên, kết quả tự kiểm.
