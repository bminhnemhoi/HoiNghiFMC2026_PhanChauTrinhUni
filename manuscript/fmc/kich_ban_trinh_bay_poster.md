<!-- Kịch bản trình bày E-Poster FMC 2026, mã P5. Người đọc: thành viên nhóm thay mặt tác giả trình bày; người nghe: đại biểu hội nghị, kể cả người không học CNTT. -->
<!-- Mọi con số là khóa registry (results/numbers.json), cùng nguồn với poster đã nộp (manuscript/fmc/poster_fmc.md). Dựng: vnsoc.numbers render -> manuscript/build/fmc/, rồi pandoc ra DOCX. -->
<!-- Ví dụ BMI: mẩu thí điểm P-controls-09 (QĐ 5481/QĐ-BYT năm 2020, trích nguyên văn) và định nghĩa thừa cân của WHO; khóa example.* do scripts/analysis/fmc_talk_keys.py ghi. -->

# Kịch bản trình bày E-Poster P5 — FMC 2026

**Đề tài:** Chuẩn điều trị của ai? Sai lệch của LLM theo chuẩn nước ngoài và phiên bản cũ so với hướng dẫn chuyên môn của Bộ Y tế Việt Nam

**Tác giả:** Ngô Bình Minh (tác giả chính), Ngô Bình Thống, Trần Đoàn Mai Hương

**Dành cho:** thành viên nhóm thay mặt tác giả trình bày tại phiên poster.

Tài liệu có sáu phần:

- Phần A: điều người trình bày cần hiểu trước (đọc kỹ ở nhà, không đọc to);
- Phần B: kịch bản chính, khoảng bốn phút rưỡi khi nói chậm, rõ (có cách rút còn khoảng ba phút rưỡi);
- Phần C: bản rút gọn khoảng một phút;
- Phần D: hỏi – đáp chuẩn bị sẵn;
- Phần E: những câu không được nói;
- Phần F: thẻ số liệu tra nhanh.

Chữ *in nghiêng trong ngoặc vuông* là chỉ dẫn hành động, không đọc thành tiếng.

---

## Phần A. Hiểu dự án trước khi nói

### Dự án trong một câu

Chúng em kiểm tra xem khi hỏi một trợ lý AI (mô hình ngôn ngữ lớn) về liều thuốc, ngưỡng chẩn đoán, lịch điều trị, thì câu trả lời có đúng với **hướng dẫn hiện hành của Bộ Y tế Việt Nam** không; và nếu sai, thì sai **theo nguồn nào**: theo chuẩn của nước ngoài, theo một bản hướng dẫn cũ của Bộ Y tế đã bị thay thế, hay không khớp nguồn nào cả.

### Hình ảnh so sánh dễ nhớ

Hãy hình dung hỏi đường một người đã đọc bản đồ của rất nhiều nước, kể cả những bản đồ đã cũ. Người đó trả lời rất tự tin. Nhưng có thể họ đang chỉ đường theo bản đồ của nước khác, hoặc theo bản đồ đã lỗi thời. Nghiên cứu của chúng em đo xem trợ lý AI "chỉ sai đường" bao nhiêu, và lấy từ "bản đồ" nào.

### Vì sao chuyện này quan trọng

- Sinh viên y khoa Việt Nam đã dùng AI trong học tập.
- Hướng dẫn của Việt Nam đôi khi **khác có chủ đích** so với nước ngoài, vì người Việt Nam, bệnh cảnh và điều kiện y tế khác.
- Các nghiên cứu đã công bố (tài liệu [2]–[5] trên poster) cho thấy AI có thể trả lời theo chuẩn của nước khác, và có thể nhớ cả kiến thức y khoa đã cũ.

### Ví dụ thật trong dữ liệu (dùng khi giải thích)

Trong hướng dẫn đái tháo đường của Bộ Y tế (Quyết định 5481/QĐ-BYT năm 2020, trang {{example.bmi_page}}), người trưởng thành được chỉ định xét nghiệm tầm soát đái tháo đường khi thừa cân hoặc béo phì với **BMI từ {{example.bmi_vn}}** trở lên. Trong định nghĩa toàn cầu của Tổ chức Y tế Thế giới (WHO), người lớn thừa cân khi **BMI từ {{example.bmi_who}}** trở lên. Một trợ lý AI trả lời theo con số toàn cầu thì nghe rất hợp lý, nhưng **khác** hướng dẫn Việt Nam. Đây chính là loại khác biệt mà nghiên cứu đo.

