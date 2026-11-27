```yaml
reviewer: rev-editor
milestone: FMC-final   # gói FMC 2026 (P5): toàn văn + E-poster; thí điểm + thiết kế chính đã đóng băng
recommendation: minor
scores: {importance: 7, novelty: 7, rigor: 6, feasibility: 9, q1_likelihood: 5, fit: 8}
fatal_flaws: []
required_changes:
  - {id: 1, severity: major, where: "manuscript/fmc/fulltext_fmc.md §IV đoạn 1 (dòng 123)", what: "524 nhóm (qc.n_families, của 699 mẩu đủ điều kiện) bị dùng như phạm vi kiểm định H1; 'điều này' (nguyên nhân sai) không phải điều H1 kiểm định", acceptance: "câu dùng {{h1.n_atoms}}/{{h1.n_families}} (242/191), nêu rõ H1; không còn {{qc.n_families}} trong Bàn luận"}
  - {id: 2, severity: major, where: "fulltext_fmc.md Bảng 1 (dòng 97, 99, 100)", what: "hàng H1 không nêu tập kiểm định; '230 câu trắc nghiệm (hai thứ tự)' đếm thiếu; thiếu n của bản 1.3.3", acceptance: "hàng H1 có 242 mẩu/191 nhóm, gộp 3 mô hình; 5.038 = 2×(1.409+2×230)+1.300 đọc ra được"}
  - {id: 3, severity: major, where: "fulltext_fmc.md §2.4 (dòng 85), §3.1 (dòng 105)", what: "tên nhãn 6 'không nêu được giá trị' trái với tóm tắt đã nộp ('bộ chấm không đọc được') và Bảng 2", acceptance: "cả hai chỗ đều ghi 'không trích được giá trị'"}
  - {id: 4, severity: major, where: "fulltext_fmc.md §IV đoạn 2 (dòng 125)", what: "'làm tăng' với p = 0,15; 'kiểm ngữ cảnh' không nói do AI; thất bại DR1 của trích xuất không được bàn", acceptance: "có 'khám phá', 'AI kiểm ngữ cảnh', một câu nói trích xuất chưa đạt (DR1)"}
  - {id: 5, severity: major, where: "fulltext_fmc.md §V (dòng 131)", what: "'khả thi' không kèm việc trích xuất và bộ chấm đều chưa đạt ngưỡng đăng ký", acceptance: "câu Kết luận đầu tiên nêu cả hai thất bại"}
  - {id: 6, severity: minor, where: "fulltext_fmc.md §IV đoạn 1", what: "'mồi cho biết mức trùng ngẫu nhiên' trong khi chỉ 9/23 mồi hợp lý", acceptance: "câu nói 'ước lượng' và có {{pilot.decoy_plausible}}/{{pilot.decoy_rated}}"}
  - {id: 7, severity: minor, where: "fulltext_fmc.md §2.2 (dòng 79)", what: "mô tả mồi chỉ nói 'theo quy tắc định trước' (7/23 mồi thí điểm do AI đề xuất; Công bố AI nói khác)", acceptance: "mô tả có 'hoặc do tác nhân AI đề xuất'"}
  - {id: 8, severity: major, where: "poster: khung logo đơn vị tác giả; footer (configs/project.yaml)", what: "trái quy định header (thiếu logo đơn vị tác giả, khung trống) và footer (thiếu số điện thoại, địa chỉ)", acceptance: "preview.png có logo TĐT trong khung hoặc không còn khung; footer có địa chỉ + điện thoại"}
  - {id: 9, severity: minor, where: "fulltext_fmc.md §I (dòng 67, 69)", what: "'ngày càng' từ một nghiên cứu cắt ngang; phát biểu Wang & Suresh rộng hơn điều kiện gốc; thiếu tân ngữ câu Zhou", acceptance: "4 thay thế ở mục C9 đã áp"}
  - {id: 10, severity: minor, where: "fulltext_fmc.md §2.3, §3.2", what: "482 câu là của 65 mẩu chứ không phải 61; trắc nghiệm không nhắc cắt độ dài; p tiếng Anh thiếu nhãn khám phá và số đếm", acceptance: "các thay thế ở C10 đã áp"}
  - {id: 11, severity: minor, where: "fulltext_fmc.md §IV đoạn 3 (dòng 127)", what: "trích dẫn câu nhắc không đúng nguyên văn; hạn chế '7B–8B' gộp thí điểm và nghiên cứu chính", acceptance: "các thay thế ở C11 đã áp"}
  - {id: 12, severity: minor, where: "fulltext_fmc.md trước TÀI LIỆU THAM KHẢO", what: "thiếu dòng về mã nguồn và bản đăng ký (poster có)", acceptance: "có dòng GitHub + osf.io/jcwkd"}
  - {id: 13, severity: minor, where: "manuscript/fmc/poster_fmc.md (TLTK, dòng 15–16, 45, 47, 58–62)", what: "đánh số tài liệu tham khảo không theo thứ tự trích dẫn ([5] xuất hiện trước)", acceptance: "[1] là Bui; thứ tự 1→5 theo lần trích đầu"}
  - {id: 14, severity: minor, where: "poster_fmc.md dòng 25, 27, 31, 37, 54", what: "câu nhắc A1 trong ngoặc kép không đúng nguyên văn; 'nguồn đã ghi 7' gây hiểu sai; 'mù', 'mẫu' mơ hồ; tỉ/tỷ", acceptance: "các thay thế ở C14 đã áp"}
  - {id: 15, severity: minor, where: "fulltext_fmc.md §2.3, Bảng 1, §3.1, Công bố AI", what: "lỗi diễn đạt ('lượng tử bốn bit', 'lỗi thật', 'kiểm thay người kiểm'); tên Bảng 1", acceptance: "các thay thế ở C15 đã áp; PDF vẫn 5 trang"}
```

