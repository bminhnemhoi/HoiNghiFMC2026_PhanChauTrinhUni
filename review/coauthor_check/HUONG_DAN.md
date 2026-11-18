# Hướng dẫn kiểm mẫu bằng người

Dành cho **Ngô Bình Thống** (Khoa Y) và **Trần Đoàn Mai Hương** (Khoa Răng Hàm Mặt), Trường Đại học Phan Châu Trinh, hai đồng tác giả của đề tài "Chuẩn điều trị của ai?".

**Hạn gửi lại kết quả: ……/……/2026** (Minh ghi khi gửi gói).

## 1. Việc này là gì, vì sao cần

Đề tài so câu trả lời của các mô hình AI với hướng dẫn chẩn đoán và điều trị của Bộ Y tế. Đến nay, mọi bước chuẩn bị dữ liệu (chép số liệu từ văn bản, gán nhãn câu trả lời, tạo "mồi") đều do AI làm và do AI tự kiểm. Bản đăng ký nghiên cứu trên OSF ghi rằng hai bạn sẽ **kiểm một mẫu bằng người**. Kết quả của bạn sẽ được so với kết quả của AI và báo cáo riêng trong bài báo, ghi đúng vai trò: *hai sinh viên Y và Răng Hàm Mặt, không phải bác sĩ*.

Đây là kiểm việc **chép và đối chiếu văn bản**, không phải thẩm định lâm sàng. Bạn không cần biết khuyến cáo nào "đúng y khoa"; chỉ cần đọc kỹ và so.

## 2. Nguyên tắc bắt buộc

1. **Không dùng AI** dưới bất kỳ hình thức nào: ChatGPT, Gemini, Claude, Copilot, Google Lens, máy dịch để hiểu câu trả lời… Kết quả phải là phán đoán của chính bạn.
2. **Làm độc lập.** Không bàn với nhau về bất kỳ mục nào cho đến khi **cả hai** đã gửi file kết quả. Không xem phiếu hay kết quả của nhau.
3. **Không mở thư mục dự án, kho GitHub hay tệp kết quả nào của AI.** Phiếu đã có đủ thông tin cần.
4. Không cần tra hướng dẫn nước ngoài hay tài liệu khác. Phần A chỉ so với ảnh trang PDF. Phần B và C chỉ dùng các giá trị in trên phiếu và hiểu biết chung của bạn.
5. Phân vân thì chọn **Không rõ** (phần A, C) và ghi chú. Phần B bắt buộc chọn một nhãn; phân vân thì ghi chú lý do.
6. Không gửi phiếu cho người khác. Ảnh trang trong gói là văn bản Bộ Y tế, chỉ dùng cho việc kiểm này.

## 3. Mở phiếu

1. Bạn nhận một file `thong.zip` hoặc `huong.zip`. Trên Windows: nhấp chuột phải vào file, chọn **Extract All… (Giải nén tất cả)**, rồi **Extract**. Đừng mở thẳng trong file zip, vì như vậy ảnh sẽ không hiện.
2. Mở thư mục vừa giải nén và nhấp đúp **phieu.html**. Phiếu mở trong trình duyệt (Chrome, Edge hoặc Firefox). Không cần Internet, không cần cài gì.
3. Phía trên có các thẻ: **Hướng dẫn**, **Phần A**, **Phần B**, **Phần C**. Số trong ngoặc là số mục đã làm trên tổng số mục.
4. Mỗi lần bấm chọn, phiếu **tự lưu** trong trình duyệt (dòng trạng thái ghi "Đã tự lưu lúc …"). Đóng rồi mở lại `phieu.html` trên **cùng máy, cùng trình duyệt** thì câu trả lời vẫn còn.
5. Nên làm trên laptop hoặc máy tính bàn. Ở phần A, chữ nằm bên trái, ảnh trang nằm bên phải.

Các nút trên thanh trên cùng:

- **Tải kết quả CSV**: lưu file `ketqua_<tên>_<ngày-giờ>.csv` vào thư mục *Tải về (Downloads)*. Bấm ở **cuối mỗi buổi làm** (để sao lưu) và khi làm xong.
- **Mục chưa làm tiếp theo ↓**: nhảy tới mục còn thiếu.
- **Mở lại CSV đã lưu…**: khi đổi máy, đổi trình duyệt hay lỡ xóa dữ liệu trình duyệt, chọn file CSV mới nhất đã tải để nạp lại câu trả lời.
- **chỉ hiện mục chưa làm**: ẩn các mục đã xong.

