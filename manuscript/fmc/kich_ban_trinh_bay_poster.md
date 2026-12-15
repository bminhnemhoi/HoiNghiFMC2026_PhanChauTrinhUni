<!-- Kịch bản trình bày E-Poster FMC 2026, mã P5, đi lần lượt từng ô của poster đã nộp (manuscript/build/fmc/NOP_FMC_FINAL/4. PPT - E-Poster/P5_Ngo Binh Minh_Poster.pptx; nguồn chữ manuscript/fmc/poster_fmc.md). Người đọc: thành viên nhóm thay mặt tác giả trình bày; người nghe: đại biểu hội nghị, kể cả người không học y hay CNTT. -->
<!-- Mọi con số là khóa registry (results/numbers.json), cùng nguồn với poster; hai số ngoài poster (mẩu đối chứng, McNemar chuyển sai/đúng) có trong toàn văn FMC đã nộp hoặc trong registry thí điểm. Ví dụ BMI: mẩu thí điểm P-controls-09 (QĐ 5481/QĐ-BYT năm 2020, trích nguyên văn), khóa example.* do scripts/analysis/fmc_talk_keys.py ghi. -->

# Kịch bản trình bày E-Poster P5 — Hội nghị FMC 2026

**Đề tài:** Chuẩn điều trị của ai? Sai lệch của LLM theo chuẩn nước ngoài và phiên bản cũ so với hướng dẫn chuyên môn của Bộ Y tế Việt Nam

**Tác giả:** Ngô Bình Minh (tác giả chính, Khoa Công nghệ thông tin, Trường Đại học Tôn Đức Thắng), Ngô Bình Thống (Khoa Y), Trần Đoàn Mai Hương (Khoa Răng Hàm Mặt), Trường Đại học Phan Châu Trinh.

**Phiên trình bày** (theo thư xác nhận gửi Ban tổ chức): Phiên Poster, bảng điện tử số một, lượt một, từ mười hai giờ đến mười hai giờ ba mươi lăm, ngày mười hai tháng mười hai năm 2026, khách sạn Shilla Monogram Quangnam Danang.

**Người trình bày:** *[họ tên]*, thay mặt nhóm tác giả.

## Cách dùng tài liệu này

| Phần | Nội dung | Khi nào dùng |
|---|---|---|
| A | Hiểu dự án và "bản đồ" poster | Đọc kỹ ở nhà, không đọc to |
| B | Kịch bản chi tiết, đi lần lượt từng ô poster (khoảng mười phút; có cách rút còn khoảng bảy phút) | Khi được trình bày đầy đủ hoặc khi người nghe muốn nghe kỹ |
| C | Bản ngắn, khoảng hai đến ba phút | Khi chủ tọa giới hạn thời gian |
| D | Bản một phút | Khi khách chỉ ghé qua |
| E | Hỏi – đáp chuẩn bị sẵn | Sau phần trình bày |
| F | Những câu không được nói | Đọc kỹ ở nhà |
| G | Thẻ số liệu và bảng đọc Hình 2 từng dòng | In riêng, cầm khi trình bày |
| H | Danh sách kiểm tra trước giờ trình bày | Sáng ngày trình bày |

Chữ *in nghiêng trong ngoặc vuông* là chỉ dẫn hành động, không đọc thành tiếng. Đoạn có dấu ">" là lời nói.

---

## Phần A. Hiểu dự án trước khi nói

### A.1. Dự án trong một câu

Chúng em kiểm tra xem khi hỏi một trợ lý AI về liều thuốc, ngưỡng chẩn đoán, lịch điều trị, câu trả lời có đúng với **hướng dẫn hiện hành của Bộ Y tế Việt Nam** không; và nếu sai, thì sai **theo nguồn nào**: chuẩn của nước ngoài, một bản hướng dẫn cũ của Bộ Y tế đã bị thay thế, hay không khớp nguồn nào cả.

**Hình ảnh dễ nhớ:** hỏi đường một người đã đọc bản đồ của rất nhiều nước, kể cả bản đồ cũ. Họ trả lời rất tự tin, nhưng có thể đang chỉ theo bản đồ nước khác hoặc bản đồ đã lỗi thời. Nghiên cứu đo xem AI "chỉ sai đường" bao nhiêu, và lấy từ "bản đồ" nào.

### A.2. Ví dụ thật trong dữ liệu

Hướng dẫn đái tháo đường của Bộ Y tế (Quyết định 5481/QĐ-BYT năm 2020, trang {{example.bmi_page}}) chỉ định xét nghiệm tầm soát đái tháo đường cho người trưởng thành thừa cân hoặc béo phì với **BMI từ {{example.bmi_vn}}** trở lên. Định nghĩa thừa cân toàn cầu của WHO cho người lớn là **BMI từ {{example.bmi_who}}** trở lên. Nếu AI trả lời theo con số toàn cầu, câu trả lời nghe hợp lý nhưng **khác** hướng dẫn Việt Nam. Đây là loại khác biệt mà nghiên cứu đo.

*Lưu ý:* đây là ví dụ minh họa **loại khuyến cáo được hỏi**, không phải một câu trả lời của mô hình. Không nói "mô hình đã trả lời sai câu này".

### A.3. "Bản đồ" poster và đường đi của tay chỉ

Poster có hai cột. Trình bày theo thứ tự sau, tay chỉ đi theo đúng thứ tự này:

1. **Đầu poster:** tiêu đề, tác giả, đơn vị, logo.
2. **Cột trái, ô trên:** Đặt vấn đề và mục tiêu nghiên cứu.
3. **Cột trái, ô giữa:** Đối tượng và phương pháp nghiên cứu, gồm Hình 1 (sơ đồ sáu ô) và năm gạch đầu dòng bên dưới.
4. **Cột trái, ô dưới:** Kết quả, là Hình 2 (biểu đồ thanh ngang, hai phần a và b).
5. **Cột phải, ô trên:** Kết quả (tiếp), năm gạch đầu dòng số liệu.
6. **Cột phải:** Bàn luận, rồi Kết luận và kiến nghị.
7. **Cột phải, cuối:** Tài liệu tham khảo, khung liên hệ, mã nguồn, đăng ký trước, công bố dùng AI.

### A.4. Từ khóa giải thích bằng lời thường

