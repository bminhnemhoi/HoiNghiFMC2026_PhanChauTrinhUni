```yaml
reviewer: rev-editor
milestone: M2
recommendation: minor
scores: {importance: 6, novelty: 6, rigor: 6, feasibility: 7, q1_likelihood: 5, fit: 7}
fatal_flaws: []
required_changes:
  - {id: 1, severity: major, where: "Addendum 4 §1 (dòng 23, 28); docs/DECISIONS.md D65 mục (7) (dòng 242); scripts/modal_ollama.py dòng 35 và 221–224; configs/models.yaml local_engine.pins", what: "Addendum 4 cam kết runner từ chối khi manifest khác pin và ghim manifest vistral 5709609f…. Nhưng D65 (7) ghi rằng manifest vistral dựng lại trên Modal là 4b59c7da1407 và được chấp nhận bằng --accept-manifest, nên lượt chạy chính của vistral sẽ trái văn bản tải lên OSF. Ngoài ra, runner Modal mặc định GPU = L4 (biến VNSOC_MODAL_GPU), trong khi §5 đăng ký A10G cho mọi yêu cầu chính. Chỉ cần quên một biến môi trường là phần cứng bị trộn, và theo §5 đổi GPU làm 3–6% nhãn thay đổi.", acceptance: "Addendum 4 §1 và configs có pin manifest Modal của vistral (SHA-256 đầy đủ), kèm câu nêu ngoại lệ (trọng số d7a2da04… và template khớp). Runner từ chối yêu cầu stage=main khi GPU khác A10G, trừ khi bật cờ dự phòng L4 theo nguyên khối của §5. Có test."}
  - {id: 2, severity: major, where: "Addendum 4 dòng 77; configs/budget.yaml modal.cap_usd (=10); state/progress.json HG4.14 (depends_on chỉ có T4.7); state/HUMAN_TODO.md dòng 53 (HG4.11); Phụ lục A §6, §9", what: "Bản sẽ tải lên còn ô trống 'USD [__] … on [__]'. HG4.14 không phụ thuộc HG4.16 hay HGR2.4, nên có thể tải lên một bản chưa đủ. HG4.11 bảo đặt giới hạn Console 'tối đa 25 USD (cận trên 20,97)', trái với §6 dòng 93 ('at least USD 36'; dự kiến 31,2 + 1,44 USD). Làm theo hướng dẫn này thì lô Sonnet hỏng giữa chừng. Phụ lục A dùng chữ 'unlocking' nhưng không định nghĩa đó là sự kiện nào, có dấu thời gian ra sao và hạn cuối là khi nào; cũng không có cổng mã chặn việc chấm điểm trước HG4.13. Vì vậy không ai kiểm chứng được cam kết 'kiểm xong trước khi mở khóa', và người viết có thể chọn lúc mở khóa sau khi đã thấy một phần kết quả của người kiểm.", acceptance: "Bản tải lên không còn '[__]'. HG4.14 phụ thuộc HG4.16 và HGR2.4. HG4.11 ghi ≥ 36 USD. Phụ lục A §6 định nghĩa mở khóa là lần chạy vnsoc.grade đầu tiên trên bản ghi stage=main, có dấu thời gian ghi vào state/gates. Mở khóa không sớm hơn lúc đã nhập đủ hai tệp trả về, và có hạn cuối cố định (ví dụ 11/12/2026); quá hạn thì áp §9, và nếu không phần nào xong thì bỏ hẳn vai 'validation'. Có cổng mã kèm test."}
  - {id: 3, severity: major, where: "Addendum 4 §3 (dòng 40), §4 (dòng 48), §6", what: "Các đầu vào thật của lượt chạy chưa có băm. Thứ nhất là data/processed/rag/retrieved_v1.jsonl: tệp tạo ngày 18/11 bằng Ollama 0.40.16, quyết định nội dung mọi yêu cầu A2, và không dựng lại được từ data/frozen nếu không chạy lại embedding. Thứ hai là tệp yêu cầu và tệp prompt của lượt chạy chính. Thứ ba là tệp yêu cầu Claude cùng thứ tự mẩu của nhánh Claude.", acceptance: "Addendum 4 ghi SHA-256 đầy đủ của: retrieved_v1.jsonl (hiện e38e8f9c27d5…); data/runs/main/requests/{requests,prompts,index}.jsonl (requests e3c5db462a15…, prompts c944f9308b17…); results/run_plan.json (39c8eca4f063…); data/runs/claude/requests/requests.jsonl. Runner kiểm băm trước khi gửi."}
  - {id: 4, severity: major, where: "Addendum 4 (thêm mục 'Reporting rule'); manuscript/main.md dòng 3, 6, 30, 32", what: "Bài sẽ đặt khoảng 12 phiên bản H1 cạnh nhau (§7, §8, §10.1–10.8, §13, Phụ lục A §7), nhưng chỉ vấn đề cỡ test có quy tắc 'robust' (dòng 129). Hai sai lệch đã biết trước khi chạy đều có lợi cho H1. (i) 16/242 mẩu H1 là errata DR8 (dòng 158): câu trả lời đúng theo một văn bản Bộ Y tế hiện hành khác bị chấm nhãn 4. (ii) 78/242 mẩu (32,2%) có giá trị nước ngoài trùng một giá trị Bộ Y tế cùng tham số (dòng 143). Cỡ test thật của H1 là 0,037, và 0,076 khi các câu trả lời phụ thuộc theo văn bản. Tóm tắt (dòng 30, 32) báo tỉ lệ quy được nguồn theo bản thường và đã có sẵn câu kết luận OPTION A. Tên bài (dòng 3) đưa nhánh khám phá lên tiêu đề, trong khi §5.3 buộc chốt tên trước khi có kết quả (dòng 6).", acceptance: "Addendum 4 ghi trước năm điều. (a) Quyết định đăng ký được báo nguyên; câu kết luận của tóm tắt chỉ viết 'supported' khi cận dưới của Δ > 0 ở cả 10.4, 10.3, k_i = 1 và B.10; nếu không, câu kết luận nêu tên phân tích làm kết quả thay đổi. (b) Tỉ lệ quy được nguồn trong tóm tắt đi kèm bản nhãn 4 chặt. (c) Nếu H1 âm tính, báo cận trên KTC của Δ và lực 0,59 ở kịch bản vừa. (d) Mọi số Claude trong tóm tắt kèm ghi chú 'default decoding, 1,024 tokens, not comparable'. (e) Tên bài được chốt trước khi chạy; khuyến nghị giữ 'small open-weight' và không đưa nhánh khám phá vào tên."}
  - {id: 5, severity: minor, where: "src/vnsoc/run/claude_arm.py atom_order; data/runs/claude/requests/requests.jsonl; Addendum 4 §6", what: "120 mẩu kiểm bộ chấm nằm lẫn trong thứ tự ngẫu nhiên, chiếm 1.030/12.030 yêu cầu mỗi mô hình (8,6%, khoảng 2,7 USD với Sonnet), dù các mẩu này bị loại khỏi mọi phân tích (D58). Nếu quy tắc dừng được áp dụng, chúng còn làm tập con dùng được nhỏ đi.", acceptance: "Trước khúc đầu tiên: bỏ các mẩu này khỏi nhánh Claude hoặc xếp chúng cuối hàng (như ở mô hình mở), rồi cập nhật số yêu cầu và chi phí ở §6."}
  - {id: 6, severity: minor, where: "src/vnsoc/run/collect.py dòng 51–52; src/vnsoc/run/api_batch.py fetch_anthropic", what: "RunRecord của Claude sẽ ghi temperature 0,0 và max_tokens 128/384 lấy từ index, trong khi lệnh gọi thật không đặt temperature và dùng 1.024 token. Lý do dừng 'max_tokens' chưa được chuẩn hóa thành 'length'. Mã mô hình do API trả về không được lưu.", acceptance: "Bản ghi Claude có temperature null, max_tokens 1024, finish_reason đã chuẩn hóa và mã mô hình do API trả về. Có test."}
  - {id: 7, severity: minor, where: "Addendum 4 §2 (dòng 36), §5 (dòng 69); manuscript/main.md dòng 126, 263, 437", what: "Phép chạy lại 150/150 làm trên L4 với qwen3_8b. Trên A10G, loại GPU dùng cho lượt chạy chính, chỉ có 50 mẫu A2 chạy theo hai thứ tự; không có lượt greedy nào, và không có sailor2 hay vistral. Câu 'one model load' cho mỗi cửa sổ không còn đúng khi các khúc chạy trên nhiều container. Dòng 263 ('part of the matrix') và dòng 437 (laptop) đã lỗi thời.", acceptance: "Hoặc đăng ký một lượt chạy lại rẻ trên A10G (ví dụ chạy lại ở cuối 150 yêu cầu chính đầu tiên của mỗi mô hình), hoặc thu hẹp câu chữ thành 'L4, qwen3_8b'. Sửa dòng 263 và 437."}
  - {id: 8, severity: minor, where: "manuscript/main.md dòng 423; release/zenodo_v1/README.md dòng 14", what: "Câu 'H2 replicates … Wang and Suresh' đã được viết sẵn, trong khi lực của H2 ở kịch bản vừa chỉ là 0,07. README Zenodo (HG4.5 chưa Publish) viết 'Two student co-authors check a sample' ở thì hiện tại, dù việc kiểm chưa làm.", acceptance: "Câu về H2 viết ở dạng phụ thuộc kết quả. README ghi 'are scheduled to check (Addendum 4)', hoặc được cập nhật sau HG4.13."}
  - {id: 9, severity: minor, where: "prereg/submitted/osf_preregistration.md dòng 51; Addendum 4 §7, dòng 77", what: "Phần Description đã đăng ký ghi 'No LLM is used as a judge … AI agents only check the grader on samples'. Câu này không còn đúng, vì §7 có thể đưa vào tóm tắt một ước lượng H1 hiệu chỉnh theo nhãn tham chiếu do AI gán. Ngoài ra, tên workspace Modal cá nhân xuất hiện trong một văn bản công khai.", acceptance: "Addendum 4 có một câu đính chính Description. Bản OSF không còn tên workspace."}
  - {id: 10, severity: minor, where: "Addendum 4 §7; src/vnsoc/analysis/label_audit.py", what: "§7 chưa nêu ba thứ: tổng cỡ mẫu kiểm nhãn dự kiến; quy tắc (kèm seed) chọn 60 câu cho người kiểm; số lần lặp B của bootstrap (mã mặc định 2.000, trong khi bản đăng ký dùng 10.000).", acceptance: "§7 ghi n dự kiến theo từng tầng, quy tắc và seed của tập con 60 câu, và giá trị B."}
```

