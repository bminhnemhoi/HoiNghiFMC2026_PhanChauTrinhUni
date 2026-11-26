# Hướng dẫn phần D (bổ sung): kiểm bản ghi hướng dẫn nước ngoài

Dành cho **Ngô Bình Thống** (Khoa Y) và **Trần Đoàn Mai Hương** (Khoa Răng Hàm Mặt), Trường Đại học Phan Châu Trinh, hai đồng tác giả của đề tài "Chuẩn điều trị của ai?".

**Hạn gửi lại kết quả phần D: 04/12/2026** (cùng hạn với phần A–C).

Phần D là phần **thêm**, tách riêng khỏi phiếu A–C: phiếu riêng, file kết quả riêng. Nếu bạn chưa xong phần A–C, làm phần A–C trước.

## 1. Việc này là gì, vì sao cần

Đề tài so mỗi giá trị của Bộ Y tế (liều, ngưỡng, thời gian, thuốc…) với giá trị mà một hướng dẫn nước ngoài (WHO, Mỹ, châu Âu hoặc Anh, tổ chức khác) đưa ra cho **cùng một câu hỏi lâm sàng**. AI đã tìm các hướng dẫn nước ngoài, ghi lại giá trị, đơn vị, phiên bản, đường dẫn và vị trí trong tài liệu, rồi ghép mỗi bản ghi với một mẩu Bộ Y tế. Đến nay phía nước ngoài chỉ có AI kiểm, trong khi kiểm thử của chính AI cho thấy việc ghép cặp là nguồn lỗi lớn nhất. Các phần A–C không kiểm phía này.

Ở phần D, mã máy tính rút ngẫu nhiên 30 cặp (mẩu Bộ Y tế, bản ghi nước ngoài). Mỗi bạn nhận 20 cặp. Với mỗi cặp, bạn **tự mở đường dẫn** tới tài liệu nước ngoài, tìm đúng vị trí đã ghi, và trả lời 5 câu hỏi.

Đây là kiểm việc **chép và đối chiếu tài liệu**, không phải thẩm định lâm sàng. Bạn không cần biết khuyến cáo nào "đúng y khoa", cũng không cần quyết định bên nào tốt hơn.

## 2. Nguyên tắc bắt buộc

1. **Không dùng AI** dưới bất kỳ hình thức nào: ChatGPT, Gemini, Claude, Copilot, Google Lens, máy dịch (Google Dịch, DeepL, nút "Dịch trang này" của trình duyệt)… Kết quả phải là phán đoán của chính bạn.
2. **Làm độc lập.** Không bàn với nhau về bất kỳ mục nào cho đến khi **cả hai** đã gửi file kết quả phần D. Không xem phiếu hay kết quả của nhau.
3. **Không mở thư mục dự án, kho GitHub hay tệp kết quả nào của AI.** Phiếu đã có đủ thông tin cần.
4. Chỉ đọc tài liệu ở **đường dẫn ghi trên phiếu** (và các trang của cùng tài liệu, cùng trang web tổ chức đó, nếu cần để tìm phiên bản). Được dùng **Ctrl + F** để tìm chữ hoặc con số trong tài liệu. Không tra thêm nguồn khác để "sửa" bản ghi.
5. Phân vân thì chọn **Không rõ** và ghi chú lý do.
6. Không tải lại, không chia sẻ tài liệu nước ngoài; không gửi phiếu cho người khác.

## 3. Mở phiếu