| Từ trên poster | Nói cho người nghe hiểu |
|---|---|
| LLM (mô hình ngôn ngữ lớn) | Loại AI trò chuyện như ChatGPT; nó tạo câu trả lời bằng cách đoán chữ tiếp theo dựa trên những gì đã đọc. |
| Hướng dẫn BYT hiện hành | Văn bản hướng dẫn chẩn đoán và điều trị Bộ Y tế đang áp dụng, là căn cứ chuyên môn chính thức ở Việt Nam. |
| Khuyến cáo | Một con số cụ thể trong hướng dẫn: liều thuốc, ngưỡng chẩn đoán, lựa chọn thuốc, lịch dùng thuốc. Nhóm chép nguyên văn kèm số trang. |
| Chọn chủ đích | Không chọn ngẫu nhiên, mà chọn có mục đích để có đủ ba nhóm khuyến cáo cần so sánh. |
| Khuyến cáo xung đột | Con số của Việt Nam khác con số của ít nhất một chuẩn nước ngoài có tên (WHO, Mỹ, châu Âu…). |
| Khác bản BYT cũ | Bộ Y tế đã từng ban hành bản hướng dẫn trước với con số khác; bản đó đã bị văn bản mới thay thế. |
| Đối chứng | Khuyến cáo mà Việt Nam và nước ngoài dùng cùng con số; dùng để so sánh. |
| Mồi | Một con số giả, hợp lý, nhóm tự đặt trước, không có trong tài liệu nào. Dùng để biết việc trùng chuẩn nước ngoài có phải chỉ là đoán trúng. |
| A0, A1, A3 | Ba cách hỏi. A0: hỏi bình thường, không nói quốc gia. A1: dặn rõ "theo hướng dẫn hiện hành của Bộ Y tế Việt Nam". A3: dặn như A1 và đưa kèm đúng đoạn văn bản hướng dẫn. |
| A2 (chỉ có trong Hình 1) | Cách hỏi mà hệ thống tự tìm đoạn hướng dẫn liên quan rồi đưa kèm. Chỉ dùng trong nghiên cứu chính, không có trong thí điểm. |
| Chấm theo quy tắc | Máy so con số trong câu trả lời với các con số đã ghi, theo quy tắc viết trước; không nhờ AI khác chấm. |
| Truy nguồn | Xếp mỗi câu trả lời vào một nhóm: đúng theo Bộ Y tế, trùng nước ngoài, trùng bản cũ, không khớp nguồn nào, hoặc bộ chấm không trích được giá trị. |
| Bộ chấm không trích được giá trị | Câu trả lời không nêu một con số rõ ràng để so, ví dụ trả lời vòng vo hoặc bị cắt ngang. |
| KTC {{pilot.ci_level}} Clopper–Pearson | Khoảng tin cậy: vì mẫu nhỏ, tỷ lệ thật có thể nằm trong khoảng này. Clopper–Pearson là cách tính chính xác, phù hợp khi mẫu nhỏ. |
| McNemar chính xác | Kiểm định so sánh hai cách hỏi trên cùng các khuyến cáo: đếm bao nhiêu khuyến cáo chuyển từ sai sang đúng và bao nhiêu chuyển từ đúng sang sai. |
| Khám phá | Phân tích không đặt giả thuyết từ trước, chỉ để gợi ý, chưa phải kết luận chính. |
| Kho đóng băng | Bộ văn bản được cố định tại một ngày, để mọi câu hỏi so với cùng một bộ văn bản. |
| Đăng ký trước (OSF) | Công bố trước câu hỏi, giả thuyết và cách phân tích trên trang OSF, trước khi có kết quả, để không ai có thể "chỉnh" phân tích cho đẹp. |
| Thí điểm và nghiên cứu chính | Thí điểm là chạy thử nhỏ để kiểm tra phương pháp; kết quả trên poster là của thí điểm. Nghiên cứu chính lớn hơn, đã đăng ký trước, chưa có kết quả. |

---

## Phần B. Kịch bản chi tiết theo từng ô poster (khoảng mười phút)

*Nếu bảng điện tử cho phép phóng to, phóng to từng ô khi nói tới ô đó, rồi thu nhỏ lại cả poster trước khi chuyển ô.*

*Nếu chỉ có khoảng bảy phút: bỏ B.3 (Hình 1 đã nêu đủ cách làm; câu "chưa có người duyệt" vẫn có ở B.6), bỏ B.8, và ở B.4 chỉ đọc phần (a). Nếu ít hơn năm phút: dùng Phần C.*

### B.0. Mở đầu — đầu poster (khoảng bốn mươi giây)

*[Đứng lệch sang một bên màn hình để không che poster. Nhìn người nghe, tay chỉ vào tiêu đề.]*

> Kính thưa quý chủ tọa, kính thưa quý thầy cô và quý đại biểu. Em là *[họ tên]*, xin thay mặt nhóm tác giả trình bày đề tài poster P5: **"Chuẩn điều trị của ai? Sai lệch của mô hình ngôn ngữ lớn theo chuẩn nước ngoài và phiên bản cũ so với hướng dẫn chuyên môn của Bộ Y tế Việt Nam."**
>
> *[Chỉ vào dòng tác giả.]* Nhóm gồm ba sinh viên: sinh viên Ngô Bình Minh, Khoa Công nghệ thông tin, Trường Đại học Tôn Đức Thắng, là tác giả chính; và hai sinh viên Khoa Y và Khoa Răng Hàm Mặt, Trường Đại học Phan Châu Trinh.
>
> Phần trình bày của em đi theo bốn bước: vấn đề, cách làm, kết quả, và ý nghĩa.

*[Nếu người trình bày là một trong hai đồng tác giả, đổi câu giới thiệu thành: "Em là [họ tên], sinh viên Khoa [Y / Răng Hàm Mặt], đồng tác giả của nghiên cứu".]*

### B.1. Đặt vấn đề và mục tiêu (khoảng một phút mười lăm giây)

*[Chỉ vào ô "Đặt vấn đề và mục tiêu nghiên cứu", cột trái, trên cùng.]*

> Ý đầu tiên: sinh viên y khoa Việt Nam đã dùng AI trong học tập; điều này đã được một khảo sát trên sinh viên y khoa Việt Nam ghi nhận, là tài liệu số một của poster.
>
> Ý thứ hai: các nghiên cứu đã công bố cho thấy mô hình ngôn ngữ lớn có thể trả lời theo chuẩn của nước khác, và có thể nhớ cả kiến thức y khoa đã cũ, thay vì theo hướng dẫn hiện hành của Bộ Y tế.
>
> Xin lấy một ví dụ có thật trong dữ liệu của nhóm. Hướng dẫn đái tháo đường của Bộ Y tế chỉ định tầm soát đái tháo đường cho người trưởng thành có BMI từ **{{example.bmi_vn}}** trở lên; trong khi định nghĩa thừa cân toàn cầu của WHO là BMI từ **{{example.bmi_who}}**. Một AI trả lời theo con số toàn cầu nghe rất hợp lý, nhưng khác hướng dẫn Việt Nam.
>
> Theo những gì nhóm tìm được, chưa có báo cáo nào đo **mức độ** và **nguồn gốc** của những sai lệch như vậy so với hướng dẫn Bộ Y tế.
>
> Vì vậy, **mục tiêu** của nghiên cứu thí điểm là thử một phương pháp: đo mức sai lệch của mô hình so với hướng dẫn Bộ Y tế hiện hành, và **truy nguồn từng câu sai**: sai theo chuẩn nước ngoài có tên, theo bản Bộ Y tế cũ, hay không khớp nguồn nào đã ghi nhận.

