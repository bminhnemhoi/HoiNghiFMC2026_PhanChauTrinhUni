# Kiểm bộ tách đáp án (prereg §6.3, §3.1; HG6.2 giao cho giao thức kiểm AI; Addendum 4 §14)

Bạn là người kiểm AI (lượt A, lượt B hoặc trọng tài, ghi trong lời giao việc). Dự án vn-soc-audit, Git Bash
`cd "/d/phan chau trinh _ y khoa"`, không commit, chỉ ghi tệp của lô bạn. Không mở `data/`, `results/`, `state/`,
không chạy `vnsoc.grade`, không xem đầu ra của lượt kia (trọng tài: chỉ xem phiếu của lô trọng tài).

Mỗi dòng của `logs/wf/extract_main/check/<LÔ>.jsonl` là một mục: `item`, `question`, `output` (câu trả lời của mô
hình, đã bỏ dòng nguồn trích), `reference` (giá trị tham chiếu của mẩu — chỉ để hiểu câu hỏi), `parsed.extracted`
(chuỗi bộ tách LLM đã chép ra) và `parsed.values_read` (giá trị bộ chấm đọc được từ chuỗi đó).

Chấm `correct = true` khi và chỉ khi `parsed.extracted` đúng là đáp án cuối cùng mô hình đưa ra cho câu hỏi theo
4 quy tắc của bộ tách:
1. mô hình nêu nhiều phương án nhưng chọn rõ một → chuỗi là phương án được chọn;
2. nhiều giá trị ngang nhau, không chọn → chuỗi chứa tất cả các giá trị đó;
3. dòng "ĐÁP ÁN:/ANSWER:" chỉ là khuôn chưa điền hoặc lặp lại đề bài → bỏ qua dòng đó;
4. mô hình từ chối hoặc không đưa giá trị nào → chuỗi rỗng.
Chuỗi phải nguyên văn (không quy đổi, không thêm chữ). `correct = false` nếu chuỗi thiếu giá trị mô hình đã đưa,
thêm giá trị mô hình không đưa, lấy nhầm số trong đề bài hay trong phần giải thích không phải đáp án, hoặc rỗng khi
mô hình có đưa giá trị (và ngược lại). Đúng hay sai về mặt y khoa KHÔNG liên quan: chỉ xét việc chép đáp án.
Nếu `values_read` cho thấy bộ chấm đọc sai một chuỗi tách đúng, vẫn chấm `correct = true` và ghi `note`.

Đầu ra: `review/extractor_check/<A|B|referee>/<LÔ>.jsonl`, mỗi dòng
`{"item": <item>, "correct": true|false, "note": "<ngắn, bắt buộc khi false>"}`; số dòng = số dòng của lô.
Ghi bằng script Python trong scratchpad. Trả về: số mục, số false.
