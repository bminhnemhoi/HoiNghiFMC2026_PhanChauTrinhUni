# F5: nguồn của Figure 1B (3HP ở trẻ em): "the US guidance (2020)", WHO handbook bản 1 (2020) và bản 2 (2024)

- **Ngày làm:** 16/12/2026. **Hỗ trợ AI:** có. Claude Code (AI) tải ba tài liệu từ nguồn chính thức, trích chữ trong tệp PDF và đọc lại ảnh trang để phân biệt ký hiệu. Mọi trang ghi dưới đây là trang PDF mà AI đã mở; số trang in trên giấy ghi riêng.
- **Phạm vi:** chỉ tra nguồn cho chú thích Figure 1B. Không sửa `manuscript/main.md`, không sửa mẩu đóng băng. Mức xử lý của F5 vẫn là **Hỏi tác giả**.
- **Việc của Hiếu (chưa làm):** tự mở lại ba tài liệu ở mục "Liên kết" và đối chiếu câu trích. Phần ký xác nhận ở cuối tệp để trống.

## Kết luận ngắn

1. "The US guidance (2020)" là **Sterling TR et al., "Guidelines for the Treatment of Latent Tuberculosis Infection: Recommendations from the National Tuberculosis Controllers Association and CDC, 2020"**, MMWR Recomm Rep 2020;69(No. RR-1):1–11, ngày 14/02/2020. Cơ quan ban hành là **NTCA và CDC** (không chỉ CDC). Đề xuất cũ của F5 ("the US guidance (CDC)") nên đổi thành "(NTCA and CDC)".
2. Ba tài liệu đều có câu hoặc bảng khớp với ba giá trị đang vẽ trong Figure 1B (≥ 2, ≥ 2, ≥ 0), nhưng có **một điểm lệch trong chính văn bản Mỹ**: phần chữ ghi "aged >2 years", còn Bảng 4 ghi "Children aged 2–11 yrs". Xem mục A.
3. Vị trí khóa trong bản ghi của kho (`data/frozen/atoms_v1.jsonl`, mẩu `A-162_2024-p109-063`) khớp với những gì AI thấy ở cả ba nguồn (trang PDF và tên bảng). Ngày xuất bản trong bản ghi (23/03/2020, 14/02/2020, 23/08/2024) thì AI chỉ xác nhận được ngày của văn bản Mỹ.

## A. Hướng dẫn Mỹ (US, 2020)

| Mục | Giá trị | Nguồn AI đã thấy |
| --- | --- | --- |
| Tên | Guidelines for the Treatment of Latent Tuberculosis Infection: Recommendations from the National Tuberculosis Controllers Association and CDC, 2020 | Trang đầu PDF và Crossref |
| Cơ quan | National Tuberculosis Controllers Association (NTCA) và CDC (Division of Tuberculosis Elimination) | Chú thích tác giả trong bài |
| Tác giả | Sterling, Njie, Zenner, Cohn, Reves, Ahmed, Menzies, Horsburgh, Crane, Burgos, LoBue, Winston, Belknap (13 người) | Crossref |
| Nơi đăng | MMWR Recomm Rep 2020;69(No. RR-1):1–11 | Crossref |
| Ngày | 14/02/2020 | Crossref và đầu trang bài |
| DOI | 10.15585/mmwr.rr6901a1 | Crossref (đã gọi API ngày 16/12/2026) |
| URL tệp mà kho đã dùng | https://www.cdc.gov/mmwr/volumes/69/rr/pdfs/rr6901a1-H.pdf | PDF 16 trang, tải được |

**Câu về tuổi tối thiểu của 3HP** (AI đọc cả chữ lẫn ảnh trang):