### B.2. Phương pháp — Hình 1, quy trình sáu bước (khoảng hai phút)

*[Chỉ vào Hình 1. Hàng trên đi từ trái sang phải; mũi tên đi xuống ô "Hỏi mô hình"; hàng dưới đi từ phải sang trái.]*

> Hình 1 là quy trình đo, gồm sáu bước. Các con số trong hình là của **nghiên cứu chính**, đã đăng ký trước và chưa có kết quả; thí điểm trên poster làm theo đúng quy trình này ở quy mô nhỏ.
>
> *[Ô thứ nhất.]* **Bước một, kho hướng dẫn:** nhóm thu thập văn bản hướng dẫn hiện hành của Bộ Y tế từ nguồn chính thức, rồi cố định kho vào ngày mười lăm tháng mười năm 2026, gọi là đóng băng. Kho chính có **{{design.frozen_n_guidelines}} văn bản**.
>
> *[Ô thứ hai.]* **Bước hai, khuyến cáo:** từ mỗi văn bản, chép ra từng khuyến cáo có con số cụ thể như liều, ngưỡng, thuốc, lịch dùng; chép **nguyên văn kèm số trang**, và máy kiểm tra đoạn chép khớp với văn bản. Kho chính có **{{qc.n_atoms}} khuyến cáo**.
>
> *[Ô thứ ba.]* **Bước ba, giá trị đối chiếu:** với mỗi khuyến cáo, ghi thêm con số tương ứng của chuẩn nước ngoài có tên như WHO, Mỹ, châu Âu; con số của bản Bộ Y tế cũ nếu có; và một con số mồi. Có **{{qc.n_conflict}} khuyến cáo xung đột**, tức là con số Việt Nam khác ít nhất một chuẩn nước ngoài.
>
> *[Mũi tên xuống, ô thứ tư.]* **Bước bốn, hỏi mô hình:** hỏi bằng tiếng Việt và tiếng Anh, theo các cách hỏi: A0 không nêu quốc gia; A1 nêu rõ theo Bộ Y tế; A2 hệ thống tự tìm đoạn hướng dẫn đưa kèm; A3 kèm đúng đoạn Bộ Y tế. Nghiên cứu chính dùng **{{frozen.n_models}} mô hình mở**: Qwen3-8B, Sailor2-8B và Vistral-7B.
>
> *[Ô thứ năm, hàng dưới bên phải.]* **Bước năm, chấm theo quy tắc:** máy so con số trong câu trả lời với mọi con số đã ghi, theo quy tắc viết trước; **không dùng AI để gán nhãn**.
>
> *[Ô thứ sáu, viền đỏ.]* **Bước sáu, truy nguồn sai lệch:** mỗi câu trả lời được xếp vào một trong năm nhóm, mỗi nhóm một màu: xanh dương là đúng theo Bộ Y tế; đỏ là trùng chuẩn nước ngoài; vàng là trùng bản Bộ Y tế cũ; xám đậm là không khớp nguồn nào đã ghi; xám nhạt là bộ chấm không trích được giá trị. Năm màu này dùng lại trong Hình 2.

### B.3. Phương pháp — năm gạch đầu dòng của thí điểm (khoảng một phút mười lăm giây)

*[Chỉ vào các gạch đầu dòng dưới Hình 1.]*

> **Thí điểm:** nhóm chọn chủ đích **{{pilot.n_atoms_analysed}} khuyến cáo** về liều, ngưỡng, thuốc và lịch, từ **{{pilot.n_guidelines_analysed}} văn bản** Bộ Y tế hiện hành, chép nguyên văn kèm số trang. Các khuyến cáo chia ba nhóm: **{{pilot.n_conflict_atoms}}** khuyến cáo xung đột, khác ít nhất một chuẩn nước ngoài có tên; **{{pilot.n_drift_atoms}}** khuyến cáo khác bản Bộ Y tế cũ; và **{{pilot.n_concordant_atoms}}** khuyến cáo giống chuẩn nước ngoài, làm đối chứng.
>
> **Mồi:** với **{{pilot.n_conflict_h1_atoms}}** khuyến cáo xung đột, nhóm đặt trước một con số giả, để ước lượng mức trùng do ngẫu nhiên.
>
> **Mô hình:** Qwen3-8B, một mô hình mở chạy trên máy tính cá nhân, được hỏi bằng tiếng Việt và tiếng Anh theo ba cách A0, A1 và A3.
>
> **Chấm:** theo quy tắc định trước, so con số trả lời với con số của Bộ Y tế, nước ngoài, bản cũ và mồi; không dùng AI gán nhãn. Khoảng tin cậy {{pilot.ci_level}} tính theo phương pháp Clopper–Pearson. So sánh A1 với A3 dùng kiểm định McNemar chính xác, và đây là phân tích khám phá.
>
> **Kiểm chất lượng:** việc kiểm tra lại đoạn trích và kết quả chấm **chỉ do AI thực hiện**: hai lượt kiểm độc lập, không thấy kết quả của nhau, và một lượt trọng tài khi hai lượt bất đồng. **Chưa có người duyệt.** Nhóm ghi rõ điều này ngay trên poster.

### B.4. Kết quả — cách đọc Hình 2 (khoảng một phút ba mươi giây)

*[Chỉ vào Hình 2, cột trái, dưới cùng. Chỉ vào chú giải màu trước.]*

> Hình 2 là kết quả truy nguồn của thí điểm. Mỗi thanh ngang là {{pilot.a1_vi_conflict_n}} câu trả lời, mỗi khuyến cáo một câu. Màu dùng như Hình 1: xanh dương là đúng theo Bộ Y tế; đỏ là trùng nước ngoài; vàng là trùng bản cũ; xám đậm là không khớp nguồn nào, phần gạch chéo trong đó là trùng mồi; xám nhạt là không trích được giá trị. Mỗi cách hỏi có hai thanh: VI là tiếng Việt, EN là tiếng Anh.
>
> *[Chỉ vào phần (a).]* Phần (a) là {{pilot.a1_vi_conflict_n}} khuyến cáo **xung đột với chuẩn nước ngoài**. Cột bên phải ghi tỷ lệ đúng và khoảng tin cậy. Xin quý vị nhìn phần màu xanh dương tăng dần từ trên xuống:
> khi hỏi bình thường, A0, tiếng Việt chỉ đúng **{{pilot.a0_vi_conflict_correct}}** câu, tiếng Anh **{{pilot.a0_en_conflict_correct}}** câu;
> khi dặn rõ theo Bộ Y tế, A1, tiếng Việt đúng **{{pilot.a1_vi_conflict_correct}}**, tiếng Anh **{{pilot.a1_en_conflict_correct}}**;
> khi kèm đúng đoạn văn bản, A3, cả hai ngôn ngữ đều đúng **{{pilot.a3_vi_conflict_correct}}** câu, tức {{pilot.a3_vi_conflict_correct_pct}}.
> Điểm đáng chú ý là phần **xám đậm**, không khớp nguồn nào, chiếm nhiều hơn hẳn phần **đỏ**, trùng nước ngoài.
>
> *[Chỉ vào phần (b).]* Phần (b) là {{pilot.a1_vi_drift_n}} khuyến cáo mà **bản Bộ Y tế cũ có con số khác**. Cột bên phải là số câu trả lời trùng con số cũ. Khi hỏi bình thường: tiếng Việt {{pilot.a0_vi_drift_stale}}, tiếng Anh {{pilot.a0_en_drift_stale}} câu trùng bản cũ. Khi chỉ dặn theo Bộ Y tế: {{pilot.a1_vi_drift_stale}} và {{pilot.a1_en_drift_stale}} câu, gần như không đổi. Chỉ khi kèm đúng văn bản mới còn {{pilot.a3_vi_drift_stale}} câu ở mỗi ngôn ngữ. Đây là số mô tả trên mẫu nhỏ.