## Nhận xét của biên tập viên (M2, vòng 2)

**1. Các yêu cầu của vòng 1**

- **#2: đạt.** §7 (dòng 103–109): mẫu kiểm phân tầng nhãn × mô hình × ô, lấy mọi câu nhãn 4/trùng mồi của tập H1 (tối đa 200), PPV từng mô hình kèm KTC, ngưỡng 0,85 ghi trước; có test.
- **#3: đạt.** §8: H1 242/191/23, H2 49/44, lực H2 0,79/0,07, kèm câu "inconclusive". Tác giả còn tự phát hiện cỡ test thật của H1 là 0,037 (0,076 khi phụ thuộc theo văn bản; `power_addendum4.csv`) và khai ra thay vì lặng lẽ sửa quy tắc. Đó là cách làm đúng.
- **#4: đạt.** Bản thảo và README Zenodo không còn "A0–A6", "A0 to A4", "independent passes"; RQ4 ghi "Not run (DR6)" (dòng 397); giới hạn Bazerbachi ở dòng 423.
- **#1: thủ tục đạt, kết quả chưa có.** Phụ lục A có mẫu 100/200/50 kèm seed và băm (tôi tính lại SHA-256, khớp), phiếu mù, ngưỡng ghi trước, lời khai dự phòng §9. "Mở khóa" chưa được định nghĩa (mục 2).
- **#5: mã đạt** (laptop, Modal và api_batch đều chặn khi HG4.14 chưa xong), nhưng Addendum 2–3 hơn ba tuần vẫn chưa có dấu thời gian OSF.
- **#6** hết hiệu lực vì không còn trộn phần cứng. **#7–#9 đạt** (`h1_vs_rest.csv`; Bảng 4 dòng 352–357; checklist TRIPOD-LLM; Bảng 1 đủ bốn công trình).