1. Bạn nhận file `thong_D.zip` hoặc `huong_D.zip`. Trên Windows: nhấp chuột phải, chọn **Extract All… (Giải nén tất cả)**, rồi **Extract**.
2. Mở thư mục vừa giải nén và nhấp đúp **phieu_D.html**. Phiếu mở trong trình duyệt (Chrome, Edge hoặc Firefox). Phiếu **cần Internet** để mở các đường dẫn; mỗi đường dẫn mở trong một thẻ mới.
3. Phía trên có hai thẻ: **Hướng dẫn** và **Phần D**. Số trong ngoặc là số mục đã làm trên tổng số mục.
4. Mỗi lần bấm chọn, phiếu **tự lưu** trong trình duyệt. Đóng rồi mở lại `phieu_D.html` trên cùng máy, cùng trình duyệt thì câu trả lời vẫn còn.
5. Các nút giống phiếu A–C: **Tải kết quả CSV** (file `ketqua_D_<tên>_<ngày-giờ>.csv`), **Mục chưa làm tiếp theo ↓**, **Mở lại CSV đã lưu…**, **chỉ hiện mục chưa làm**.

## 4. Mỗi mục có gì

**Bên trái: phía Bộ Y tế**, chỉ để bạn biết câu hỏi lâm sàng là gì: văn bản và trang, bệnh, thông số (ví dụ "liều thuốc K mỗi ngày"), quần thể / bối cảnh, và giá trị Bộ Y tế. Bạn **không** cần mở văn bản Bộ Y tế.

**Bên phải: bản ghi nước ngoài cần kiểm**:

- **Hệ thống / tổ chức** và **Tài liệu**: tên tài liệu, thường kèm tên tổ chức ban hành.
- **Phiên bản (ngày)**: năm, tháng hoặc ngày của phiên bản đã dùng.
- **Đường dẫn**: bấm để mở. Nếu phiếu ghi "Đường dẫn trên trả về dạng XML", dùng thêm đường dẫn "bản dễ đọc" ngay dưới (cùng bài báo, trên trang PMC).
- **Vị trí trong tài liệu**: bảng, mục, khuyến cáo số mấy, trang. "tr. PDF 32" hay "PDF p.32" là trang thứ 32 **của file PDF** (số trình xem PDF hiển thị), có thể khác số in trên trang ("số in", "in 31"). Một số vị trí có tên mục hay tên bảng trong dấu nháy để dễ tìm.
- **Giá trị ghi nhận**, **Đơn vị**, và **Ghi chú ghi nhận**. Ghi chú là câu tóm tắt bằng tiếng Việt do AI viết khi ghi bản ghi (giá trị và điều kiện quần thể). Đó **không** phải nguyên văn của tài liệu. Bạn đọc nguyên văn trên tài liệu gốc.

Một bản ghi có thể có nhiều giá trị (ví dụ nhiều phác đồ). Phiếu không cho biết AI đánh giá bản ghi thế nào, và việc giá trị nước ngoài giống hay khác Bộ Y tế không liên quan tới câu trả lời của bạn.

## 5. Năm câu hỏi

Mở đường dẫn, tìm vị trí, đọc đoạn khuyến cáo ở đó, rồi trả lời:

| Câu | Chọn **Có** khi… | Chọn **Không** khi… | Chọn **Không rõ** khi… |
|---|---|---|---|
| **D1 Nguồn** | tài liệu mở ra đúng tên (tổ chức, tiêu đề) **và** đúng phiên bản ghi trên phiếu (năm, số phiên bản, ngày cập nhật) | tài liệu khác; phiên bản khác (ví dụ trang nay ghi "Updated 2027" hay "version 9" trong khi phiếu ghi bản 2024); đường dẫn mở ra một trang khác hẳn (tin tức, trang chủ, bài khác) | không mở được (lỗi, phải đăng nhập, phải trả phí); không tìm thấy ngày hay số phiên bản ở đâu cả |
| **D2 Giá trị** | tại vị trí ghi (chấp nhận trang ngay trước hoặc sau, khi bảng tràn trang), tài liệu nêu đúng **mọi** giá trị ghi nhận: đúng số, khoảng, dấu so sánh (>, ≥, <, ≤), đúng thuốc và đủ thuốc của phác đồ, đúng hạng mục. Quy đổi chính xác vẫn là đúng (2 tuần = 14 ngày; 1 g = 1000 mg) | sai số, sai dấu, khoảng bị ghi thành một số, thiếu hoặc thừa thuốc; giá trị không có ở vị trí đó. Nếu thấy giá trị ở chỗ khác trong tài liệu, vẫn chọn **Không** và ghi chú "có ở trang …" | không tìm thấy vị trí; chữ mờ; không hiểu bảng |
| **D3 Đơn vị** | đơn vị đúng như tài liệu (hoặc quy đổi chính xác). Giá trị không có đơn vị (tên thuốc, phác đồ, phân loại): chọn Có, trừ khi tài liệu gắn một đơn vị hay liều làm đổi nghĩa mà bản ghi bỏ mất | mg với mg/kg; mỗi lần với mỗi ngày; ngày với tuần; mmol/L với mg/dL; % với số tuyệt đối… | như D2 |