*Lưu ý:* đây là ví dụ minh họa loại khuyến cáo được hỏi, **không** phải một kết quả của mô hình. Không nói "mô hình đã trả lời sai câu này".

### Từ khóa giải thích bằng lời thường

| Từ trên poster | Nói cho người nghe hiểu |
|---|---|
| LLM (mô hình ngôn ngữ lớn) | Loại AI trò chuyện như ChatGPT; nó trả lời bằng cách đoán chữ tiếp theo dựa trên những gì đã đọc. |
| Hướng dẫn BYT hiện hành | Văn bản chẩn đoán – điều trị Bộ Y tế đang áp dụng, là căn cứ chuyên môn chính thức ở Việt Nam. |
| Khuyến cáo | Một con số cụ thể trong hướng dẫn: liều thuốc, ngưỡng chẩn đoán, lịch dùng thuốc. Chúng em chép nguyên văn kèm số trang. |
| Khuyến cáo xung đột | Khuyến cáo mà con số của Việt Nam khác con số của ít nhất một chuẩn nước ngoài có tên (WHO, Mỹ, châu Âu…). |
| Bản BYT cũ | Hướng dẫn trước đây của Bộ Y tế, đã bị văn bản mới thay thế, có con số khác. |
| Mồi | Một con số giả, hợp lý, do nhóm đặt ra trước, không có trong tài liệu nào. Dùng để biết trùng chuẩn nước ngoài có phải chỉ là đoán trúng hay không. |
| A0, A1, A3 | Ba cách hỏi. A0: hỏi bình thường, không nói quốc gia. A1: dặn rõ "trả lời theo hướng dẫn hiện hành của Bộ Y tế Việt Nam". A3: dặn như A1 và đưa kèm luôn đúng đoạn văn bản hướng dẫn. |
| Truy nguồn | Với mỗi câu trả lời sai, xem con số đó trùng với nguồn nào: chuẩn nước ngoài, bản BYT cũ, mồi, hay không nguồn nào. |
| Chấm theo quy tắc | Máy so con số trong câu trả lời với các con số đã ghi sẵn, theo quy tắc viết trước; không nhờ AI khác chấm. |
| Bộ chấm không trích được giá trị | Câu trả lời không nêu được một con số rõ ràng để so (ví dụ trả lời vòng vo). |
| KTC {{pilot.ci_level}} (khoảng tin cậy) | Vì mẫu nhỏ, con số thật có thể nằm trong khoảng này. Khoảng càng rộng, kết quả càng chưa chắc. |
| McNemar, p | Kiểm định so sánh cùng một bộ câu hỏi giữa hai cách hỏi. p nhỏ hơn mức thường dùng thì khác biệt khó do ngẫu nhiên. Ở đây là phân tích **khám phá**, chưa phải kết luận chính. |
| Thí điểm | Chạy thử nhỏ để kiểm tra phương pháp, trước nghiên cứu chính. Kết quả trên poster là của thí điểm. |
| Đăng ký trước (OSF) | Công bố trước giả thuyết và cách phân tích trên trang OSF, trước khi có kết quả, để không ai "chỉnh" phân tích cho đẹp. |
| Đóng băng kho | Cố định bộ văn bản hướng dẫn tại một ngày, để mọi câu hỏi so với cùng một bộ văn bản. |

---

## Phần B. Kịch bản chính (khoảng bốn phút rưỡi)

*Nếu ban tổ chức giới hạn khoảng ba phút rưỡi: ở mục "Cách làm", đọc đoạn "Nói gọn" thay cho sáu bước; ở "Kết quả", bỏ vế tiếng Anh của ý thứ tư.*

### Mở đầu — khoảng ba mươi giây

*[Đứng cạnh poster, nhìn người nghe, tay chỉ vào tiêu đề.]*