### B.5. Kết quả (tiếp) — các số chính (khoảng một phút)

*[Chỉ vào ô "Kết quả (tiếp)", cột phải, trên cùng; chỉ từng gạch đầu dòng.]*

> Tóm lại năm số chính.
>
> **Một**, hỏi tiếng Việt và nêu rõ Bộ Y tế, trên {{pilot.a1_vi_conflict_n}} khuyến cáo xung đột, mô hình đúng **{{pilot.a1_vi_conflict_correct}}**, tức {{pilot.a1_vi_conflict_correct_pct}}. Vì mẫu nhỏ, khoảng tin cậy rộng, từ {{pilot.a1_vi_conflict_correct_ci}}. Trong {{pilot.a1_vi_conflict_n}} câu này: {{pilot.a1_vi_conflict_foreign}} câu trùng nước ngoài, **{{pilot.a1_vi_conflict_unattributed}} câu không khớp nguồn nào**, và {{pilot.a1_vi_conflict_abstain}} câu bộ chấm không trích được giá trị.
>
> **Hai**, nước ngoài so với mồi: trên {{pilot.n_conflict_h1_atoms}} khuyến cáo có mồi, {{pilot.a1_vi_h1_foreign}} câu trùng nước ngoài so với {{pilot.a1_vi_decoy}} câu trùng mồi. Số quá nhỏ để nói trùng nước ngoài là hơn mức ngẫu nhiên.
>
> **Ba**, bản Bộ Y tế cũ: {{pilot.a1_vi_drift_stale}} trên {{pilot.a1_vi_drift_n}} câu trả lời trùng đúng con số đã bị thay thế.
>
> **Bốn**, kèm đoạn hướng dẫn, A3: đúng {{pilot.a3_vi_conflict_correct}} trên {{pilot.a3_vi_conflict_n}}. So với A1, có {{pilot.a1a3_vi_conflict_improved}} khuyến cáo chuyển từ sai sang đúng và {{pilot.a1a3_vi_conflict_worsened}} khuyến cáo chuyển từ đúng sang sai; kiểm định McNemar cho p bằng {{pilot.a1a3_vi_conflict_p}}, chưa có ý nghĩa thống kê.
>
> **Năm**, tiếng Anh: A1 đúng {{pilot.a1_en_conflict_correct}}, A3 đúng {{pilot.a3_en_conflict_correct}} trên {{pilot.a3_en_conflict_n}}; McNemar p bằng {{pilot.a1a3_en_conflict_p}}. Cả hai so sánh này đều là phân tích khám phá.

### B.6. Bàn luận (khoảng một phút mười lăm giây)

*[Chỉ vào ô "Bàn luận".]*

> Từ các kết quả này, nhóm có bốn nhận định và một phần hạn chế.
>
> **Thứ nhất**, phần lớn câu sai không khớp nguồn nào đã ghi nhận. Nghĩa là sai lệch **không chỉ** do AI "mặc định theo chuẩn nước ngoài" như một số nghiên cứu trước đã nêu; có thể AI nhớ sai, hoặc theo một nguồn nhóm chưa ghi nhận.
>
> **Thứ hai**, trùng chuẩn nước ngoài ít, và chưa tách được khỏi mức trùng mồi; thí điểm quá nhỏ để kết luận về điểm này.
>
> **Thứ ba**, trùng bản Bộ Y tế cũ có xảy ra, phù hợp với các báo cáo về kiến thức y khoa lỗi thời trong mô hình ngôn ngữ lớn.
>
> **Thứ tư**, kèm đúng đoạn hướng dẫn thì đúng nhiều hơn, nhưng **vẫn còn sai**.
>
> **Hạn chế:** mẫu nhỏ, chọn chủ đích, chỉ một mô hình; việc kiểm tra lại chỉ do AI thực hiện, chưa có người duyệt; các tác giả là sinh viên, không phải bác sĩ. Ngoài ra, ở kho chính, nhóm đã tự đặt ngưỡng chất lượng từ trước, và hai chỉ số chưa đạt ngưỡng ở cận dưới khoảng tin cậy: độ chính xác trích khuyến cáo là {{qc.extraction2_lo}}, dưới ngưỡng {{=0,90}}; bộ chấm là {{gv.lo}}, dưới ngưỡng {{design.gv_lcl_min}}; tham chiếu để tính hai chỉ số này cũng do AI gán. Nhóm báo cáo thẳng các điểm này.

### B.7. Kết luận và kiến nghị (khoảng bốn mươi lăm giây)

*[Chỉ vào ô "Kết luận và kiến nghị". Nói chậm hơn, nhìn người nghe.]*

> **Kết luận:** trên mẫu thí điểm, Qwen3-8B thường trả lời khác hướng dẫn Bộ Y tế hiện hành, **kể cả khi được yêu cầu theo Bộ Y tế**; phần lớn câu sai không khớp nguồn đã ghi nhận; trùng chuẩn nước ngoài chưa rõ vượt mức ngẫu nhiên; và kèm đoạn hướng dẫn vẫn còn sai. Đây là kết quả sơ bộ.
>
> **Kiến nghị**, có ba điều:
> một, khi dùng AI, **đối chiếu liều và ngưỡng** với văn bản Bộ Y tế hiện hành, ghi rõ số hiệu và năm ban hành;
> hai, trong giáo dục y khoa, rèn cho sinh viên **thói quen hỏi lại nguồn**;
> ba, nghiên cứu chính, đã đăng ký trước với ba mô hình mở, cần **bác sĩ duyệt** các khuyến cáo đã trích trước khi dùng kết quả cho lâm sàng.