# Phản biện gói FMC 2026 (P5): toàn văn + E-poster. Người đọc: rev-editor (AI, không phải người)

Tôi đã đối chiếu từng mục với các mẫu trong `a_mau_hoi_nghi/` (đọc bằng python-docx/python-pptx), với DOCX/PDF/PPTX đã dựng và với `results/numbers.json` (cả 125 placeholder của toàn văn, 30 của poster). Tôi không đọc báo cáo của thành viên khác.

## A. Tuân thủ quy định FMC

**Toàn văn** (mẫu: "Không quá 5 trang A4… Lề trên, dưới 2 cm, trái 2,5 cm, phải 2 cm… tiêu đề cỡ 13, nội dung cỡ 12, giãn dòng 1,15… bảng và tài liệu tham khảo cỡ 11. Tối đa 4 bảng và hình… 10–15, kiểu Vancouver, đánh số theo thứ tự trích dẫn"):
- Số trang là 5/5, nhưng **chỉ còn khoảng 3 dòng trống ở trang 5**. Mọi sửa đổi phải gần như không làm dài thêm (xem D).
- Khổ A4, lề 2,5/2/2/2 cm, Times New Roman, tiêu đề 13, thân 12, giãn 1,15, căn đều; bảng và TLTK cỡ 11: **đạt**.
- Có 2 bảng và 1 hình. Tên bảng đặt trên, tên hình đặt dưới: **đạt**.
- 11 TLTK theo Vancouver, đánh số đúng thứ tự trích dẫn: **đạt**.
- Tóm tắt có 237 từ tiếng Việt và 241 từ tiếng Anh, tôi đếm không tính tên mục. Cả 12/12 mục **trùng nguyên văn** `abstract_fmc_final.md`. Có 5 từ khóa, chữ thường, cách nhau bằng dấu ";": **đạt**.
- Bàn luận viết thành đoạn liền, không có mục con. Có ghi chú cuối về việc chưa đăng: **đạt**.
- Hạn nộp toàn văn là 17h ngày 10/11/2026 và đã qua. `email_fulltext.txt` là thư xin nộp muộn, nên việc BTC có nhận hay không nằm ngoài nội dung bài.