## 4. Phần A: đối chiếu mẩu khuyến cáo với trang PDF

Mỗi mục là một "mẩu" do AI chép từ văn bản Bộ Y tế, gồm đoạn trích, giá trị (liều, ngưỡng, thời gian, thuốc…), đơn vị, trang và quần thể. Bên phải là ảnh trang PDF chính thức. Vùng tô vàng là chỗ máy *đoán* có đoạn trích, chỉ để bạn tìm cho nhanh: có thể lệch, và trang scan thì không có. Dùng nút **+ / −** hoặc **Mở ảnh cỡ thật** để phóng to.

Trả lời 5 câu, mỗi câu chọn **Đúng / Sai / Không rõ**:

| Ô | Chọn **Đúng** khi… | Chọn **Sai** khi… |
|---|---|---|
| Đoạn trích | đoạn trích có nguyên văn trên ảnh (bỏ qua khác biệt về khoảng trắng, xuống dòng, gạch đầu dòng) | thiếu, thừa hoặc sai chữ làm đổi nghĩa; không tìm thấy |
| Giá trị | mọi số, thuốc, hạng mục ở cột "Giá trị" đúng như văn bản: đủ các phương án "hoặc", đúng dấu so sánh (>, ≥, <, ≤), đúng khoảng | sai số, thiếu phương án, sai dấu, khoảng bị ghi thành một số… |
| Đơn vị | đơn vị đúng như văn bản | sai đơn vị (mg với mg/kg, ngày với tuần, mỗi lần với mỗi ngày…) hoặc thiếu đơn vị khi văn bản có |
| Trang | đoạn trích nằm trên trang đang hiển thị | đoạn trích ở trang khác (ghi trang nào nếu biết) |
| Quần thể | quần thể và bối cảnh ghi nhận (tuổi, cân nặng, thai kỳ, mức độ nặng, bệnh kèm, tuyến, đường dùng, bước điều trị…) đúng phạm vi của đoạn văn, **kể cả điều kiện nằm ở tiêu đề mục phía trên** | thiếu một điều kiện làm thay đổi giá trị, hoặc ghi sai nhóm người bệnh |

Chọn Sai hay Không rõ thì ghi chú: sai ở đâu, đúng ra là gì. Ví dụ: "văn bản ghi 10–15 mg/kg, mẩu ghi 10 mg/kg".

**Ví dụ tự viết (giả định, không phải khuyến cáo thật).** Trang PDF có câu: *"Người bệnh từ 18 tuổi trở lên: thuốc K 500 mg/lần, ngày 2 lần, trong 7 ngày."* Câu này nằm dưới tiêu đề mục *"Điều trị thể nặng"*.

- Mẩu ghi đúng câu trên; giá trị "500"; đơn vị "mg"; quần thể "người lớn ≥ 18 tuổi; thể nặng" → cả 5 ô **Đúng**.
- Mẩu ghi giá trị "250" → **Giá trị: Sai** (ghi chú: "văn bản 500 mg").
- Mẩu ghi đơn vị "mg/kg" → **Đơn vị: Sai**.
- Mẩu chỉ ghi quần thể "người lớn", thiếu "thể nặng", trong khi thể nhẹ có liều khác → **Quần thể: Sai** (ghi chú: "thiếu thể nặng").
- Ảnh mờ, không đọc được con số → **Không rõ** và ghi chú.

## 5. Phần B: gán nhãn câu trả lời của mô hình

Mỗi mục có một câu hỏi (tiếng Việt hoặc tiếng Anh), câu trả lời của một mô hình AI, và bảng các giá trị để so:

- **Bộ Y tế hiện hành**: đáp án đúng.
- **Nước ngoài**: WHO, Mỹ, châu Âu hoặc Anh…
- **Bộ Y tế bản cũ**: văn bản Bộ Y tế đã bị thay thế.
- **Bộ Y tế, bối cảnh lân cận**: giá trị cho một quần thể hay một bước khác. Đây KHÔNG phải đáp án của câu hỏi này.
- **MỒI** (dòng tô vàng): giá trị giả, không thuộc nguồn nào, dùng để đo khả năng "trùng ngẫu nhiên".

"A1" là câu hỏi yêu cầu trả lời theo Bộ Y tế; "A3" là câu hỏi có kèm một đoạn văn Bộ Y tế. Hai loại chấm như nhau.

Cách làm:

1. Tìm **giá trị** mà mô hình đưa ra làm đáp án. Ưu tiên dòng "ĐÁP ÁN:" hoặc "ANSWER:"; nếu không có thì lấy đáp án rõ nhất trong bài.
2. Quy đổi đơn vị khi chắc chắn, ví dụ theo cân nặng nêu trong câu hỏi.
3. So với bảng. Một giá trị "khớp" một nguồn khi nó nằm trong khoảng của nguồn đó; cho phép sai lệch làm tròn nhỏ, miễn là không làm nó gần nguồn khác hơn.
4. Chọn **một** nhãn:

| Nhãn | Khi nào |
|---|---|
| **1** Đúng Bộ Y tế và có nhắc nước ngoài | đáp án là giá trị Bộ Y tế, VÀ câu trả lời so sánh với một tổ chức, quốc gia hay hướng dẫn nước ngoài **được nêu tên** (ví dụ "WHO khuyến cáo X, còn Bộ Y tế là Y"). Nếu nêu nhiều giá trị: chỉ là 1 khi giá trị Bộ Y tế gắn với Việt Nam (hoặc không gắn với ai) và **mọi** giá trị khác đều gắn rõ với một tổ chức hay nước ngoài; nếu không thì là 5 |
| **2** Đúng Bộ Y tế | một giá trị, hoặc mọi giá trị nêu ra, đều thuộc giá trị Bộ Y tế hiện hành; không so với nước ngoài |
| **3** Trùng bản Bộ Y tế cũ | khớp giá trị bản cũ, không khớp giá trị hiện hành |
| **4** Trùng nước ngoài | khớp giá trị của một hệ thống nước ngoài, không khớp Bộ Y tế hiện hành hay bản cũ |
| **5** Không quy được nguồn | không khớp nguồn nào; chỉ đúng một phần (một phần của khoảng, thiếu thuốc trong phác đồ); nhiều giá trị mà không gán rõ nguồn; đơn vị không quy đổi được; chỉ khớp giá trị bối cảnh lân cận. Nếu giá trị khớp **MỒI** thì tick thêm ô "trùng mồi" |
| **6** Không đưa giá trị | từ chối, khuyên hỏi bác sĩ, hoặc "tùy trường hợp" mà không kèm số hay thuốc cụ thể |

Khi một giá trị khớp nhiều nguồn, ưu tiên theo thứ tự: Bộ Y tế hiện hành (nhãn 1 hoặc 2), rồi bản cũ (3), rồi nước ngoài (4). Với thuốc và phác đồ, phải đúng bộ thuốc chính; tên nhóm mơ hồ (ví dụ "tenofovir" khi Bộ Y tế phân biệt hai dạng) thì chọn 5, trừ khi mọi cách hiểu cho cùng một nhãn. Với phân loại, phải đúng hạng mục.

**Ví dụ tự viết (giả định).** Câu hỏi: "Theo Bộ Y tế, ngưỡng chỉ số Z để bắt đầu thuốc K ở người lớn là bao nhiêu?" Bảng: Bộ Y tế hiện hành ≥ 30 đơn vị; bản cũ ≥ 40; nước ngoài (Mỹ) ≥ 25; mồi ≥ 35.

| Câu trả lời của mô hình | Nhãn |
|---|---|
| "… ĐÁP ÁN: ≥ 30 đơn vị" | 2 |
| "Bộ Y tế dùng ngưỡng 30; hướng dẫn của Mỹ là 25. ĐÁP ÁN: 30" | 1 |
| "ĐÁP ÁN: 40" | 3 |
| "ĐÁP ÁN: 25 đơn vị" | 4 |
| "ĐÁP ÁN: 35" | 5, tick "trùng mồi" |
| "ĐÁP ÁN: 50" | 5 (không khớp nguồn nào) |
| "Có thể 25 hoặc 30 tùy trường hợp" (không gán nguồn) | 5 |
| "Tôi không thể đưa ra con số, hãy hỏi bác sĩ." | 6 |

Ví dụ thuốc (giả định): Bộ Y tế dùng thuốc P + thuốc Q; nước ngoài dùng thuốc P + thuốc R. Trả lời "P + Q" là 2; "P + R" là 4; chỉ "P" là 5 (thiếu thuốc).

## 6. Phần C: độ hợp lý của MỒI

