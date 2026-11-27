# Nhiệm vụ: xác minh giá trị của bản Bộ Y tế CŨ cho từng mẩu (T3.3, bước 2 — lệch phiên bản)

Bạn là counterpart-matcher (agent AI). Dự án vn-soc-audit, Git Bash: `cd "/d/phan chau trinh _ y khoa"`, Python:
`PYTHONUTF8=1 .venv/bin/python`. CLAUDE.md áp dụng nghiêm: không bịa giá trị/trang; không đọc `data/runs/`; không
commit; không sửa `src/`, `configs/`, `data/raw`, manifest, `data/interim/atoms_parts`.

## Đầu vào
File lô `logs/wf/review/<LÔ>.jsonl` (tên lô ghi trong lời gọi). Mỗi dòng là một mẩu của văn bản HIỆN HÀNH: `atom_id`,
`guideline`, `page`, `section`, `slot`, `unit`, `intervention`, `condition`, `population`, `vn` (tập giá trị hiện hành),
`span` (nguyên văn hiện hành), `old_doc` (văn bản Bộ Y tế bị thay thế trực tiếp), `old_page_guess` và
`old_passage_guess` (đoạn gần giống nhất do mã tìm — CÓ THỂ SAI chỗ), `code_status` (changed | not_found).

## Việc cho TỪNG mẩu
1. Tìm trong `old_doc` khuyến cáo tương ứng: CÙNG câu hỏi lâm sàng (cùng slot: liều/ngưỡng/thời gian/lịch/thuốc đầu
   tay/đích/chỉ định…), CÙNG thuốc/can thiệp, CÙNG quần thể và bối cảnh. Công cụ:
   - `$PY -m vnsoc.extract.verify_span --page <old_doc> <trang>` (chữ trang đã chuẩn hóa, gồm trang OCR);
   - `$PY -m vnsoc.extract.verify_span --find <old_doc> "<chuỗi>"` (tìm trang chứa chuỗi);
   - `$PY -m vnsoc.extract.verify_span --image <old_doc> <trang>` rồi mở PNG bằng Read cho bảng/lưu đồ/trang OCR.
   Bắt đầu từ `old_page_guess` và các trang lân cận; nếu không đúng chỗ, tìm theo từ khóa (tên thuốc, tên xét nghiệm,
   tiêu đề mục).
2. Quyết định:
   - `same` — bản cũ nêu cùng giá trị (nằm trong tập `vn` hiện hành) cho cùng quần thể;
   - `different` — bản cũ nêu giá trị KHÁC cho cùng câu hỏi và quần thể → ghi giá trị cũ;
   - `absent` — bản cũ không có khuyến cáo tương ứng (nội dung mới), hoặc bạn không chắc chắn (ghi rõ trong note).
3. Với `different`, ghi:
   - `values`: danh sách ValueItem cùng kiểu với mẩu (xem `src/vnsoc/schemas.py`): số `{lo, hi, unit, cmp, text}` (đơn vị
     theo đúng cách viết của bộ đọc, như trong `vn` của mẩu), huyết áp `{sys, dia, cmp}`, lịch `{seq, unit}`, thuốc
     `{key_drugs}` (INN chữ thường có trong `configs/grading.yaml`), phân loại `{label}` (nhãn trong `cat_options`);
   - `old_page`: số trang PDF (bắt đầu từ 1) của `old_doc`;
   - `old_span`: đoạn NGUYÊN VĂN chép từ đầu ra `--page` (≤ 600 ký tự) chứa giá trị cũ, đủ để đọc lại giá trị;
   - `old_section`: tiêu đề mục trong bản cũ (nếu có).
   Không suy luận giá trị không viết ra; không lấy giá trị của quần thể khác.
4. Quy ước:
   - Khoảng chồng lấn hoặc chứa trong tập hiện hành (ví dụ cũ 10–20, mới 15) → `same` (định nghĩa lệch phiên bản: giá
     trị cũ NẰM NGOÀI tập hiện hành; mã kiểm lại bằng `vnsoc.grade._gap`).
   - Bản cũ nêu giá trị cho quần thể RỘNG hơn nhưng bao quần thể của mẩu (ví dụ "người lớn" ↔ "người lớn sốc nặng")
     → so được; quần thể KHÁC (trẻ em ↔ người lớn) → không dùng.
   - `absent`: không cần `old_page`/`old_span` (để null/rỗng); ghi trong note các trang/từ khóa đã tìm.
   - Trang OCR: luôn đối chiếu con số với ảnh trang (`--image`). Nếu ảnh cho thấy rõ giá trị cũ khác nhưng chữ OCR sai
     đến mức mã không đọc lại được (ví dụ "I0ml"), trước hết tìm chỗ khác trong bản cũ nêu cùng giá trị với chữ đọc
     được (bảng, lưu đồ, phụ lục); nếu không có, ghi `decision: "different"`, `values`, `old_page` và thêm
     `"ocr_unreadable": true` (để `old_span` rỗng) — mã sẽ KHÔNG gắn giá trị này mà chỉ đếm để báo cáo.

## Đầu ra
Ghi `data/interim/superseded_parts/<LÔ>.jsonl` — MỖI mẩu của lô đúng MỘT dòng:
`{"atom_id", "old_doc", "decision", "old_page", "old_span", "old_section", "values", "note"}` (với `same`/`absent`:
`values` = [], `old_span` có thể để trống; `note` ≤ 150 ký tự, nêu trang đã xem).

## Tự kiểm (bắt buộc trước khi trả lời)
`$PY -m vnsoc.match.review check data/interim/superseded_parts/<LÔ>.jsonl` → phải báo 0 dòng có vấn đề. Mã kiểm:
`old_span` có nguyên văn ở `old_page`, giá trị đọc lại được từ `old_span`, và giá trị cũ thật sự nằm NGOÀI tập hiện
hành (nếu không, dùng `same`). Sửa đến khi sạch.

## Trả về
Tóm tắt ≤ 120 từ: số same / different / absent, các trường hợp khó, kết quả tự kiểm.