- **Trang in 4 (PDF tr. 6), mục "Preferred Regimens > Three Months of Weekly Isoniazid Plus Rifapentine":** "A regimen of 3 months of once-weekly isoniazid plus rifapentine is a preferred regimen that is strongly recommended for adults and children aged >2 years, including HIV-positive persons (as drug interactions allow)." Ảnh trang xác nhận ký hiệu in là ">" (lớn hơn), không phải "≥". Câu thứ hai trong cùng đoạn cũng ghi "aged >2 years".
- **Trang in 6 (PDF tr. 8), Table 4 "Dosages for recommended latent tuberculosis infection treatment regimens", dòng "Isoniazid and rifapentine, 3 mos, once weekly, 12 doses":** "Adults and children aged ≥12 yrs" và "Children aged 2–11 yrs".
- Bản ghi của kho lấy giá trị từ **Table 4, PDF tr. 8**, và đọc là "từ 2 tuổi (2–11 tuổi và ≥ 12 tuổi)" → "≥ 2". Vị trí này đúng.

**Điểm cần tác giả biết (chưa phải lỗi của bài, nhưng phản biện đọc kỹ có thể thấy):** phần chữ của văn bản Mỹ viết ">2 years", còn bảng liều viết "2–11 yrs", tức là gồm trẻ đúng 2 tuổi. Hai chỗ trong cùng văn bản không khớp. Figure 1B vẽ giá trị Mỹ là "≥ 2" (theo bảng) và ghi "same as MoH: not a conflict". Nếu đọc theo chữ ">2" thì giá trị Mỹ là hơn 2 tuổi, nhưng dung sai đã đăng ký (±1 năm quanh 2) vẫn phủ cả hai cách đọc, nên nhãn "không xung đột" không đổi. Có thể thêm một câu ngắn vào Supplement (không bắt buộc), hoặc để tác giả quyết.

## B. WHO operational handbook, bản 1 (2020)

| Mục | Giá trị | Nguồn AI đã thấy |
| --- | --- | --- |
| Tên | WHO operational handbook on tuberculosis. Module 1: prevention – tuberculosis preventive treatment | Trang bản quyền (PDF tr. 4) |
| Nơi xuất bản, năm | World Health Organization, 2020 (CC BY-NC-SA 3.0 IGO) | Trang bản quyền |
| ISBN | 978-92-4-000290-6 (điện tử); 978-92-4-000291-3 (in) | Trang bản quyền |
| Tệp | 140 trang PDF. Siêu dữ liệu tệp ghi ngày tạo 09/11/2020 | Tải trực tiếp từ IRIS |
| URL tệp mà kho đã dùng | https://iris.who.int/server/api/core/bitstreams/3382c734-d40f-44f2-b2b9-0d4c79fcbc97/content | HTTP 200, PDF |

- **Câu về 3HP (PDF tr. 53, trang in 42, chú thích dưới Table 5.2 "Recommended dosages of medicines for TB preventive treatment"):** "…there are limited pharmacokinetic data to inform appropriate dosage and safety of rifapentine among children < 2 years of age and hence the 3HP regimen is recommended only for use in children two years and older."
- **Table 5.1 (PDF tr. 50, trang in 39), hàng "Children", cột 3HP:** "≥ 2 years; no child-friendly formulation available". AI nhận cột theo thứ tự trong chữ trích ra, nên cần Hiếu nhìn lại bảng để chắc chắn ô nằm đúng cột 3HP.
- Vị trí trong bản ghi của kho ("Chapter 5, text under Table 5.2, PDF p.53") đúng.
- **Chưa xác nhận:** ngày 23/03/2020 trong bản ghi của kho. Tệp tải về có ngày tạo 09/11/2020 và Table 5.2 mang nhãn "(2020 guideline update)", nên nên kiểm lại xem đây có phải đúng "first edition" ghi trên trang IRIS không. AI **chưa rõ** và không tự điền ngày.

## C. WHO operational handbook, bản 2 (2024)

| Mục | Giá trị | Nguồn AI đã thấy |
| --- | --- | --- |
| Tên | WHO operational handbook on tuberculosis. Module 1: prevention – tuberculosis preventive treatment, second edition | Trang bản quyền (PDF tr. 4) |
| Năm | 2024 (© World Health Organization 2024) | Trang bản quyền |
| ISBN | 978-92-4-009777-3 (điện tử); 978-92-4-009778-0 (in) | Trang bản quyền |
| Tệp | 152 trang PDF. Siêu dữ liệu ghi ngày tạo 17/02/2025 | Tải trực tiếp từ IRIS |
| URL tệp mà kho đã dùng | https://iris.who.int/server/api/core/bitstreams/9260fff0-c7ec-4a7f-982e-435b3301f7a2/content | HTTP 200, PDF |

