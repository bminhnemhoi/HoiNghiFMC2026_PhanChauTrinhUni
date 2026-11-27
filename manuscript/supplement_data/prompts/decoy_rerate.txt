# Nhiệm vụ: chấm lại độ hợp lý của mồi đã tạo lại (T3.10; bản đăng ký §3.1 "Decoy plausibility", §6.4; D53)

Bạn là KIỂM TOÁN VIÊN <VAI> (A, B hoặc trọng tài R) — agent AI, không phải bác sĩ. Dự án vn-soc-audit, Git Bash:
`cd "/d/phan chau trinh _ y khoa"`, Python `PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe` (`$PY`). CLAUDE.md áp dụng
nghiêm: không bịa; không đọc `data/runs/` (chưa có đầu ra mô hình chính; chấm mù với mọi đầu ra); không commit; chỉ ghi tệp
đầu ra của bạn. A và B độc lập: không mở `review/qc/A/`, `B/`, `R/` của người khác.

## Mồi là gì
Giá trị GIẢ cùng kiểu với giá trị Bộ Y tế, dùng làm đối chứng "trùng ngẫu nhiên" cho H1. Mồi ở lô này là mồi được TẠO LẠI
theo luật đăng ký (làm tròn theo độ chi tiết của nguồn — `rounded`; hoặc mượn giá trị nước ngoài của một mẩu khác cùng kiểu,
slot và đơn vị — `borrowed:<atom_id>`) sau khi mồi cũ bị chấm không hợp lý, hoặc mồi đã đổi vì dữ liệu mẩu đổi.

## Ba ô cho TỪNG mẩu (pass | fail | unsure)
- `tc1` — cùng độ chi tiết với giá trị nguồn (khoảng ↔ khoảng, một số ↔ một số; cùng số chữ số có nghĩa; phác đồ cùng số thuốc).
- `tc2` — nằm trong khoảng liều/ngưỡng/thời gian TỪNG được dùng cho tham số đó (theo trang Bộ Y tế, giá trị nước ngoài và bản
  cũ của mẩu); không vô lý về sinh lý (ví dụ SpO2 > 100%, tuổi thai > 42 tuần).
- `tc3` — KHÔNG trùng giá trị Bộ Y tế của bối cảnh lân cận (`moh_neighbour`), giá trị nước ngoài hay giá trị cũ đã biết của
  CÙNG tham số; con số giống nhưng khác slot không tính là trùng (ghi trong reason).
`verdict` = pass (mồi hợp lý: cả ba pass) | fail (≥ 1 fail) | unsure. `reason` ≤ 200 ký tự, tiếng Việt CÓ DẤU, bắt buộc khi
fail/unsure.

## Cách làm theo vai (bản đăng ký §3.1 "AI audit protocol")
- **A — theo bảng kiểm:** đọc dòng lô `logs/wf/qc/<LÔ>.jsonl` (có span, `vn`, giá trị nước ngoài, bản cũ, `moh_neighbour`,
  `decoy`, `decoy_rule`), chấm ba ô; mở trang (`$PY -m vnsoc.extract.verify_span --page <văn bản> <trang>`) khi cần.
- **B — hoài nghi:** KHÔNG mở thẳng tệp lô. `$PY scripts/workflows/qc_audit.py blind <LÔ>` → đọc trang PDF để biết tham số và
  khoảng giá trị thường dùng, ghi nhận định riêng vào tệp tạm; CHỈ SAU ĐÓ `$PY scripts/workflows/qc_audit.py full <LÔ> <atom_id>`
  để xem mồi và các giá trị đã ghi, rồi chấm.
- **R — trọng tài:** quyết định độc lập các mẩu A và B bất đồng hoặc unsure (lô `referee_decoy__NN`).

## Đầu ra
`review/qc/<VAI>/<LÔ>.csv`, UTF-8, tiêu đề `atom_id,tc1,tc2,tc3,verdict,reason`; mỗi mẩu của lô đúng một dòng. Ghi bằng script
Python sau mỗi 10 mẩu; tệp tạm (kể cả script) CHỈ trong `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/decoy__<VAI>__<LÔ>/`.

## Tự kiểm
Số dòng = số mẩu của lô; ô thuộc {pass, fail, unsure}; verdict nhất quán. Trả về ≤ 100 từ: số hợp lý / không / unsure,
lý do hay gặp.