**Poster** (slide 3 của mẫu):
- Khổ A0 84,1×118,9 cm, chữ Calibri không chân, giãn dòng 1,25: **đạt**.
- Tên đề tài in hoa 60 pt. Đề mục 44 pt, thân 30 pt, chú thích 18 pt, TLTK 24 pt: **đạt**.
- Có đủ các phần. TLTK có 5 mục, đúng mức tối đa 5: **đạt**.
- **Vi phạm 1 (header):** quy định yêu cầu "Logo đơn vị đang công tác", nhưng khung góc phải trên còn trống. `build_fmc_poster.py` (dòng 926) cảnh báo thiếu `manuscript/fmc/assets/logo_tdtu.png`.
- **Vi phạm 2 (footer):** quy định yêu cầu "email, số điện thoại, cơ quan công tác và địa chỉ". Footer chỉ có email và tên trường. `configs/project.yaml` không có `phone`/`address`, dù script đã hỗ trợ hai trường này (dòng 750–754).
- Mẫu ghi "Không trình bày quá nhiều văn bản". Poster khá dày chữ nhưng không vi phạm.

## B. Lỗi và chỗ không nhất quán

**Số liệu.** Không thấy lệch số nào giữa toàn văn, poster, tóm tắt và registry. Mỗi dòng của Bảng 2 cộng đủ 20. Hình 2 của poster khớp Bảng 2, kể cả mồi ở A0-EN là 1. Bảng 1 khớp các khóa `frozen.*`, `qc.*`, `gv.*`, `gv1.*`, `design.*`; số 78.360 cũng khớp `results/run_plan.json` (26.120 × 3). Các lỗi về **nghĩa** cần sửa:
1. Bàn luận viết "3 mô hình và 524 nhóm xung đột sẽ kiểm định điều này". Nhưng 524 (`qc.n_families`) là số nhóm của 699 mẩu đủ điều kiện. Tập H1 chỉ gồm 242 mẩu thuộc 191 nhóm (`h1.n_atoms`, `h1.n_families`). Ngoài ra, H1 kiểm định "trùng nước ngoài > trùng mồi", chứ không kiểm định nguyên nhân sai.
2. Nhãn 6 ở §2.4 và §3.1 là "không nêu được giá trị". Trong khi đó tóm tắt ghi "bộ chấm không đọc được", Bảng 2 ghi "Không đọc được", poster ghi "bộ chấm không trích được giá trị". Số 53 so với 17 (`pilot.rule_label6_n` / `pilot.adj_label6_n`) cho thấy phần lớn nhãn 6 là do bộ chấm lỗi.
3. §2.3 viết "phân tích 61 mẩu… tổng 482 câu trả lời". Thực tế 482 là của 65 mẩu: `pilot_grades.parquet` có 65 atom_id, gồm 390 câu ngắn (65×6) và 92 câu trắc nghiệm.
4. Bảng 1 ghi "230 câu trắc nghiệm (hai thứ tự)". Thực tế mỗi ngôn ngữ có 460 câu, vì 2×(1.409+460)+1.300 = 5.038.
5. §2.2 nói mồi "tạo theo quy tắc định trước". Nhưng trong `data/interim/pilot_atoms.jsonl` có 7/23 mồi là `agent_proposed`; trong tập H1, 35,1% mồi do tác nhân đề xuất (`decoy.h1_agent_pct`). Phần Công bố AI của chính bài cũng ghi Claude "đề xuất… mồi", nên hai chỗ mâu thuẫn nhau.
6. Câu nhắc A1 trong ngoặc kép ở poster ("theo hướng dẫn hiện hành của BYT") và ở Bàn luận ("theo hướng dẫn của Bộ Y tế") không đúng nguyên văn câu thật: "Theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam".

**Thuật ngữ.** "BYT/Bộ Y tế" và "KTC" được định nghĩa và dùng nhất quán. "Mẩu" trong toàn văn và "khuyến cáo" trong tóm tắt/poster chấp nhận được, vì §2.2 đã định nghĩa. Chưa thống nhất "tỷ lệ" (toàn văn) với "tỉ lệ" (poster), và "không khớp nguồn đã ghi nhận" với "…đã ghi" (poster). Mô hình Vistral không có trích dẫn, nhưng nên giữ nguyên vì `nguyen2023vistral` đang ở trạng thái `needs_human_check`.

**Diễn đạt.**
- "lượng tử bốn bit" nên là "lượng tử hóa", vì "lượng tử" là quantum.
- Các cụm "lỗi thật", "kiểm thay người kiểm", "khi hai phương án cùng hiện" vụng.
- Câu Zhou thiếu tân ngữ: "quy một phần đáng kể [số câu sai] cho…".
- "ngày càng dùng" là khẳng định xu hướng, trong khi trích dẫn [1] là nghiên cứu cắt ngang.
- Theo `references.yaml`, câu về Wang & Suresh chỉ đúng khi mô hình buộc phải chọn một đáp án.