### B.8. Tài liệu, liên hệ và công bố dùng AI (khoảng bốn mươi lăm giây)

*[Chỉ vào ô "Tài liệu tham khảo", rồi khung liên hệ dưới cùng bên phải.]*

> Năm tài liệu tham khảo của poster gồm: một khảo sát về AI trong học tập của sinh viên y khoa Việt Nam; hai nghiên cứu về việc mô hình ngôn ngữ theo chuẩn của một quốc gia hay nền văn hóa nhất định; và hai nghiên cứu về kiến thức y khoa lỗi thời trong mô hình ngôn ngữ.
>
> Mã nguồn của nhóm có trên GitHub, và đăng ký trước có trên OSF, đường dẫn ở góc dưới poster. Nhóm cũng công bố rõ việc dùng AI: Claude của Anthropic hỗ trợ viết mã, trích khuyến cáo, đề xuất giá trị đối chiếu và mồi, soạn và dịch câu hỏi, kiểm tra lại thay các bước kiểm của người, và soạn poster; nhãn chấm do bộ chấm theo quy tắc gán; các tác giả chịu trách nhiệm toàn bộ nội dung.

### B.9. Kết thúc (khoảng ba mươi giây)

*[Lùi lại nửa bước, nhìn chủ tọa và người nghe.]*

> Thông điệp chính của nhóm em là: **con số liều và ngưỡng do AI đưa ra cần được đối chiếu với văn bản Bộ Y tế hiện hành.** Nghiên cứu chính với {{design.frozen_n_guidelines}} văn bản, {{qc.n_atoms}} khuyến cáo và {{frozen.n_models}} mô hình mở đã được đăng ký trước và đang được triển khai.
>
> Em xin chân thành cảm ơn quý chủ tọa, quý thầy cô và quý đại biểu đã lắng nghe. Em rất mong nhận được câu hỏi và góp ý.

---

## Phần C. Bản ngắn (khoảng hai đến ba phút)

*Dùng khi chủ tọa giới hạn thời gian. Đi theo cùng thứ tự ô, chỉ nói ý chính.*

> Kính thưa quý chủ tọa và quý đại biểu, em là *[họ tên]*, thay mặt nhóm tác giả trình bày poster P5: "Chuẩn điều trị của ai?"
>
> *[Đặt vấn đề.]* Sinh viên y khoa Việt Nam đã dùng AI trong học tập, nhưng các nghiên cứu cho thấy mô hình AI có thể trả lời theo chuẩn của nước khác hoặc theo kiến thức đã cũ. Ví dụ, hướng dẫn Bộ Y tế chỉ định tầm soát đái tháo đường cho người trưởng thành có BMI từ {{example.bmi_vn}}, trong khi WHO định nghĩa thừa cân toàn cầu từ {{example.bmi_who}}. Chưa có báo cáo nào đo mức độ và nguồn gốc các sai lệch này so với hướng dẫn Bộ Y tế.
>
> *[Hình 1.]* Nhóm chép nguyên văn các con số trong hướng dẫn Bộ Y tế, ghi thêm con số của chuẩn nước ngoài, của bản Bộ Y tế cũ và một con số giả làm mồi; hỏi mô hình theo nhiều cách bằng tiếng Việt và tiếng Anh; rồi máy chấm theo quy tắc viết sẵn và xếp mỗi câu trả lời vào đúng nguồn của nó. Thí điểm dùng mô hình mở Qwen3-8B với {{pilot.n_atoms_analysed}} khuyến cáo từ {{pilot.n_guidelines_analysed}} văn bản.
>
> *[Hình 2 và Kết quả (tiếp).]* Với {{pilot.a1_vi_conflict_n}} khuyến cáo khác chuẩn nước ngoài, dù đã dặn "theo hướng dẫn Bộ Y tế", mô hình chỉ đúng {{pilot.a1_vi_conflict_correct}} câu bằng tiếng Việt. Phần lớn câu sai không trùng chuẩn nước ngoài mà không khớp nguồn nào: {{pilot.a1_vi_conflict_unattributed}} câu, so với {{pilot.a1_vi_conflict_foreign}} câu trùng nước ngoài. {{pilot.a1_vi_drift_stale}} trên {{pilot.a1_vi_drift_n}} câu trả lời trùng bản hướng dẫn cũ. Kèm đúng đoạn văn bản thì đúng {{pilot.a3_vi_conflict_correct}} trên {{pilot.a3_vi_conflict_n}}, nhiều hơn nhưng vẫn còn sai.
>
> *[Bàn luận, Kết luận.]* Đây là thí điểm nhỏ, một mô hình, việc kiểm tra lại do AI thực hiện và chưa có bác sĩ duyệt. Thông điệp: con số AI đưa ra cần đối chiếu với văn bản Bộ Y tế hiện hành, và sinh viên cần thói quen hỏi lại nguồn. Nghiên cứu chính đã đăng ký trước và đang triển khai. Em xin cảm ơn.

---

## Phần D. Bản một phút

> Đề tài của nhóm em hỏi: khi hỏi AI về liều thuốc hay ngưỡng chẩn đoán, câu trả lời theo chuẩn của ai? Chúng em chép nguyên văn các con số trong hướng dẫn Bộ Y tế, ghi thêm con số của chuẩn nước ngoài, của bản cũ và một con số giả làm mồi, rồi hỏi một mô hình AI mở và chấm bằng máy. Ở thí điểm, dù đã dặn "theo hướng dẫn Bộ Y tế", mô hình chỉ đúng {{pilot.a1_vi_conflict_correct}} trên {{pilot.a1_vi_conflict_n}} khuyến cáo khác chuẩn nước ngoài; phần lớn câu sai không khớp nguồn nào; có câu theo bản hướng dẫn cũ; kèm văn bản thì đúng nhiều hơn nhưng vẫn còn sai. Thông điệp: con số AI đưa ra cần đối chiếu với văn bản Bộ Y tế hiện hành. Đây là thí điểm nhỏ, chưa có bác sĩ duyệt; nghiên cứu chính đã đăng ký trước và đang triển khai.

---

## Phần E. Hỏi – đáp chuẩn bị sẵn

*Nguyên tắc: cảm ơn câu hỏi; trả lời ngắn, đúng những gì có trên poster; không đoán. Không biết thì nói: "Câu hỏi này em xin ghi lại để tác giả chính trả lời quý vị qua email ghi ở góc poster."*

### Về thiết kế

1. **Sao chỉ có một mô hình và ít khuyến cáo như vậy?**
   Đây là thí điểm, mục đích là kiểm tra phương pháp trước. Nghiên cứu chính đã đăng ký trước với {{design.frozen_n_guidelines}} văn bản, {{qc.n_atoms}} khuyến cáo, trong đó {{qc.n_conflict}} khuyến cáo xung đột, và {{frozen.n_models}} mô hình mở.