**2. Vấn đề mới**

*Nhánh Claude.* Gửi theo khúc nguyên mẩu, thứ tự ngẫu nhiên cố định, có quy tắc dừng; dự kiến 31,2 + 1,44 USD, trong trần; sổ chi khớp chi phí thật hai lượt thử (0,11 USD). Ba lỗi:
- HG4.11 (HUMAN_TODO dòng 53) bảo đặt Console "tối đa 25 USD", trái §6 ("at least USD 36").
- 1.030/12.030 yêu cầu mỗi mô hình (8,6%) thuộc 120 mẩu kiểm bộ chấm, nằm lẫn trong thứ tự ngẫu nhiên.
- `collect.py` sẽ ghi temperature 0,0 và max_tokens 128/384 vào bản ghi Claude.

Giới hạn 1.024 token cộng giải mã mặc định làm nhiễu mọi phép so giữa hai nhánh. Addendum đã nêu, nhưng tên bài đề xuất (dòng 3) đưa nhánh khám phá lên tiêu đề, và tóm tắt (dòng 30) báo Δ của Claude không kèm cảnh báo.

*Một loại GPU, tuần tự.* Quyết định đúng (đổi GPU làm 3–6% nhãn thay đổi). Nhưng:
- `modal_ollama.py` mặc định L4.
- D65 (7) chấp nhận manifest vistral 4b59c7da1407 khác pin bằng `--accept-manifest`, trái câu "refuse" ở §1 dòng 28.
- Phép chạy lại 150/150 làm trên L4 với qwen3_8b; trên A10G chỉ có 50 mẫu A2, không có lượt greedy, không có sailor2 hay vistral. Bản thảo dòng 126 lại ngầm hiểu là A10G; dòng 263 ("part of the matrix") và 437 (laptop) đã lỗi thời.