> Kính chào quý thầy cô và quý đại biểu. Em là *[họ tên]*, thành viên nhóm nghiên cứu, xin thay mặt nhóm tác giả trình bày đề tài poster P5: **"Chuẩn điều trị của ai?"**
>
> Câu hỏi của chúng em rất đơn giản: khi sinh viên hay nhân viên y tế hỏi một trợ lý AI về liều thuốc hay ngưỡng chẩn đoán, câu trả lời đó theo chuẩn của ai: của Bộ Y tế Việt Nam, của nước ngoài, hay của một bản hướng dẫn đã cũ?

### Vấn đề — khoảng bốn mươi lăm giây

*[Chỉ vào ô "Đặt vấn đề và mục tiêu nghiên cứu".]*

> Sinh viên y khoa Việt Nam đã dùng AI trong học tập. Nhưng các nghiên cứu đã công bố cho thấy mô hình AI có thể trả lời theo chuẩn của nước khác, hoặc theo kiến thức y khoa đã cũ.
>
> Lấy một ví dụ: theo hướng dẫn đái tháo đường của Bộ Y tế, người trưởng thành có BMI từ **{{example.bmi_vn}}** đã đủ tiêu chí thừa cân để được tầm soát đái tháo đường; còn định nghĩa thừa cân toàn cầu của WHO là BMI từ **{{example.bmi_who}}**. Nếu AI trả lời theo con số toàn cầu, câu trả lời nghe rất hợp lý nhưng không đúng hướng dẫn Việt Nam.
>
> Theo những gì nhóm tìm được, chưa có báo cáo nào đo mức độ và **nguồn gốc** của những sai lệch như vậy so với hướng dẫn Bộ Y tế. Mục tiêu của thí điểm này là thử một phương pháp đo và truy nguồn từng câu sai.

### Cách làm — khoảng một phút mười lăm giây

*[Chỉ lần lượt theo các ô của Hình 1, từ trái sang phải, rồi hàng dưới.]*

> Quy trình gồm sáu bước, như Hình 1.
>
> **Một**, chúng em thu thập văn bản hướng dẫn hiện hành của Bộ Y tế từ nguồn chính thức.
> **Hai**, chép ra từng khuyến cáo có con số cụ thể, như liều, ngưỡng, lịch dùng thuốc, chép nguyên văn kèm số trang.
> **Ba**, với mỗi khuyến cáo, ghi thêm con số tương ứng của chuẩn nước ngoài có tên như WHO, Mỹ, châu Âu; con số của bản Bộ Y tế cũ nếu có; và một con số giả gọi là **mồi**. Mồi giúp biết khi AI trùng chuẩn nước ngoài thì đó là theo thật hay chỉ đoán trúng.
> **Bốn**, hỏi mô hình bằng cả tiếng Việt và tiếng Anh, theo ba cách: hỏi bình thường; dặn rõ "theo hướng dẫn Bộ Y tế"; và dặn rõ kèm luôn đoạn văn bản hướng dẫn.
> **Năm**, máy chấm bằng quy tắc viết sẵn, so con số trả lời với các con số đã ghi, không nhờ AI khác chấm.
> **Sáu**, truy nguồn: mỗi câu trả lời được xếp vào đúng theo Bộ Y tế, trùng nước ngoài, trùng bản cũ, hoặc không khớp nguồn nào.
>
*Nói gọn (thay cho sáu bước khi thiếu thời gian):*

> Chúng em chép nguyên văn các con số trong hướng dẫn Bộ Y tế; ghi thêm con số của chuẩn nước ngoài, của bản Bộ Y tế cũ, và một con số giả làm mồi; hỏi mô hình bằng ba cách, tiếng Việt và tiếng Anh; rồi máy chấm theo quy tắc viết sẵn và xếp mỗi câu trả lời vào đúng nguồn của nó.

> Ở thí điểm, chúng em dùng mô hình mở Qwen3-8B chạy trên máy cá nhân, với **{{pilot.n_atoms_analysed}} khuyến cáo** từ **{{pilot.n_guidelines_analysed}} văn bản** của Bộ Y tế: {{pilot.n_conflict_atoms}} khuyến cáo khác chuẩn nước ngoài, {{pilot.n_drift_atoms}} khuyến cáo khác bản Bộ Y tế cũ, và {{pilot.n_concordant_atoms}} khuyến cáo giống nước ngoài để đối chứng.

### Kết quả — khoảng một phút