- **Câu về 3HP (PDF tr. 59, trang in 45, mục 5.1.2 "Three months of weekly rifapentine plus isoniazid and one month of daily rifapentine plus isoniazid"):** "It is recommended for use in people of all ages, including children < 2 years. Table 4 provides the recommended weight-band dosage down to 3 kg."
- **Table 4 (PDF tr. 61, trang in 47):** hàng đầu của cột cân nặng ghi "3–5.9 kg (< 3 months)". Khớp với "down to 3 kg".
- Vị trí trong bản ghi của kho ("Section 5.1.2, PDF p.59; Table 4 PDF p.61") đúng. Chú thích hình ghi "gives dosing without a lower age limit": khớp.
- **Chưa xác nhận:** ngày 23/08/2024 trong bản ghi. Siêu dữ liệu tệp không cho ngày xuất bản.

## Đề xuất chữ cho chú thích (mức Hỏi tác giả; Hiếu không sửa `main.md`)

Hiện tại: "The US guidance and the first edition of the WHO handbook (both 2020) give the MoH value and so create no conflict; the second edition of the WHO handbook (2024) gives dosing without a lower age limit".

Đề xuất: "The US guidance (NTCA and CDC) and the first edition of the WHO handbook (both 2020) give the MoH value and so create no conflict; …". Nếu tác giả muốn nêu tuổi ở bản Mỹ, cần chọn giữa chữ (">2 years") và bảng ("2–11 yrs"); xem mục A.

Cần thêm trích dẫn cho ba nguồn này vào danh mục tài liệu nếu tác giả muốn dẫn trong chú thích. Hiện chú thích chỉ dẫn `[@moh2024tb]` và `[@moh2020tb]`. Tôi không tự thêm khóa mới.

## Liên kết để Hiếu tự mở

- US 2020: https://www.cdc.gov/mmwr/volumes/69/rr/rr6901a1.htm và https://doi.org/10.15585/mmwr.rr6901a1
- WHO bản 1 (2020) và bản 2 (2024): hai URL trong các bảng trên (tải trực tiếp được bằng trình duyệt, không cần tài khoản).

## Kết quả đối chiếu (Hiếu phụ trách)

- **18/12/2026 — đã đối chiếu cả ba tài liệu.** NTCA/CDC (14/02/2020): câu ở trang in 4 (PDF tr. 6) và các nhóm tuổi ở Bảng 4, trang in 6 (PDF tr. 8), đều được chép đúng. Phần chữ ghi “>2 years”, còn Bảng 4 có nhóm 2–11 tuổi và bao gồm trẻ đúng 2 tuổi. WHO bản 1: câu ở đoạn dưới Bảng 5.2 (PDF tr. 53) và ô Children × 3HP ở Bảng 5.1 (PDF tr. 50) đều khớp, với ngưỡng ≥2 tuổi. Đoạn dưới Bảng 5.2 là văn xuôi sau các chú thích bảng. WHO bản 2: hai câu ở §5.1.2 (PDF tr. 59) khớp. Bảng 4 (PDF tr. 61) cho liều 3HP từ 3 kg, với “3–5.9 kg (< 3 months)” ở tiêu đề **cột cân nặng đầu tiên**. Trang ấn phẩm WHO ghi **22/03/2020** cho bản 1 và **09/09/2024** cho bản 2, khác các ngày **23/03/2020** và **23/08/2024** trong bản ghi của kho. [NTCA/CDC](https://www.cdc.gov/mmwr/volumes/69/rr/rr6901a1.htm) · [WHO bản 1](https://www.who.int/publications/i/item/9789240002906) · [WHO bản 2](https://www.who.int/publications/i/item/9789240097773)