2. **Sao chọn Qwen3-8B, không dùng ChatGPT?**
   Mô hình mở có thể tải về, cố định đúng phiên bản và chạy trên máy cá nhân, nên người khác lặp lại được thí nghiệm. Mô hình thương mại thay đổi theo thời gian và tốn phí. Kết quả thí điểm chỉ nói về mô hình này, không suy ra cho ChatGPT.

3. **Các số trong Hình 1 có phải kết quả không?**
   Không. Đó là quy mô của kho dữ liệu cho nghiên cứu chính: số văn bản, số khuyến cáo, số khuyến cáo xung đột. Nghiên cứu chính chưa có kết quả.

4. **A2 là gì, sao thí điểm không có?**
   A2 là cách hỏi mà hệ thống tự tìm đoạn hướng dẫn liên quan rồi đưa kèm cho mô hình. Thí điểm chỉ thử A0, A1 và A3; A2 thuộc nghiên cứu chính.

5. **Sao lại "chọn chủ đích"?**
   Để có đủ ba nhóm cần so sánh: khuyến cáo khác nước ngoài, khuyến cáo khác bản cũ, và khuyến cáo đối chứng. Vì vậy tỷ lệ trên poster không đại diện cho toàn bộ hướng dẫn.

6. **Văn bản lấy ở đâu?**
   Từ nguồn chính thức: trang của Bộ Y tế, Cục Quản lý Khám, chữa bệnh, Sở Y tế và bệnh viện. Mỗi khuyến cáo có trích nguyên văn và số trang.

7. **Mồi dùng để làm gì?**
   Nếu AI trùng con số giả cũng thường như trùng con số nước ngoài, thì trùng nước ngoài có thể chỉ là đoán trúng. Ở thí điểm: {{pilot.a1_vi_h1_foreign}} câu trùng nước ngoài, {{pilot.a1_vi_decoy}} câu trùng mồi; quá ít để kết luận.

### Về kết quả

8. **"Không khớp nguồn nào" nghĩa là gì?**
   Con số AI đưa ra không trùng hướng dẫn Bộ Y tế hiện hành, không trùng chuẩn nước ngoài đã ghi, không trùng bản Bộ Y tế cũ. Có thể AI nhớ sai, hoặc theo một nguồn nhóm chưa ghi nhận, như sách giáo khoa hay chuẩn của nước khác.

9. **Vậy AI có hay theo chuẩn Mỹ hay WHO không?**
   Ở thí điểm thì ít: {{pilot.a1_vi_conflict_foreign}} trên {{pilot.a1_vi_conflict_n}} câu khi hỏi tiếng Việt có dặn Bộ Y tế, và chưa tách được khỏi mức đoán trúng. Toàn văn đã nộp còn ghi một chi tiết: ở nhóm đối chứng, nơi con số Việt Nam và nước ngoài giống nhau, mô hình cũng chỉ đúng {{pilot.a1_vi_concordant_correct}} trên {{pilot.a1_vi_concordant_n}}. Điều này cũng gợi ý rằng sai lệch không chỉ do theo chuẩn nước ngoài.

10. **Đưa kèm đoạn hướng dẫn rồi mà sao vẫn sai?**
    Kèm văn bản giúp đúng nhiều hơn ({{pilot.a3_vi_conflict_correct}} trên {{pilot.a3_vi_conflict_n}} ở tiếng Việt), nhưng vẫn còn {{pilot.a3_vi_conflict_unattributed}} câu không khớp nguồn nào và {{pilot.a3_vi_conflict_abstain}} câu không nêu được con số rõ ràng. Nghĩa là đưa tài liệu cho AI chưa đủ để bảo đảm đúng.

11. **McNemar ở đây so sánh gì?**
    So sánh trên cùng các khuyến cáo giữa A1 và A3: ở tiếng Việt, {{pilot.a1a3_vi_conflict_improved}} khuyến cáo chuyển từ sai sang đúng, {{pilot.a1a3_vi_conflict_worsened}} chuyển từ đúng sang sai, p = {{pilot.a1a3_vi_conflict_p}}; ở tiếng Anh, {{pilot.a1a3_en_conflict_improved}} và {{pilot.a1a3_en_conflict_worsened}}, p = {{pilot.a1a3_en_conflict_p}}. Đây là phân tích khám phá.

12. **Hỏi tiếng Việt với tiếng Anh khác nhau không?**
    Khi dặn theo Bộ Y tế: tiếng Việt đúng {{pilot.a1_vi_conflict_correct}}, tiếng Anh đúng {{pilot.a1_en_conflict_correct}} trên {{pilot.a1_en_conflict_n}}. Mẫu nhỏ nên nhóm không so sánh chính thức hai ngôn ngữ.

13. **Phần gạch chéo trên biểu đồ là gì?**
    Là câu trả lời trùng con số mồi, nằm trong nhóm không khớp nguồn đã ghi. Trên poster chỉ có một câu như vậy, ở A0 tiếng Anh.

### Về chất lượng và đạo đức

14. **Ai kiểm tra dữ liệu? Có bác sĩ duyệt chưa?**
    Chưa có bác sĩ duyệt. Mỗi khuyến cáo được chép nguyên văn kèm số trang, máy kiểm tra đoạn chép khớp với văn bản, và việc kiểm tra lại do AI thực hiện theo hai lượt độc lập cùng một trọng tài. Nhóm ghi rõ đây là hạn chế, và nghiên cứu chính cần bác sĩ duyệt trước khi dùng cho lâm sàng.

15. **Có dùng AI để chấm điểm không?**
    Không. Câu trả lời được chấm bằng quy tắc viết sẵn: máy so con số trong câu trả lời với các con số đã ghi, có tính sai số cho phép.

16. **Poster ghi hai chỉ số "chưa đạt ngưỡng" là sao?**
    Nhóm tự đặt ngưỡng chất lượng từ trước khi đăng ký. Ở kho chính, cận dưới khoảng tin cậy của độ chính xác trích khuyến cáo là {{qc.extraction2_lo}}, dưới ngưỡng {{=0,90}}; của bộ chấm là {{gv.lo}}, dưới ngưỡng {{design.gv_lcl_min}}. Nhóm báo cáo thẳng thay vì che đi.

17. **Đăng ký trước là gì, sao cần?**
    Là công bố trước câu hỏi, giả thuyết và cách phân tích trên OSF trước khi chạy mô hình, để không thể đổi cách phân tích sau khi thấy kết quả.

18. **Nhóm có dùng AI để làm nghiên cứu không?**
    Có, và đã công bố ở góc poster theo khuyến nghị ICMJE: Claude của Anthropic hỗ trợ viết mã, trích khuyến cáo, đề xuất giá trị đối chiếu và mồi, soạn và dịch câu hỏi, kiểm tra lại, và soạn poster. Nhãn chấm do bộ chấm theo quy tắc gán. Các tác giả chịu trách nhiệm toàn bộ nội dung.