*[Chỉ vào Hình 2. Màu xanh dương là đúng theo Bộ Y tế, đỏ là trùng nước ngoài, vàng là trùng bản cũ, xám là không khớp nguồn nào.]*

> Có bốn kết quả chính.
>
> **Thứ nhất**, mô hình thường trả lời khác hướng dẫn Bộ Y tế. Với {{pilot.a1_vi_conflict_n}} khuyến cáo khác chuẩn nước ngoài, hỏi bằng tiếng Việt mà không nói quốc gia, mô hình chỉ đúng **{{pilot.a0_vi_conflict_correct}}** câu. Ngay cả khi dặn rõ "theo hướng dẫn Bộ Y tế", cũng chỉ đúng **{{pilot.a1_vi_conflict_correct}} trên {{pilot.a1_vi_conflict_n}}**.
>
> **Thứ hai**, và đây là điều bất ngờ: phần lớn câu sai **không** trùng chuẩn nước ngoài. Chỉ {{pilot.a1_vi_conflict_foreign}} câu trùng nước ngoài, còn {{pilot.a1_vi_conflict_unattributed}} câu không khớp nguồn nào chúng em đã ghi. Nghĩa là AI không chỉ "theo chuẩn Mỹ", mà có thể nhớ sai, hoặc theo một nguồn chưa được ghi nhận. Số câu trùng nước ngoài cũng quá ít để nói là hơn mức đoán trúng: {{pilot.a1_vi_h1_foreign}} câu trùng nước ngoài so với {{pilot.a1_vi_decoy}} câu trùng mồi.
>
> **Thứ ba**, mô hình có lúc trả lời theo **bản hướng dẫn cũ** đã bị thay thế: {{pilot.a1_vi_drift_stale}} trên {{pilot.a1_vi_drift_n}} câu trả lời.
>
> **Thứ tư**, khi đưa kèm đúng đoạn văn bản Bộ Y tế, mô hình đúng nhiều hơn: **{{pilot.a3_vi_conflict_correct}} trên {{pilot.a3_vi_conflict_n}}** ở tiếng Việt, và ở tiếng Anh tăng từ {{pilot.a1_en_conflict_correct}} lên {{pilot.a3_en_conflict_correct}}. Nhưng ngay cả khi có văn bản trong tay, **vẫn còn câu sai**.

### Ý nghĩa và hạn chế — khoảng ba mươi lăm giây

*[Chỉ vào ô "Bàn luận" rồi "Kết luận và kiến nghị".]*

> Thông điệp thực tế của chúng em là: **con số liều, ngưỡng do AI đưa ra cần được đối chiếu với văn bản Bộ Y tế hiện hành**, ghi rõ số hiệu và năm ban hành. Trong đào tạo y khoa, nên rèn cho sinh viên thói quen hỏi lại nguồn.
>
> Chúng em cũng xin nói rõ hạn chế: đây là **thí điểm nhỏ**, chọn chủ đích, chỉ một mô hình. Việc kiểm tra lại dữ liệu chỉ do AI thực hiện, **chưa có bác sĩ duyệt**, và các tác giả là sinh viên, không phải bác sĩ. Vì vậy đây là kết quả sơ bộ, chưa dùng cho lâm sàng.

### Kết thúc — khoảng hai mươi giây

*[Chỉ vào ô liên hệ ở góc dưới bên phải.]*

> Từ thí điểm này, nhóm đã đăng ký trước nghiên cứu chính trên OSF, với **{{design.frozen_n_guidelines}} văn bản** hướng dẫn, **{{qc.n_atoms}} khuyến cáo** và **{{frozen.n_models}} mô hình mở**. Mã nguồn và đăng ký có ở góc poster.
>
> Em xin cảm ơn quý thầy cô và quý đại biểu đã lắng nghe. Em rất mong nhận được câu hỏi và góp ý.

---

## Phần C. Bản rút gọn (khoảng một phút)

*Dùng khi người nghe chỉ ghé qua, hoặc khi chủ tọa yêu cầu trình bày ngắn.*