*Sửa hàng đợi.* Đúng và đã khai; riêng câu "one model load" mỗi cửa sổ không còn đúng hẳn khi chia khúc qua nhiều container.

*Errata và kiểm nhãn.* Đúng quy tắc đăng ký: tập đóng băng là tập chính, errata vào độ nhạy. Điều tôi lo là chiều sai lệch:
- 16/242 mẩu H1 là errata DR8 (dòng 158): câu đúng theo một văn bản Bộ Y tế hiện hành khác bị chấm nhãn 4.
- 78/242 (32,2%) có giá trị nước ngoài trùng giá trị Bộ Y tế cùng tham số (dòng 143).

Cả hai đẩy π_f lên, có lợi cho H1. Bài sẽ có khoảng 12 phiên bản H1 cạnh nhau, nhưng chỉ vấn đề cỡ test có quy tắc "robust". Không ghi trước câu chữ cho tóm tắt thì người viết sẽ chọn câu sau khi thấy số. Đây là chỗ dễ vượt dữ liệu nhất (mục 4).

**3. Trước yêu cầu chạy chính đầu tiên: mục 1–4 (major)**

Chỉ cần sửa văn bản, cấu hình và vài dòng mã; không đổi giả thuyết hay ngưỡng. Không tải Addendum 4 khi còn ô "[__]" (dòng 77). Băm `retrieved_v1.jsonl` phải có trong bản OSF: đó là đầu vào A2 duy nhất không dựng lại được từ `data/frozen`.

**4. Khả năng ở Q1**

Gói trước khi chạy nay minh bạch hơn mặt bằng chung: lệch nào cũng có ngày, lý do và băm. Rủi ro còn lại nằm ở dữ liệu: chuẩn tham chiếu do AI làm, bộ chấm trượt kiểm định hai lần, κ quần thể 0,07, 13,3% cặp partial khác khái niệm. Nếu HG4.13 xong và PPV nhãn 4 vượt ngưỡng, bài đủ sức gửi JMIR Med Inform; không có kết quả người kiểm thì rủi ro bị từ chối ở bàn biên tập vẫn như vòng 1.