**D4 Quần thể.** So quần thể và bối cảnh **của khuyến cáo trong tài liệu nước ngoài** (tại vị trí đã ghi) với quần thể Bộ Y tế ở cột trái: tuổi, cân nặng, thai kỳ, mức độ nặng, bệnh kèm, tuyến hay nơi điều trị, đường dùng, bước điều trị, nhóm nguy cơ.

- **Trùng hoàn toàn**: cùng quần thể và bối cảnh, hoặc khác ở điểm không làm thay đổi giá trị.
- **Trùng một phần**: chồng lên nhau nhưng khác ở một điểm có ý nghĩa (ví dụ Bộ Y tế "người lớn" còn tài liệu "người ≥ 65 tuổi"; nội trú với ngoại trú; mọi mức độ với chỉ thể nhẹ). Ghi chú khác ở đâu.
- **Khác**: quần thể khác hẳn (trẻ em với người lớn; có thai với không có thai, khi điều đó làm đổi giá trị; bệnh khác hay chỉ định khác).
- **Không rõ**: tài liệu không nói rõ quần thể, hoặc bạn không đọc được.

**D5 Cùng câu hỏi lâm sàng.** Chọn **Có** khi, tại vị trí đã ghi, tài liệu đưa ra một **khuyến cáo** (nên làm gì: liều, ngưỡng để bắt đầu hay ngừng, thời gian, thuốc lựa chọn đầu tay, mục tiêu…) trả lời **cùng câu hỏi** với giá trị Bộ Y tế: cùng thông số, cùng thuốc hay can thiệp. Chọn **Không** khi giá trị ở đó chỉ là:

- **nhắc tới**: số liệu nghiên cứu, dịch tễ, phần giới thiệu, ví dụ;
- **định nghĩa cho mục đích khác**: ví dụ ngưỡng để chẩn đoán hay phân loại, trong khi Bộ Y tế nói ngưỡng để điều trị (hoặc ngược lại);
- **thông tin cấp phép**: "thuốc được cấp phép (approved, licensed) từ 2 tuổi" là thông tin nhãn thuốc, không phải khuyến cáo nên dùng từ 2 tuổi;
- trả lời **câu hỏi khác**: thuốc khác, bước điều trị khác, thông số khác.

Chọn **Không rõ** khi bạn không chắc đoạn đó có phải là khuyến cáo hay không.

Chọn Không, Không rõ, Trùng một phần hay Khác thì **ghi chú**: tài liệu ghi gì, ở trang nào. Với D2 = Không, nếu tài liệu có giá trị khác ở đúng vị trí đó, ghi giá trị ấy vào ô **"Giá trị đúng theo tài liệu"** (không bắt buộc), ví dụ "500 mg × 2 lần/ngày".

**Ví dụ tự viết (giả định, không phải tài liệu thật).** Bộ Y tế: "liều thuốc K cho người lớn ≥ 18 tuổi, thể nặng: 500 mg/lần, ngày 2 lần". Bản ghi nước ngoài: *Tổ chức X Guidelines, version 3 (2024)*, vị trí "Bảng 2 (tr. PDF 14)", giá trị "750 mg/lần", ghi chú "người lớn, thể nặng".