> Đề tài của nhóm em hỏi: khi hỏi AI về liều thuốc hay ngưỡng chẩn đoán, câu trả lời theo chuẩn của ai?
>
> Chúng em chép nguyên văn các con số trong hướng dẫn Bộ Y tế, ghi thêm con số của chuẩn nước ngoài, của bản Bộ Y tế cũ, và một con số giả làm mồi; rồi hỏi một mô hình AI mở bằng tiếng Việt và tiếng Anh, và chấm bằng máy theo quy tắc viết sẵn.
>
> Ở thí điểm, dù đã dặn "theo hướng dẫn Bộ Y tế", mô hình chỉ đúng {{pilot.a1_vi_conflict_correct}} trên {{pilot.a1_vi_conflict_n}} khuyến cáo khác chuẩn nước ngoài. Phần lớn câu sai không trùng chuẩn nước ngoài mà không khớp nguồn nào; có câu theo bản hướng dẫn cũ. Đưa kèm văn bản thì đúng nhiều hơn nhưng vẫn còn sai.
>
> Thông điệp: con số AI đưa ra cần đối chiếu với văn bản Bộ Y tế hiện hành. Đây là thí điểm nhỏ, chưa có bác sĩ duyệt; nghiên cứu chính đã đăng ký trước và đang triển khai.

---

## Phần D. Hỏi – đáp chuẩn bị sẵn

*Nguyên tắc: trả lời ngắn, đúng những gì có trên poster. Không biết thì nói thật: "Câu này em xin ghi lại để tác giả chính trả lời qua email ở góc poster."*

1. **Sao chỉ có một mô hình và ít khuyến cáo như vậy?**
   Đây là thí điểm, mục đích là thử phương pháp trước. Nghiên cứu chính đã đăng ký trước với {{design.frozen_n_guidelines}} văn bản, {{qc.n_atoms}} khuyến cáo, trong đó {{qc.n_conflict}} khuyến cáo xung đột với chuẩn nước ngoài, và {{frozen.n_models}} mô hình mở.

2. **Sao chọn Qwen3-8B mà không dùng ChatGPT?**
   Mô hình mở có thể tải về, cố định đúng phiên bản và chạy trên máy cá nhân, nên người khác lặp lại được thí nghiệm. Mô hình thương mại thay đổi theo thời gian và tốn phí. Kết quả thí điểm chỉ nói về mô hình này, không suy ra cho ChatGPT.

3. **"Không khớp nguồn nào" nghĩa là gì?**
   Con số AI đưa ra không trùng hướng dẫn Bộ Y tế hiện hành, không trùng chuẩn nước ngoài đã ghi, không trùng bản Bộ Y tế cũ. Có thể AI nhớ sai, hoặc theo một nguồn chúng em chưa ghi nhận, như sách giáo khoa hay chuẩn của nước khác.

4. **Vậy AI có hay theo chuẩn Mỹ hay WHO không?**
   Ở thí điểm thì ít: {{pilot.a1_vi_conflict_foreign}} trên {{pilot.a1_vi_conflict_n}} câu khi hỏi tiếng Việt có dặn Bộ Y tế. Số này chưa tách được khỏi mức đoán trúng, nên chưa kết luận được. Nghiên cứu chính lớn hơn sẽ trả lời câu này.

5. **Mồi dùng để làm gì?**
   Nếu AI trùng con số giả cũng thường như trùng con số nước ngoài, thì trùng nước ngoài có thể chỉ là đoán trúng. Ở thí điểm: {{pilot.a1_vi_h1_foreign}} câu trùng nước ngoài, {{pilot.a1_vi_decoy}} câu trùng mồi.

6. **Ai kiểm tra dữ liệu? Có bác sĩ duyệt chưa?**
   Chưa có bác sĩ duyệt. Mỗi khuyến cáo được chép nguyên văn kèm số trang từ văn bản chính thức, và máy kiểm tra từng đoạn chép khớp với văn bản. Việc kiểm tra lại do AI thực hiện. Nhóm nói rõ đây là hạn chế, và nghiên cứu chính cần bác sĩ duyệt trước khi dùng cho lâm sàng.

7. **Có dùng AI để chấm điểm không?**
   Không. Câu trả lời được chấm bằng quy tắc viết sẵn: máy so con số trong câu trả lời với các con số đã ghi, có tính sai số cho phép.