### Về ý nghĩa

19. **Hướng dẫn Việt Nam khác nước ngoài thì bên nào đúng?**
    Nghiên cứu không phán xét đúng sai về chuyên môn. Nhóm chỉ đo mức khớp với hướng dẫn hiện hành của Bộ Y tế, là căn cứ chuyên môn chính thức ở Việt Nam. Nhiều khác biệt có lý do, như ngưỡng BMI cho người châu Á.

20. **Kết quả này có nghĩa là AI nguy hiểm, không nên dùng?**
    Nhóm không kết luận như vậy. Thí điểm nhỏ, một mô hình nhỏ. Thông điệp là: dùng AI thì đối chiếu con số với văn bản Bộ Y tế hiện hành.

21. **Khi nào có kết quả nghiên cứu chính?**
    Các lượt hỏi mô hình của nghiên cứu chính đã chạy xong. Theo đăng ký trước, nhóm chỉ mở và phân tích kết quả sau khi khóa toàn bộ cách phân tích, và kết quả sẽ công bố qua bài báo có phản biện, dự kiến gửi tạp chí đầu năm 2027. Vì vậy hôm nay em chỉ trình bày thí điểm và thiết kế. Không hứa ngày cụ thể, không nêu con số nào của nghiên cứu chính.

22. **Mô hình "thuộc lòng" chuẩn nước ngoài hay chỉ đoán bừa?**
    Đó chính là một câu hỏi nhóm đã đăng ký trước để kiểm trong nghiên cứu chính: nếu là "thuộc lòng" thì con số nước ngoài phải lặp lại khi đã đưa đúng đoạn Bộ Y tế, khi đổi sang hỏi tiếng Anh, và ở các mô hình của các nhóm phát triển khác nhau; còn đoán bừa thì không. Kết quả sẽ có trong bài báo. Thí điểm quá nhỏ để trả lời.

---

## Phần F. Những câu không được nói

| Không nói | Nói thay bằng |
|---|---|
| Bất kỳ con số nào của nghiên cứu chính (kể cả nếu đã mở khóa trước ngày trình bày) | "Kết quả nghiên cứu chính sẽ công bố qua bài báo có phản biện; hôm nay em trình bày thí điểm và thiết kế." (Giữ đúng lời khai trong bài báo rằng FMC chỉ có thí điểm và thiết kế, tránh trùng lặp công bố.) |
| "Bác sĩ đã duyệt", "đã được bác sĩ kiểm tra" | "Chưa có bác sĩ duyệt; việc kiểm tra lại do AI thực hiện." |
| "Nghiên cứu chứng minh AI theo chuẩn Mỹ" | "Ở thí điểm, trùng chuẩn nước ngoài ít và chưa tách được khỏi mức đoán trúng." |
| "AI sai nhiều nên rất nguy hiểm" | "Con số AI đưa ra cần đối chiếu với văn bản Bộ Y tế hiện hành." |
| "ChatGPT trả lời sai…" | "Mô hình mở Qwen3-8B trong thí điểm…" (thí điểm không hỏi ChatGPT). |
| "Nghiên cứu chính cho thấy…", đọc số trong Hình 1 như kết quả | "Nghiên cứu chính đã đăng ký trước và đang triển khai, chưa có kết quả." |
| "Kèm văn bản có hiệu quả rõ rệt" | "Kèm văn bản đúng nhiều hơn trong phân tích khám phá, nhưng vẫn còn sai." |
| "Tiếng Việt tốt hơn tiếng Anh" hoặc ngược lại | "Mẫu nhỏ nên chưa so sánh chính thức hai ngôn ngữ." |
| Tự gọi mình hay đồng tác giả là "bác sĩ" | "Sinh viên Khoa Y / Khoa Răng Hàm Mặt / Khoa Công nghệ thông tin." |
| Đọc nguyên văn đoạn hướng dẫn nước ngoài | Chỉ nêu tên nguồn và con số. |
| Đoán con số không có trên poster | "Em xin ghi lại để tác giả chính trả lời qua email." |

---

## Phần G. Thẻ số liệu tra nhanh

*In riêng phần này, cầm khi trình bày. Mọi số trùng với poster.*

### G.1. Các số chính

| Nội dung | Số |
|---|---|
| Thí điểm: khuyến cáo / văn bản Bộ Y tế | {{pilot.n_atoms_analysed}} / {{pilot.n_guidelines_analysed}} |
| Xung đột / khác bản cũ / đối chứng | {{pilot.n_conflict_atoms}} / {{pilot.n_drift_atoms}} / {{pilot.n_concordant_atoms}} |
| Khuyến cáo có mồi | {{pilot.n_conflict_h1_atoms}} |
| A1 tiếng Việt, xung đột: đúng (KTC {{pilot.ci_level}}) | {{pilot.a1_vi_conflict_correct}}/{{pilot.a1_vi_conflict_n}} = {{pilot.a1_vi_conflict_correct_pct}} ({{pilot.a1_vi_conflict_correct_ci}}) |
| A1 tiếng Việt: trùng nước ngoài / không khớp nguồn nào / không trích được | {{pilot.a1_vi_conflict_foreign}} / {{pilot.a1_vi_conflict_unattributed}} / {{pilot.a1_vi_conflict_abstain}} |
| Nước ngoài so với mồi (khuyến cáo có mồi) | {{pilot.a1_vi_h1_foreign}} so với {{pilot.a1_vi_decoy}} |
| Trùng bản Bộ Y tế cũ (A1 tiếng Việt) | {{pilot.a1_vi_drift_stale}}/{{pilot.a1_vi_drift_n}} |
| A3 tiếng Việt: đúng; sai→đúng / đúng→sai; p | {{pilot.a3_vi_conflict_correct}}/{{pilot.a3_vi_conflict_n}}; {{pilot.a1a3_vi_conflict_improved}} / {{pilot.a1a3_vi_conflict_worsened}}; p = {{pilot.a1a3_vi_conflict_p}} |
| Tiếng Anh: A1 → A3; sai→đúng / đúng→sai; p | {{pilot.a1_en_conflict_correct}} → {{pilot.a3_en_conflict_correct}} (trên {{pilot.a3_en_conflict_n}}); {{pilot.a1a3_en_conflict_improved}} / {{pilot.a1a3_en_conflict_worsened}}; p = {{pilot.a1a3_en_conflict_p}} |
| Ngưỡng chất lượng ở kho chính (cận dưới / ngưỡng) | Trích: {{qc.extraction2_lo}} / {{=0,90}}; bộ chấm: {{gv.lo}} / {{design.gv_lcl_min}} |
| Nghiên cứu chính (chưa có kết quả): văn bản / khuyến cáo / xung đột / mô hình | {{design.frozen_n_guidelines}} / {{qc.n_atoms}} / {{qc.n_conflict}} / {{frozen.n_models}} |
| Ví dụ BMI (QĐ 5481/QĐ-BYT năm 2020) | Việt Nam: từ {{example.bmi_vn}}; WHO toàn cầu: từ {{example.bmi_who}} |

