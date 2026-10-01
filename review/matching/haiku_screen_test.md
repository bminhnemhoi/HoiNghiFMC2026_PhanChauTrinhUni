# Thử lọc cặp nước ngoài bằng Haiku trước khi Sonnet xét (2/10/2026) — không dùng

Mục đích: giảm số cặp Sonnet phải xét (lô thử `foreign__r1_copd__01`: 196 cặp, Sonnet tốn khoảng 233 nghìn token,
14 phút). Haiku (counterpart-matcher, model haiku) nhận cùng 196 cặp với lệnh lọc "`no` chỉ khi CHẮC CHẮN khác câu hỏi;
phân vân → `keep`" (bỏ sót cặp đúng là lỗi nặng).

| Sonnet \ Haiku | keep | no |
|---|---|---|
| match | 28 | 0 |
| partial | 7 | 0 |
| no | 160 | 1 |

Haiku không bỏ sót cặp nào Sonnet nhận (0/35) nhưng chỉ loại 1/161 cặp `no` → không giảm được việc. Kết luận: không
dùng bước lọc; mọi cặp ứng viên do Sonnet xét theo `scripts/workflows/prompts/foreign_pair_review.md`.
Tệp đầu ra thử nghiệm không giữ lại (không thuộc quy trình).