**Chú thích hình/bảng.** Bảng 1 ghi "chưa có kết quả" nhưng có số kiểm chất lượng, nên ghi rõ "chưa có kết quả chính". Tiêu đề tiếng Anh viết hoa thành "LLMS", chấp nhận được. Poster đánh số TLTK không theo thứ tự trích dẫn: [5] xuất hiện đầu tiên.

**Định vị.** Bài trích Wang & Suresh, Bazerbachi và CPGBench đúng chỗ. TempoMed (`guan2026temporal`, đã ok) là tùy chọn, không cần thêm vì gần hết chỗ.

## C. Cải tiến ưu tiên (thay thế chính xác trong file nguồn; số là placeholder)

**C1 (bắt buộc)**, `fulltext_fmc.md` dòng 123.
- Cũ: `gợi ý rằng với một mô hình mở nhỏ, sai lệch chủ yếu do không biết giá trị hơn là do mặc định theo chuẩn nước ngoài như các nghiên cứu trước ghi nhận [@wang2026jurisdictional; @bazerbachi2026cultural]; nghiên cứu chính với {{frozen.n_models}} mô hình và {{qc.n_families}} nhóm xung đột sẽ kiểm định điều này.`
- Mới: `gợi ý rằng với một mô hình mở nhỏ, nhiều câu sai có thể do mô hình không nắm được giá trị, theo một nguồn chưa được ghi nhận hoặc do lỗi bộ chấm, hơn là do mặc định theo chuẩn nước ngoài như các nghiên cứu [@wang2026jurisdictional; @bazerbachi2026cultural] đã mô tả; nghiên cứu chính sẽ kiểm định H1 (trùng nước ngoài nhiều hơn trùng mồi) gộp {{frozen.n_models}} mô hình mở trên {{h1.n_atoms}} mẩu xung đột có mồi thuộc {{h1.n_families}} nhóm.`
- Hiển thị: "…gộp 3 mô hình mở trên 242 mẩu xung đột có mồi thuộc 191 nhóm."
- Lý do: xem B1. Bộ chấm sai 15,9% câu ở mẩu xung đột (§3.1), nên lỗi bộ chấm cũng là một cách giải thích. Câu "như các nghiên cứu trước ghi nhận" hiện có thể hiểu nhầm thành [2, 3] đã ghi nhận việc "không biết giá trị".
- Bản tối thiểu nếu thiếu chỗ: chỉ thay phần sau dấu ";" bằng `nghiên cứu chính sẽ kiểm định H1 gộp {{frozen.n_models}} mô hình mở trên {{h1.n_atoms}} mẩu xung đột có mồi ({{h1.n_families}} nhóm).`

**C2 (bắt buộc)**, Bảng 1.
- Dòng 99: `H1 (A1, tiếng Việt, mẩu xung đột có mồi): tỷ lệ trùng nước ngoài lớn hơn trùng mồi; KTC theo cụm nhóm,` → `H1 (A1, tiếng Việt, gộp {{frozen.n_models}} mô hình; {{h1.n_atoms}} mẩu xung đột có mồi, {{h1.n_families}} nhóm): tỷ lệ trùng nước ngoài lớn hơn trùng mồi; KTC theo cụm là nhóm xung đột,`
- Dòng 97: `câu trắc nghiệm (hai thứ tự)` → `câu trắc nghiệm × hai thứ tự phương án`.
- Dòng 100: `Trích xuất (` → `Độ chính xác trích xuất (`; `Bộ chấm, câu giữ riêng ngoài thí điểm: bản {{=1.3.3}} {{gv1.acc}}` → `Độ chính xác bộ chấm (câu giữ riêng, ngoài thí điểm): bản {{=1.3.3}} ({{gv1.n}} câu) {{gv1.acc}}`.
- Ô "Quy tắc mã 1.3.4" vẫn đúng, giữ nguyên.