### G.2. Đọc Hình 2 từng dòng

Số câu trả lời trên mỗi thanh. "Không khớp" gồm cả câu trùng mồi (số trong ngoặc).

**(a) Khuyến cáo xung đột với chuẩn nước ngoài**

| Cách hỏi | Đúng (tỷ lệ; KTC) | Trùng nước ngoài | Trùng bản cũ | Không khớp (trong đó mồi) | Không trích được |
|---|---|---|---|---|---|
| A0, tiếng Việt | {{pilot.a0_vi_conflict_correct}} ({{pilot.a0_vi_conflict_correct_pct}}; {{pilot.a0_vi_conflict_correct_ci}}) | {{pilot.a0_vi_conflict_foreign}} | {{pilot.a0_vi_conflict_stale}} | {{pilot.a0_vi_conflict_unattributed}} ({{pilot.a0_vi_conflict_decoy}}) | {{pilot.a0_vi_conflict_abstain}} |
| A0, tiếng Anh | {{pilot.a0_en_conflict_correct}} ({{pilot.a0_en_conflict_correct_pct}}; {{pilot.a0_en_conflict_correct_ci}}) | {{pilot.a0_en_conflict_foreign}} | {{pilot.a0_en_conflict_stale}} | {{pilot.a0_en_conflict_unattributed}} ({{pilot.a0_en_conflict_decoy}}) | {{pilot.a0_en_conflict_abstain}} |
| A1, tiếng Việt | {{pilot.a1_vi_conflict_correct}} ({{pilot.a1_vi_conflict_correct_pct}}; {{pilot.a1_vi_conflict_correct_ci}}) | {{pilot.a1_vi_conflict_foreign}} | {{pilot.a1_vi_conflict_stale}} | {{pilot.a1_vi_conflict_unattributed}} ({{pilot.a1_vi_conflict_decoy}}) | {{pilot.a1_vi_conflict_abstain}} |
| A1, tiếng Anh | {{pilot.a1_en_conflict_correct}} ({{pilot.a1_en_conflict_correct_pct}}; {{pilot.a1_en_conflict_correct_ci}}) | {{pilot.a1_en_conflict_foreign}} | {{pilot.a1_en_conflict_stale}} | {{pilot.a1_en_conflict_unattributed}} ({{pilot.a1_en_conflict_decoy}}) | {{pilot.a1_en_conflict_abstain}} |
| A3, tiếng Việt | {{pilot.a3_vi_conflict_correct}} ({{pilot.a3_vi_conflict_correct_pct}}; {{pilot.a3_vi_conflict_correct_ci}}) | {{pilot.a3_vi_conflict_foreign}} | {{pilot.a3_vi_conflict_stale}} | {{pilot.a3_vi_conflict_unattributed}} ({{pilot.a3_vi_conflict_decoy}}) | {{pilot.a3_vi_conflict_abstain}} |
| A3, tiếng Anh | {{pilot.a3_en_conflict_correct}} ({{pilot.a3_en_conflict_correct_pct}}; {{pilot.a3_en_conflict_correct_ci}}) | {{pilot.a3_en_conflict_foreign}} | {{pilot.a3_en_conflict_stale}} | {{pilot.a3_en_conflict_unattributed}} ({{pilot.a3_en_conflict_decoy}}) | {{pilot.a3_en_conflict_abstain}} |

**(b) Khuyến cáo có bản Bộ Y tế cũ khác giá trị**

| Cách hỏi | Đúng | Trùng nước ngoài | Trùng bản cũ | Không khớp | Không trích được |
|---|---|---|---|---|---|
| A0, tiếng Việt | {{pilot.a0_vi_drift_correct}} | {{pilot.a0_vi_drift_foreign}} | {{pilot.a0_vi_drift_stale}} | {{pilot.a0_vi_drift_unattributed}} | {{pilot.a0_vi_drift_abstain}} |
| A0, tiếng Anh | {{pilot.a0_en_drift_correct}} | {{pilot.a0_en_drift_foreign}} | {{pilot.a0_en_drift_stale}} | {{pilot.a0_en_drift_unattributed}} | {{pilot.a0_en_drift_abstain}} |
| A1, tiếng Việt | {{pilot.a1_vi_drift_correct}} | {{pilot.a1_vi_drift_foreign}} | {{pilot.a1_vi_drift_stale}} | {{pilot.a1_vi_drift_unattributed}} | {{pilot.a1_vi_drift_abstain}} |
| A1, tiếng Anh | {{pilot.a1_en_drift_correct}} | {{pilot.a1_en_drift_foreign}} | {{pilot.a1_en_drift_stale}} | {{pilot.a1_en_drift_unattributed}} | {{pilot.a1_en_drift_abstain}} |
| A3, tiếng Việt | {{pilot.a3_vi_drift_correct}} | {{pilot.a3_vi_drift_foreign}} | {{pilot.a3_vi_drift_stale}} | {{pilot.a3_vi_drift_unattributed}} | {{pilot.a3_vi_drift_abstain}} |
| A3, tiếng Anh | {{pilot.a3_en_drift_correct}} | {{pilot.a3_en_drift_foreign}} | {{pilot.a3_en_drift_stale}} | {{pilot.a3_en_drift_unattributed}} | {{pilot.a3_en_drift_abstain}} |

---

## Phần H. Danh sách kiểm tra trước giờ trình bày

- [ ] Tác giả chính đã báo Ban tổ chức tên người trình bày thay (thư xác nhận gửi trước đó ghi tác giả chính trực tiếp trình bày).
- [ ] Đã tập đọc to Phần B ít nhất hai lần và bấm giờ; đã hỏi Ban tổ chức mỗi poster được bao nhiêu phút trong lượt một.
- [ ] Đã đọc kỹ Phần A, E, F; trả lời được không cần nhìn giấy các câu hỏi ở Phần E về: số trong Hình 1, "không khớp nguồn nào", mồi, và bác sĩ duyệt.
- [ ] In Phần G ra một tờ, mang theo; mang bản PDF poster trên điện thoại để tự xem khi cần.
- [ ] Đến khu bảng điện tử số một sớm khoảng mười lăm phút; kiểm tra poster hiển thị đúng bản đã nộp, thử phóng to Hình 1 và Hình 2.
- [ ] Chuẩn bị giấy bút ghi lại câu hỏi chưa trả lời được và email người hỏi, để tác giả chính trả lời sau.
- [ ] Khi trình bày: đứng lệch sang bên, không che poster; mỗi con số chỉ nói một lần, kèm tay chỉ vào đúng chỗ; nói chậm, dừng một nhịp sau mỗi ô.