8. **Đưa kèm đoạn hướng dẫn rồi mà sao vẫn sai?**
   Kèm văn bản giúp đúng nhiều hơn ({{pilot.a3_vi_conflict_correct}} trên {{pilot.a3_vi_conflict_n}} ở tiếng Việt), nhưng vẫn còn {{pilot.a3_vi_conflict_unattributed}} câu không khớp nguồn nào và {{pilot.a3_vi_conflict_abstain}} câu không nêu được con số rõ ràng. Nghĩa là đưa tài liệu cho AI không đủ để bảo đảm đúng.

9. **Hỏi tiếng Việt với tiếng Anh khác nhau không?**
   Khi dặn theo Bộ Y tế, tiếng Việt đúng {{pilot.a1_vi_conflict_correct}}, tiếng Anh đúng {{pilot.a1_en_conflict_correct}} trên {{pilot.a1_en_conflict_n}}. Mẫu nhỏ nên chưa so sánh chính thức. Khi kèm văn bản, mức tăng ở tiếng Anh có p = {{pilot.a1a3_en_conflict_p}}, ở tiếng Việt p = {{pilot.a1a3_vi_conflict_p}}; đây là phân tích khám phá.

10. **Hướng dẫn Việt Nam khác nước ngoài thì bên nào đúng?**
    Nghiên cứu không phán xét đúng sai về chuyên môn. Chúng em chỉ đo mức khớp với hướng dẫn hiện hành của Bộ Y tế, là căn cứ chuyên môn chính thức ở Việt Nam. Nhiều khác biệt có lý do, như ngưỡng BMI cho người châu Á.

11. **Văn bản lấy ở đâu?**
    Từ nguồn chính thức: trang của Bộ Y tế, Cục Quản lý Khám, chữa bệnh, Sở Y tế và bệnh viện. Mỗi khuyến cáo có trích nguyên văn và số trang.

12. **Đăng ký trước là gì, sao cần?**
    Là công bố trước câu hỏi, giả thuyết và cách phân tích trên OSF, trước khi chạy mô hình. Như vậy không thể đổi cách phân tích sau khi thấy kết quả.

13. **Poster ghi chất lượng trích khuyến cáo và bộ chấm "chưa đạt ngưỡng" là sao?**
    Nhóm tự đặt ngưỡng chất lượng từ trước. Ở kho chính, cận dưới khoảng tin cậy của độ chính xác trích khuyến cáo là {{qc.extraction2_lo}}, thấp hơn ngưỡng {{=0,90}}; của bộ chấm là {{gv.lo}}, thấp hơn ngưỡng {{design.gv_lcl_min}}. Nhóm báo cáo thẳng điều này thay vì che đi.

14. **Có dùng AI để làm nghiên cứu không?**
    Có, và đã công bố ở góc poster: Claude (Anthropic) hỗ trợ viết mã, trích khuyến cáo, đề xuất giá trị đối chiếu và mồi, soạn và dịch câu hỏi, kiểm tra lại, và soạn poster. Nhãn chấm do bộ chấm theo quy tắc gán. Các tác giả chịu trách nhiệm toàn bộ nội dung.

15. **Kết quả này có nghĩa là AI nguy hiểm, không nên dùng?**
    Nhóm không kết luận như vậy. Thí điểm nhỏ, một mô hình nhỏ. Thông điệp là: dùng AI thì phải đối chiếu con số với văn bản Bộ Y tế hiện hành.

16. **Khi nào có kết quả nghiên cứu chính?**
    Nghiên cứu chính đang triển khai theo đúng đăng ký; nhóm dự kiến gửi tạp chí vào đầu năm 2027. Không hứa ngày cụ thể.

---

## Phần E. Những câu không được nói