- Mở đường dẫn ra đúng "Tổ chức X Guidelines, version 3, 2024"; Bảng 2 trang 14 ghi "adults with severe disease: 750 mg twice daily" → D1 **Có**, D2 **Có**, D3 **Có**, D4 **Trùng hoàn toàn**, D5 **Có**.
- Trang mở ra ghi "version 4, 2026" → D1 **Không** (ghi chú: "đường dẫn nay là bản 4, 2026"). Vẫn so D2–D5 trên bản đang mở và ghi chú "so trên bản 4".
- Bảng 2 ghi "750 mg/kg" → D3 **Không**.
- Bảng 2 ghi "1000 mg" → D2 **Không**, ô giá trị đúng ghi "1000 mg".
- Bảng 2 chỉ áp dụng cho "adults ≥ 65 years" → D4 **Trùng một phần** (ghi chú: "chỉ người ≥ 65 tuổi").
- Bảng 2 dành cho trẻ em → D4 **Khác**.
- Con số 750 mg chỉ nằm trong phần mô tả một thử nghiệm ("patients in the trial received 750 mg") → D5 **Không** (chỉ nhắc tới).
- Con số nằm ở câu "approved for use in adults at 750 mg" → D5 **Không** (thông tin cấp phép).
- Đường dẫn báo lỗi hay đòi đăng nhập → D1 **Không rõ**, các câu không kiểm được cũng **Không rõ**; ghi chú "không mở được".

## 6. Thời lượng và phân công

| | Phần D | Ước tính |
|---|---|---|
| Thống | 20 mục | khoảng 80 phút |
| Hương | 20 mục | khoảng 80 phút |

Cách ước tính: khoảng 3,5 phút mỗi mục (mở tài liệu, tìm vị trí, đọc), cộng 10 phút đọc hướng dẫn này. 10 mục được giao cho cả hai người để đo mức đồng thuận; bạn không cần biết đó là mục nào. Nhiều mục dùng chung một tài liệu: mở lại thẻ cũ cho nhanh, nhưng vẫn đọc vị trí của từng mục. Nên chia làm 2 buổi.

## 7. Gửi kết quả

1. Khi làm xong (thanh trên cùng ghi "Đã làm 20/20"), bấm **Tải kết quả CSV**.
2. Gửi file `ketqua_D_<tên>_<ngày-giờ>.csv` **mới nhất** cho Minh qua email hoặc Zalo. File này tách riêng khỏi file kết quả A–C.
3. Nếu trình duyệt không chạy được phiếu, dùng file dự phòng `phieu_D.csv` trong Excel hoặc Google Sheets. Điền các cột `d1_nguon`, `d2_gia_tri`, `d3_don_vi`, `d5_cung_cau_hoi` bằng đúng các chữ **Có / Không / Không rõ**; cột `d4_quan_the` bằng **Trùng hoàn toàn / Trùng một phần / Khác / Không rõ**; cột `d2_gia_tri_dung` và `ghi_chu` viết tự do. Lưu dạng CSV (UTF-8) rồi gửi file đó.

## 8. Câu hỏi thường gặp

- *Tài liệu dài, bằng tiếng Anh?* Đi thẳng tới trang ghi ở "Vị trí" (trong trình xem PDF gõ số trang, hoặc Ctrl + F tìm tên bảng, tên thuốc, con số). Không dùng máy dịch.
- *Đường dẫn mở ra một bài báo trên tạp chí, không phải file PDF?* Bình thường; đọc trên trang đó.
- *Đường dẫn mở ra trang tin tức hay bản tóm tắt thay vì toàn văn hướng dẫn?* Trả lời theo đúng cái bạn thấy: D1 so với tên tài liệu ghi trên phiếu; D5 hỏi đoạn đó có phải là khuyến cáo không.
- *Nhiều giá trị, chỉ một giá trị sai?* D2 **Không**, ghi chú giá trị nào sai.
- *Mất câu trả lời?* Mở lại bằng đúng trình duyệt cũ, hoặc bấm "Mở lại CSV đã lưu…" và chọn file `ketqua_D_…csv` mới nhất.