**C3 (bắt buộc, không làm dài thêm)**
- Dòng 85: `không nêu được giá trị.` → `không trích được giá trị.`
- Dòng 105: `gán nhãn không nêu được giá trị cho` → `gán nhãn không trích được giá trị cho`.

**C4 (bắt buộc)**, dòng 125.
- `Kèm đúng đoạn hướng dẫn làm tăng số câu đúng, phù hợp` → `Khi kèm đúng đoạn hướng dẫn, số câu đúng cao hơn (khám phá), phù hợp`
- `nên mọi mẩu xung đột được kiểm ngữ cảnh.` → `nên mọi mẩu xung đột của nghiên cứu chính được AI kiểm ngữ cảnh.`
- Sau `thay vì tiếp tục sửa bộ chấm cho đến khi đạt.` thêm: `Độ chính xác trích xuất cũng chưa đạt ngưỡng (DR1) và được nêu là hạn chế.`
- Lý do: ở tiếng Việt p = 0,15. `qc.extraction2_lo` = 0,867 < 0,90 có trong Bảng 1 và poster nhưng Bàn luận không nhắc. `configs/dr1_decision.yaml` ghi đây là hạn chế.

**C5 (bắt buộc)**, dòng 131: `khả thi trên hướng dẫn BYT.` → `khả thi về kỹ thuật trên hướng dẫn BYT, nhưng khâu trích xuất và bộ chấm chưa đạt ngưỡng chất lượng đã đăng ký.`

**C6**, dòng 123: `còn giá trị mồi cho biết mức trùng ngẫu nhiên.` → `còn giá trị mồi dùng để ước lượng mức trùng ngẫu nhiên, dù ở thí điểm chỉ {{pilot.decoy_plausible}}/{{pilot.decoy_rated}} mồi được đánh giá là hợp lý.`

**C7**, dòng 79: `giá trị giả tạo theo quy tắc định trước, cùng loại và đơn vị,` → `giá trị giả cùng loại và đơn vị, do quy tắc định trước tạo ra hoặc do tác nhân AI đề xuất,`

**C8 (bắt buộc, việc của người dùng)**, poster.
- Đặt logo chính thức của ĐH Tôn Đức Thắng vào `manuscript/fmc/assets/logo_tdtu.png`; nếu không lấy được logo thì bỏ khung trống.
- Thêm `phone`, `address` của tác giả liên hệ vào `configs/project.yaml`.
- Sau đó dựng lại bằng `scripts/build_fmc_poster.py`.

**C9**, dòng 67/69.
- `ngày càng dùng công cụ` → `đã dùng công cụ`
- `Khi câu hỏi không nêu quốc gia, LLM thường` → `Khi câu hỏi không nêu quốc gia và mô hình phải chọn một đáp án, LLM thường`
- `và đưa kèm hướng dẫn khôi phục` → `và việc đưa kèm văn bản hướng dẫn khôi phục`
- `quy một phần đáng kể cho khác biệt` → `quy một phần đáng kể số câu sai cho khác biệt`

**C10**
- Dòng 82: `tổng {{pilot.grader_n}} câu trả lời.` → `tổng {{pilot.grader_n}} câu trả lời cho cả {{pilot.n_atoms}} mẩu.`
- Dòng 108: `ở câu trắc nghiệm, khi hai phương án cùng hiện, mô hình chọn nước ngoài {{pilot.mcq_a1_vi_foreign}} lần và mồi {{pilot.mcq_a1_vi_decoy}} lần trong {{pilot.mcq_a1_vi_n}} câu trả lời.` → `ở {{pilot.mcq_a1_vi_n}} câu trắc nghiệm của các mẩu có mồi, mô hình chọn phương án nước ngoài {{pilot.mcq_a1_vi_foreign}} lần và phương án mồi {{pilot.mcq_a1_vi_decoy}} lần (nhiều câu trắc nghiệm chạm giới hạn độ dài, mục 3.1).`
- `(McNemar p = {{pilot.a1a3_vi_conflict_p}}; tiếng Anh p = {{pilot.a1a3_en_conflict_p}})` → `(McNemar, khám phá: p = {{pilot.a1a3_vi_conflict_p}}; tiếng Anh từ {{pilot.a1_en_conflict_correct}} lên {{pilot.a3_en_conflict_correct}}/{{pilot.a3_en_conflict_n}}, p = {{pilot.a1a3_en_conflict_p}})`