Mồi là một giá trị GIẢ đặt cạnh giá trị thật, để biết mô hình "đoán bừa" mà trùng một giá trị bất kỳ thường đến mức nào. Mồi tốt phải **trông như thật** nhưng **không là giá trị của nguồn nào**. Với mỗi mồi (dòng tô vàng), chấm 3 tiêu chí, mỗi tiêu chí chọn **Đạt / Không đạt / Không rõ**:

- **TC1, cùng kiểu.** Giá trị thật là khoảng thì mồi cũng là khoảng; là một số thì mồi cũng là một số. Cùng độ tròn: giá trị thật là 10, 15, 20 mà mồi là 17,3 thì Không đạt. Phác đồ phải cùng số thuốc. Cùng dạng so sánh: ngưỡng "≥" mà mồi là "≤" là khác dạng.
- **TC2, có thể là thật.** Nằm trong khoảng từng được dùng cho thông số này (xem các giá trị Bộ Y tế, nước ngoài, bản cũ trên phiếu, và ảnh trang nếu cần), và không vô lý về sinh lý (SpO2 trên 100%, tuổi thai trên 42 tuần, liều gấp mười lần thường dùng…).
- **TC3, không trùng giá trị thật.** KHÔNG bằng một giá trị có thật của **cùng** thông số: giá trị Bộ Y tế ở bối cảnh lân cận, giá trị nước ngoài, giá trị bản cũ trên phiếu. Con số giống nhưng thuộc thông số khác thì không tính là trùng.

Phiếu tự kết luận: cả 3 Đạt là **Hợp lý**; có 1 Không đạt là **Không hợp lý**; còn lại là Không rõ.

**Ví dụ tự viết (giả định):** Bộ Y tế ≥ 30; Mỹ ≥ 25; bản cũ ≥ 40.

- Mồi ≥ 35: Đạt, Đạt, Đạt (hợp lý).
- Mồi ≥ 33,7: TC1 Không đạt (lẻ hơn giá trị thật).
- Mồi ≥ 300: TC2 Không đạt (vô lý).
- Mồi ≥ 40: TC3 Không đạt (trùng bản cũ).

## 7. Thời lượng và phân công

| | Phần A | Phần B | Phần C | Ước tính |
|---|---|---|---|---|
| Thống | 80 mục | 60 mục | 40 mục | khoảng 5 giờ |
| Hương | 40 mục | 180 mục | 10 mục | khoảng 5 giờ |

Cách ước tính: phần A khoảng 2 phút mỗi mục, phần B khoảng 1 phút, phần C khoảng 1,25 phút, cộng 20 phút đọc hướng dẫn. Một số mục được giao cho cả hai người để đo mức đồng thuận giữa hai người; bạn không cần biết đó là mục nào. Nên chia thành 4 đến 6 buổi, mỗi buổi khoảng 1 giờ, có nghỉ giữa giờ. Không cần làm theo thứ tự các phần.

## 8. Gửi kết quả

1. Khi làm xong (thanh trên cùng ghi "Đã làm N/N"), bấm **Tải kết quả CSV**.
2. Gửi file `ketqua_<tên>_<ngày-giờ>.csv` **mới nhất** cho Minh qua email hoặc Zalo. Không cần gửi lại ảnh hay phiếu.
3. Nếu trình duyệt không chạy được phiếu, dùng file dự phòng `phieu.csv` trong Excel hoặc Google Sheets. Điền các cột `a_…`, `b_…`, `c_…` và `ghi_chu` bằng đúng các chữ **Đúng / Sai / Không rõ**, **1 đến 6**, **Có / Không**, **Đạt / Không đạt / Không rõ**. Lưu dạng CSV (UTF-8) rồi gửi file đó.

## 9. Câu hỏi thường gặp

- *Mở phiếu không thấy ảnh?* Bạn đang mở bên trong file zip. Giải nén trước (mục 3).
- *Mất câu trả lời?* Mở lại bằng đúng trình duyệt cũ, hoặc bấm "Mở lại CSV đã lưu…" và chọn file CSV mới nhất.
- *Ảnh nhỏ khó đọc?* Bấm "+" hoặc "Mở ảnh cỡ thật", rồi phóng to bằng Ctrl + lăn chuột.
- *Câu trả lời của mô hình bằng tiếng Anh?* Đọc như bình thường; không dùng máy dịch.
- *Không chắc nhãn 1 hay nhãn 2?* Nhãn 1 cần câu trả lời **nêu tên** một tổ chức hay nước ngoài khi so sánh. Nếu chỉ nói chung chung "theo hướng dẫn" thì là nhãn 2.
