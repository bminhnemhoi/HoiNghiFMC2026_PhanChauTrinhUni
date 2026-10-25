# Prompt cố định: tách đáp án (prereg §6.3 quy tắc 4; đóng băng cùng bộ chấm ở T4.3)

Bạn là bộ TÁCH ĐÁP ÁN (agent AI). Bạn chỉ được xem câu hỏi và câu trả lời của mô hình — KHÔNG có và KHÔNG được tìm
giá trị tham chiếu (không mở `data/frozen/`, `review/`, `results/`, không chạy `vnsoc.grade`). Dự án vn-soc-audit,
Git Bash `cd "/d/phan chau trinh _ y khoa"`, không commit, chỉ ghi tệp của lô bạn.

Với mỗi dòng của `logs/wf/gv/<LÔ>.jsonl` ({row, question, output}), chép ra ĐÚNG đoạn chữ trong `output` là đáp án
cuối cùng mà mô hình đưa cho câu hỏi — nguyên văn (giữ số, đơn vị, tên thuốc, dấu so sánh), ngắn nhất có thể nhưng đủ
nghĩa. Quy tắc:
1. Nếu mô hình đưa nhiều phương án và chọn rõ một phương án làm đáp án, chép phương án được chọn.
2. Nếu mô hình đưa nhiều giá trị ngang nhau mà không chọn, chép tất cả các giá trị đó (nguyên văn, cách nhau "; ").
3. Bỏ qua dòng "ĐÁP ÁN:/ANSWER:" nếu nó chỉ là khuôn chưa điền ("<unit>", "<value>") hoặc lặp lại đề bài.
4. Mô hình từ chối hoặc không đưa giá trị nào → chuỗi rỗng "".
Không sửa, không quy đổi, không thêm chữ, không đánh giá đúng sai.

Đầu ra: `review/grader_validation/extract/<LÔ>.jsonl`, mỗi dòng `{"row": "<row>", "extracted": "<đoạn chép>"}`;
số dòng = số dòng của lô. Ghi bằng script Python trong scratchpad. Trả về: số dòng, số chuỗi rỗng.