**C11**, dòng 127.
- `Với người học, thêm cụm “theo hướng dẫn của Bộ Y tế” vào câu hỏi không bảo đảm nhận được giá trị của BYT;` → `Với người học, yêu cầu LLM trả lời theo hướng dẫn của Bộ Y tế không bảo đảm nhận được giá trị của BYT, ít nhất với mô hình trong thí điểm;`
- `kết quả chỉ mô tả mô hình mở 7B–8B;` → `thí điểm chỉ có một mô hình 8B và kiểm định chính chỉ gồm mô hình mở 7B–8B, chưa suy rộng được cho mô hình thương mại lớn;`
- Tùy chọn, chỉ khi HG4.11/HG4.17 đã xong: nêu nhánh khám phá Claude (D61, Addendum 4 §6) trong hàng "Mô hình" của Bảng 1.

**C12**, sau đoạn Công bố AI thêm: `**Dữ liệu và mã nguồn:** github.com/bminhnemhoi/HoiNghiFMC2026_PhanChauTrinhUni; đăng ký trước: osf.io/jcwkd.`

**C13**, `poster_fmc.md`, sửa thứ tự TLTK.
- Thứ tự mới: `bui2026kap, wang2026jurisdictional, bazerbachi2026cultural, vladika2025factsfade, wu2025driftmedqa`.
- Dòng 15: `[5]` → `[1]`.
- Dòng 16 và 45: `[1, 2]` → `[2, 3]`.
- Dòng 16 và 47: `[3, 4]` → `[4, 5]`.

**C14**, poster.
- Dòng 25: `**A1** nêu “theo hướng dẫn hiện hành của BYT”;` → `**A1** nêu rõ theo hướng dẫn hiện hành của BYT;`
- Dòng 37: `trùng nước ngoài {{pilot.a1_vi_conflict_foreign}}; không khớp nguồn đã ghi {{pilot.a1_vi_conflict_unattributed}}; bộ chấm không trích được giá trị {{pilot.a1_vi_conflict_abstain}}.` → `trùng nước ngoài: {{pilot.a1_vi_conflict_foreign}}; không khớp nguồn nào đã ghi nhận: {{pilot.a1_vi_conflict_unattributed}}; bộ chấm không trích được giá trị: {{pilot.a1_vi_conflict_abstain}}.` Lý do: "nguồn đã ghi 7" dễ đọc thành "nguồn ghi 7".
- Dòng 27: `hai lượt mù` → `hai lượt độc lập`.
- Dòng 54: `cần bác sĩ duyệt mẫu` → `cần bác sĩ duyệt các khuyến cáo đã trích`.
- Dòng 31: `tỉ lệ` → `tỷ lệ`.

**C15**
- `lượng tử bốn bit` (dòng 82, 98) → `lượng tử hóa bốn bit`.
- `lỗi thật` → `lỗi thực sự`.
- `kiểm thay người kiểm và soạn bản thảo` → `thay người thực hiện các bước kiểm, và soạn bản thảo`.
- Tên Bảng 1: `(chưa chạy, chưa có kết quả)` → `(chưa chạy mô hình, chưa có kết quả chính)`.

## D. Kết luận

**Nộp được sau khi sửa C1–C5 và C8.** C8 là việc của người dùng: logo, số điện thoại và địa chỉ. Các mục C6–C15 là bổ sung nên làm.

Sau khi sửa: dựng lại toàn văn và poster, chạy `make verify`, rồi kiểm PDF **vẫn 5 trang**. Các mục C1–C7 thêm khoảng 60 từ, trong khi trang 5 chỉ còn khoảng 3 dòng. Nếu PDF thành 6 trang, xử lý theo thứ tự: dùng bản tối thiểu của C1, bỏ C12 (đường dẫn đã có trên poster) và C10c, rồi thu Hình 1 nhỏ khoảng 10%.

Không có lỗi chết người, không có số nào lệch registry, và tóm tắt đã nộp giữ nguyên văn. Còn một điểm cần lưu ý: bài viết "đã đăng ký và đóng băng", nhưng Addendum 2–4 chưa được đăng lên OSF (HG4.14). Nên đăng trước ngày 12/12, ngày hội nghị.