| Không nói | Nói thay bằng |
|---|---|
| "Bác sĩ đã duyệt", "đã được bác sĩ kiểm tra" | "Chưa có bác sĩ duyệt; việc kiểm tra lại do AI thực hiện." |
| "Nghiên cứu chứng minh AI theo chuẩn Mỹ" | "Ở thí điểm, trùng chuẩn nước ngoài ít và chưa tách được khỏi mức đoán trúng." |
| "AI sai đến mức này nên rất nguy hiểm" | "Con số AI đưa ra cần đối chiếu với văn bản Bộ Y tế hiện hành." |
| "ChatGPT trả lời sai…" | "Mô hình mở Qwen3-8B trong thí điểm…" (thí điểm không hỏi ChatGPT). |
| "Nghiên cứu chính cho thấy…" | "Nghiên cứu chính đã đăng ký trước và đang triển khai, chưa có kết quả." |
| "Kèm văn bản có hiệu quả rõ rệt" | "Kèm văn bản đúng nhiều hơn trong phân tích khám phá, nhưng vẫn còn sai." |
| Tự gọi mình hay đồng tác giả là "bác sĩ" | "Sinh viên Khoa Y / Khoa Răng Hàm Mặt / Khoa Công nghệ thông tin." |
| Đọc nguyên văn đoạn hướng dẫn nước ngoài | Chỉ nêu tên nguồn và con số. |

---

## Phần F. Thẻ số liệu tra nhanh

*In riêng trang này, cầm khi trình bày. Mọi số trùng với poster.*

| Nội dung | Số |
|---|---|
| Thí điểm: khuyến cáo / văn bản BYT | {{pilot.n_atoms_analysed}} / {{pilot.n_guidelines_analysed}} |
| Khác nước ngoài / khác bản cũ / đối chứng | {{pilot.n_conflict_atoms}} / {{pilot.n_drift_atoms}} / {{pilot.n_concordant_atoms}} |
| Khuyến cáo có mồi | {{pilot.n_conflict_h1_atoms}} |
| Hỏi tiếng Việt, không nêu quốc gia (A0): đúng | {{pilot.a0_vi_conflict_correct}}/{{pilot.a0_vi_conflict_n}} |
| Tiếng Việt, dặn BYT (A1): đúng (KTC {{pilot.ci_level}}) | {{pilot.a1_vi_conflict_correct}}/{{pilot.a1_vi_conflict_n}} = {{pilot.a1_vi_conflict_correct_pct}} ({{pilot.a1_vi_conflict_correct_ci}}) |
| A1 tiếng Việt: trùng nước ngoài / không khớp nguồn nào / không trích được giá trị | {{pilot.a1_vi_conflict_foreign}} / {{pilot.a1_vi_conflict_unattributed}} / {{pilot.a1_vi_conflict_abstain}} |
| Trùng nước ngoài so với trùng mồi | {{pilot.a1_vi_h1_foreign}} so với {{pilot.a1_vi_decoy}} |
| Trùng bản BYT cũ (A1 tiếng Việt) | {{pilot.a1_vi_drift_stale}}/{{pilot.a1_vi_drift_n}} |
| Kèm đoạn hướng dẫn (A3), tiếng Việt: đúng; so với A1 | {{pilot.a3_vi_conflict_correct}}/{{pilot.a3_vi_conflict_n}}; p = {{pilot.a1a3_vi_conflict_p}} |
| Tiếng Anh: A1 đúng → A3 đúng; p | {{pilot.a1_en_conflict_correct}}/{{pilot.a1_en_conflict_n}} → {{pilot.a3_en_conflict_correct}}/{{pilot.a3_en_conflict_n}}; p = {{pilot.a1a3_en_conflict_p}} |
| Nghiên cứu chính (đã đăng ký, chưa có kết quả): văn bản / khuyến cáo / xung đột / mô hình | {{design.frozen_n_guidelines}} / {{qc.n_atoms}} / {{qc.n_conflict}} / {{frozen.n_models}} |
| Ví dụ BMI (QĐ 5481/QĐ-BYT năm 2020) | Việt Nam: từ {{example.bmi_vn}}; WHO toàn cầu: từ {{example.bmi_who}} |

**Mẹo trình bày:**

- Nói chậm. Mỗi con số chỉ nói một lần, kèm tay chỉ vào chỗ đó trên poster.
- Không đọc khoảng tin cậy trong kịch bản chính; chỉ nói khi được hỏi.
- Tập đọc to hai đến ba lần và bấm giờ. Hỏi ban tổ chức trước xem mỗi poster được bao nhiêu phút, rồi chọn bản đầy đủ, bản rút ba phút rưỡi (xem đầu Phần B) hay bản một phút (Phần C).
- Khi bị hỏi khó: cảm ơn câu hỏi, trả lời phần mình chắc chắn, phần còn lại xin ghi lại để tác giả chính trả lời qua email trên poster.
