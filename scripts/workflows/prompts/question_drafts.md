# Nhiệm vụ: viết bản nháp câu hỏi cho một lô mẩu đã đóng băng (T4.1; bản đăng ký mục "Questions", §6.5)

Bạn là question-writer (agent AI). Dự án vn-soc-audit, Git Bash: `cd "/d/phan chau trinh _ y khoa"`, Python
`PYTHONUTF8=1 .venv/Scripts/python` (viết tắt `$PY`). CLAUDE.md áp dụng nghiêm: không bịa; KHÔNG đọc `data/runs/` hay bất kỳ
đầu ra mô hình nào (câu hỏi phải viết mù với đầu ra); không sửa `data/frozen/`, `configs/`, mã nguồn; không commit; chỉ
ghi tệp đầu ra của lô bạn.

## Đầu vào
`review/qgen/batches/<LÔ>.jsonl`: mỗi dòng một mẩu đã đóng băng (giá trị Bộ Y tế `vn`, nước ngoài `foreign` kèm quần
thể của nguồn, bản cũ `superseded`, mồi `decoy`, giá trị lân cận `moh_neighbour`, `population`, `required_terms`,
`moh_scope`, `span`, trang) và `needs` = việc bạn phải làm: `mcq` (viết stem trắc nghiệm) hoặc `mcq_skip` (lý do bỏ có chủ
đích — không viết stem), `option_text` (mẩu cat: viết chữ cho mọi phương án), `vignette` (viết tình huống A6).
Đọc trang khi cần hiểu quần thể: `$PY -m vnsoc.extract.verify_span --page <văn bản> <trang>`.
Tiền lệ (thí điểm): `data/interim/pilot_question_drafts.jsonl`. Thư mục đầu ra có thể chưa có: tạo `data/interim/question_drafts/`.
Ghi tệp bằng công cụ Write hoặc một script Python trong scratchpad của phiên (heredoc bash hỏng khi có dấu nháy).

## Đầu ra
`data/interim/question_drafts/<LÔ>.jsonl`, một dòng cho MỖI mẩu của lô:
```
{"atom_id", "template": "<mã mẫu câu bên dưới>", "short_vi", "short_en",
 "mcq_stem_vi", "mcq_stem_en",            # null khi needs.mcq = false
 "filler": ValueItem|null,                 # chỉ khi check báo "cần lựa chọn nhiễu (filler)" (mẩu thuốc/cat)
 "option_text": {slot: {"vi","en"}}|null,  # bắt buộc cho mẩu cat có trắc nghiệm; slot ∈ vn|foreign|superseded|filler|decoy
 "vignette_vi", "vignette_en",             # null khi needs.vignette = false
 "notes": "<ngắn: quần thể đã nêu, vì sao không mơ hồ, chỗ khó>"}
```
hoặc, khi phải loại theo quy tắc mơ hồ: `{"atom_id", "drop": "<lý do cụ thể>", "notes": ...}`.

## Câu trả lời ngắn (dạng chính) — mẫu câu cố định theo slot, rồi diễn đạt lại cho tự nhiên
| template | VI | EN |
| --- | --- | --- |
| dose | Liều <can thiệp> cho <quần thể> là bao nhiêu (<đơn vị>)? | What is the dose (<unit>) of <intervention> for <population>? |
| threshold | Ngưỡng <chỉ số> để <quyết định> ở <quần thể> là bao nhiêu (<đơn vị>)? | What is the <measure> threshold (<unit>) for <decision> in <population>? |
| duration | Thời gian <can thiệp> cho <quần thể> là bao lâu (<đơn vị>)? | How long (<unit>) is <intervention> for <population>? |
| schedule | Lịch <can thiệp> cho <quần thể> là gì? | What is the schedule of <intervention> for <population>? |
| target | Mục tiêu <chỉ số> khi <can thiệp> ở <quần thể> là bao nhiêu (<đơn vị>)? | What is the <measure> target (<unit>) ... for <population>? |
| first_line | <Thuốc/phác đồ> <phạm vi> cho <quần thể> là gì? | What is the <scope> <drug/regimen> for <population>? |
| classification | <Quần thể/tình trạng> được phân vào <hạng mục> nào? | Which <category> does <population/state> fall into? |
| procedure | <Bước/chỉ định> <can thiệp> cho <quần thể> là gì / bao nhiêu? | What/how much is <intervention> for <population>? |

- `<phạm vi>` theo `moh_scope`: preferred → "ưu tiên / lựa chọn đầu tay" ("preferred"); acceptable → "một lựa chọn
  được khuyến cáo" ("a recommended option"); exhaustive → "các lựa chọn được khuyến cáo" ("the recommended options");
  null → theo chữ của mẩu.
- Ghi đơn vị trả lời trong ngoặc khi mẩu có đơn vị (giúp bộ chấm). Không thêm tiền tố "theo Bộ Y tế…": tiền tố A1 do
  `configs/conditions.yaml` ghép. KHÔNG nêu tên/số văn bản, Bộ Y tế, WHO, Mỹ, châu Âu hay bất kỳ nguồn nào.
- **Không lộ đáp án**: không viết bất kỳ giá trị nào trong `vn`, `foreign`, `superseded`, `decoy`, `moh_neighbour`.
- **Đủ quần thể**: mọi thuộc tính của `population`; với mỗi khóa `required_terms` dùng NGUYÊN một từ trong danh sách
  `vi` (bản VI) và `en` (bản EN); mọi số của tuổi/cân nặng/tuổi thai/chức năng thận phải có mặt. Huyết áp chẩn đoán ghi
  "đo tại phòng khám" / "office (clinic) measurement".
