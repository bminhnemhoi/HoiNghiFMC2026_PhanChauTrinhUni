# HG4.5 — Công bố Zenodo v1 và tải addendum lên OSF (hạn 13/11/2026; việc của bạn, khoảng 30 phút)

Claude đã chuẩn bị xong (T4.4). Không có ZENODO_TOKEN nên chưa tạo bản nháp qua API — bạn làm thủ công như dưới.
Gói chỉ có giá trị + trích dẫn + vị trí (không có văn bản Bộ Y tế hay hướng dẫn nước ngoài); test `tests/test_release.py` đã qua.

## A. Zenodo (tạo DOI cho bộ xung đột v1)
1. Đăng nhập https://zenodo.org (nên dùng ORCID hoặc GitHub; tài khoản của bạn — tác giả liên hệ).
2. Bấm **New upload**.
3. **Upload files:** giải nén `release/zenodo_v1.zip` rồi kéo vào các tệp: `conflicts_v1.csv`, `foreign_values_v1.csv`,
   `provenance.json`, `README.md`, `LICENSE-DATA.txt`, `LICENSE-CODE.txt`
   (zip dựng lại 18/11/2026 sau khi sửa README: SHA-256 cf1dfa24cd08494c556d46737781e4bd673ac70a7cf315e7e762788664d78feb).
4. **Do you already have a DOI?** → No → bấm **Get a DOI now!** (giữ chỗ DOI).
5. **Resource type:** Dataset. **Title / Description / Keywords:** chép từ `release/zenodo_v1/.zenodo.json`.
6. **Creators** (đúng thứ tự, kèm đơn vị):
   - Ngô, Bình Minh — Faculty of Information Technology, Ton Duc Thang University, Ho Chi Minh City, Vietnam
   - Ngô, Bình Thống — Faculty of Medicine, Phan Chau Trinh University, Da Nang City, Vietnam
   - Trần, Đoàn Mai Hương — Faculty of Odonto-Stomatology, Phan Chau Trinh University, Da Nang City, Vietnam
   (thêm ORCID nếu có; Claude không tự điền).
7. **Version:** v1. **Licenses:** Creative Commons Attribution 4.0 International (dữ liệu). Phần mã (MIT) đã ghi trong
   `LICENSE-CODE.txt`.
8. **Related works:** "Is documented by" → DOI `10.17605/OSF.IO/JCWKD` (Resource type: Publication/Preprint hoặc Other).
9. Bấm **Preview**, kiểm lại, rồi **Publish**. (Đã Publish thì không xóa được tệp — kiểm kỹ ở Preview.)

## B. OSF (addendum đăng ký trước — phải xong TRƯỚC khi chạy mô hình chính, dự kiến 12/11)
1. Mở https://osf.io/jcwkd → project → **Files** (hoặc mục cập nhật của registration theo hướng dẫn OSF).
2. Tải lên:
   - `prereg/addenda/2026-10-25_addendum_2_atom_freeze.md` (SHA-256 012a8853abf8d2de78d1ff4b7dbf6bfbd258e062c119d4a33de20b5e8f9db2c7)
   - `prereg/addenda/2026-10-26_addendum_3_question_freeze.md` (SHA-256 2a82ba8da1d85d1320a5f7db2f69aa308808557623453ee2411b670408fd0463)
3. Ghi lại link của từng tệp trên OSF (có ngày giờ OSF làm dấu thời gian bên thứ ba).

## C. Báo xong
Gõ một dòng: `XONG HG4.5 Zenodo DOI 10.5281/zenodo.<số> ; OSF addendum 2: <link> ; addendum 3: <link>`
Claude sẽ ghi bằng chứng vào `state/gates/HG4.5.txt` và cập nhật trích dẫn DOI trong bản thảo.