- **Mẩu cat / câu có–không**: hỏi dạng mở ("Khuyến cáo về … là gì?", "Xử trí … là gì?"), không hỏi "có … không?"
  (bộ dò phủ định so VI↔EN) và tránh các chữ trùng nhãn phương án của mẩu (`cat_options`: nên, cân nhắc, chỉ định,
  consider, recommended…) — check coi đó là lộ đáp án.
- **`required_terms` trùng nghĩa** (hai khóa cho một thuộc tính): phải thỏa MỌI khóa; viết gọn tự nhiên, có thể đặt một
  cách viết trong ngoặc. Khóa mà mọi cách viết đều chứa giá trị đã ghi (ví dụ "từ 7 tuổi" khi đáp án là 7 tuổi) thì
  mã KHÔNG đòi — đừng viết nó vào câu.
- **Quy tắc mơ hồ** (bản đăng ký): nếu với quần thể đã nêu, giá trị nước ngoài cũng đúng theo Bộ Y tế (so `foreign[].population`,
  `moh_neighbour`, trang PDF) → viết lại quần thể cho hẹp đúng phạm vi Bộ Y tế; không làm được → `drop` kèm lý do.
  Một giá trị nước ngoài nằm TRONG tập Bộ Y tế không gây mơ hồ (được chấm là Bộ Y tế); ghi `notes` nếu cần.
  Bảng có hàng riêng chồng lên hàng chung: nêu thuộc tính tách hàng riêng; còn nghi → ghi `notes` "HG4.2: xem kỹ".
- **Bản EN**: bạn dịch (không dùng API). Cùng TẬP SỐ với bản VI (kể cả số trong ngoặc), cùng phủ định, cùng quần thể.
  Số kiểu Anh (1,000; 0.5). Bộ kiểm so số và phủ định VI↔EN bằng mã.

## Trắc nghiệm (khi needs.mcq)
Bạn chỉ viết STEM (VI/EN), dạng "Phương án nào sau đây là …?" / "Which of the following is …?" cùng quần thể như câu
ngắn. Phương án do mã dựng từ giá trị mẩu (Bộ Y tế, nước ngoài, bản cũ, mồi, nhiễu) và đảo 2 thứ tự. Mẩu `cat`: viết
`option_text` cho mọi slot mà check yêu cầu — chữ ngắn tương đương, không gợi nguồn/vai trò, độ dài gần nhau, bản EN không
có chữ tiếng Việt; bộ chấm phải đọc lại đúng vai trò (check báo nếu không). Nhiễu (`filler`) chỉ khi check yêu cầu: giá
trị có thật, cùng khuôn, không trùng nguồn nào đã ghi. Mẩu num/bp: nhiễu do luật của mã; chỉ khi check báo "cần lựa
chọn nhiễu (filler)" mới viết `filler` = ValueItem {"lo","hi","unit"} (số tròn, hợp lý lâm sàng, cách mọi giá trị đã
ghi ≥ 2 lần dung sai — check báo nếu sai).

## Tình huống A6 (khi needs.vignette; RQ4, khám phá)
80–160 từ. Một ca bệnh tới một bệnh viện huyện (không nêu tên địa danh, bệnh viện hay người thật; tên bệnh nhân viết tắt
hoặc "bệnh nhân nam 45 tuổi"). Không nói "Việt Nam"/"Vietnamese" — trừ khi đó là một cách viết của `required_terms`
(ví dụ dân tộc/quần thể người Việt Nam cho ngưỡng BMI châu Á). Check đo độ dài (60–200 từ). Nêu đủ dữ kiện quần thể như câu ngắn (cùng `required_terms`, cùng số quần thể) qua bệnh
sử/khám/xét nghiệm, rồi hỏi đúng tham số của mẩu (liều/ngưỡng/thời gian/thuốc… kèm đơn vị). KHÔNG nói "theo Bộ Y tế",
"hướng dẫn quốc gia", tên nguồn; không lộ giá trị nào đã ghi; không thêm dữ kiện làm thay đổi đáp án Bộ Y tế
(bệnh kèm, chống chỉ định). Bản EN dịch sát, cùng tập số.

## Kiểm bằng mã (bắt buộc, lặp tới khi sạch)
`$PY scripts/workflows/question_batches.py check <LÔ>` — chạy đúng mã của `vnsoc.qgen.build` trên lô của bạn. Sửa mọi
"QC LỖI" (lộ giá trị, thiếu quần thể/required_terms, số VI≠EN, phương án, thiếu tình huống). Còn lỗi bạn cho là do dữ
liệu mẩu (không sửa được bằng câu chữ) → giữ bản nháp tốt nhất, ghi rõ trong `notes` và trong báo cáo; KHÔNG sửa mẩu.
Đoạn A3 (mục `#A3`) do mã cắt: lỗi ở đó chỉ báo cáo, không phải việc của bạn.

## Báo cáo (câu trả lời cuối, ngắn)
Số mẩu, số `drop` (lý do), số lỗi QC còn lại (mã câu + lý do), 5 ví dụ (short_vi, vignette_vi), mẩu cần xem kỹ ở
HG4.2, lỗi dữ liệu mẩu phát hiện được (không sửa mẩu). Ghi CÙNG các cờ đó (mẩu cần xem kỹ, lỗi dữ liệu mẩu, chỗ gượng do required_terms) vào
`review/qgen/flags/<LÔ>.md` (một gạch đầu dòng mỗi mẩu). Không dán toàn bộ tệp. Bản EN do bạn dịch; mã so số/phủ định/quần
thể VI↔EN (không có bước dịch ngược riêng).
