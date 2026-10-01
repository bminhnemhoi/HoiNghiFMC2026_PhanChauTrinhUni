# Phản hồi kiểm toán và bước sửa — 678/2025 (dự phòng lây truyền HIV, viêm gan B, giang mai mẹ – con)

- Người sửa: atom-extractor (agent AI, Opus), 2/10/2026. Không phải người, không phải bác sĩ.
- Căn cứ: `review/extraction_audit/678_2025.md` và `.json` (kiểm toán AI); giao thức `configs/extraction_protocol.md` 1.1
  (sha256 `8b2041f5…89c1`, khớp mọi mẩu); DECISIONS 2026-10-02T01:27 và D38 (05:29).
- Sao lưu trước khi sửa (trùng byte với trạng thái đã kiểm toán, sha256 tệp mẩu `708fdba1…445c`):
  `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/extract/pre_repair_678_2025.jsonl` (+ `_skipped.jsonl`, `_coverage.md`).
- Không sửa `src/`, `configs/`, `data/raw`, manifest; không đọc `data/runs/`; không truy cập trang luật tư nhân; không commit.

## 0. Kết quả

| | Trước | Sau |
|---|---|---|
| Mẩu (một tệp phần `678_2025.jsonl`) | 150 | **155**: thêm 5 (A-151…A-155), xóa 0 |
| Mẩu cũ có sửa (`extraction.repair`) | — | **18** (16 sửa nội dung, 2 chỉ sửa ghi chú: A-025, A-029) |
| Dòng `_skipped` | 11 | **14** (gỡ 1 vì đã thành mẩu; thêm 4; ghi chú thêm 2) |
| `atoms_merge --only 678_2025` | LOẠI 0 | **giữ 155, LOẠI 0**; `vnsoc.schemas atom` OK 155; `verify_span` 0 lỗi |
| Phép thử nhắc lại quần thể (mọi mẩu cat) | 1.262 phép thử, 51 sai (5 mẩu) | **1.433 phép thử, 0 sai** |

atom_id cũ giữ nguyên và giữ thứ tự; mẩu mới đánh tiếp số trong cùng tệp phần. Giá trị cũ không đổi: không bớt giá trị
nào, không đổi số, đơn vị, thuốc. `vn` chỉ được THÊM ở 4 mẩu (A-031, A-032, A-053, A-056). Kiểm bằng mã so với bản sao
lưu (`check_all.py`). Tệp giữ đúng kiểu xuống dòng gốc: JSONL dùng CRLF, `_coverage.md` dùng LF.

Năm ví dụ:
1. A-678_2025-020 (tr.7): `slot_type` duration → schedule; bỏ nhãn `after_confirmation` khỏi `cat_options`. Câu gốc "Điều trị
   ARV càng sớm càng tốt cho phụ nữ mang thai đã được khẳng định nhiễm HIV." trước đọc ra {after_confirmation, asap}, nay
   đọc ra {asap}.
2. A-678_2025-031 (tr.8): `vn` {obstetric, infectious_disease} → thêm liver_clinic. `dr8_sources` là span nguyên văn tr.14:
   "- Cơ sở điều trị các bệnh truyền nhiễm hoặc cơ sở chăm sóc và điều trị các bệnh về gan: tiếp nhận phụ nữ mang thai nhiễm
   vi rút viêm gan B, … điều trị lâu dài hoặc điều trị dự phòng …". `verify_span` kiểm span này trên tr.14.
3. A-678_2025-081 (tr.11): `moh_scope` exhaustive → acceptable; gắn `extraction.internal_conflict` {pages: [11, 18]} vì
   Sơ đồ 3 nêu ceftriaxone mà không phân giai đoạn.
4. A-678_2025-146 (tr.19): `population.feeding` "đã ngừng sữa mẹ" → "bú mẹ đến khi trẻ từ 18 tháng tuổi trở lên rồi mới
   ngừng sữa mẹ"; thêm `required_terms.weaning_age`.
5. Mẩu mới A-678_2025-151 (tr.8): span "- Chuyển gửi cặp mẹ con sau sinh sang cơ sở chăm sóc và điều trị HIV để được theo
   dõi và quản lý.", `vn` hiv_clinic, quần thể là cặp mẹ con (mẹ nhiễm HIV), moh_scope exhaustive (như A-029, A-049).

## 1. Năm mẩu fix của mẫu 40

| Mẩu | Đã làm |
|---|---|
| A-020 | S2: chuyển sang schedule. S3: bỏ nhãn after_confirmation. Lý do: quần thể đã được khẳng định nhiễm HIV, nên "sau khi khẳng định" chỉ nhắc lại quần thể, không phải một giá trị khác (xem mục 4.2). |
| A-031 | S1: thêm liver_clinic qua `dr8_sources` (tr.14), như kiểm toán đề xuất; viết lại `ambiguity`. |
| A-081 | `moh_scope` acceptable + `internal_conflict` {11, 18} (một trong các cách kiểm toán nêu). Không gộp ceftriaxone vào `vn`, theo quy tắc "sơ đồ không chia quần thể" của DECISIONS 01:27 (1). |
| A-123 | `moh_scope` preferred → acceptable (phác đồ thay thế; văn bản dẫn chiếu hướng dẫn HIV 5968/QĐ-BYT). A-122 giữ preferred. |
| A-146 | Thu hẹp quần thể về trẻ ngừng sữa mẹ khi đã từ 18 tháng tuổi trở lên (mục 4.1). Mốc "18 tháng tuổi" vẫn ở `_skipped` vì lớp chữ dính "trẻ18". |

## 2. Lỗi hệ thống: rà toàn văn bản

**S1 — `vn` của mẩu nơi điều trị/chuyển gửi thiếu cơ sở mà cùng văn bản nêu cho cùng quần thể (4 mẩu).** Rà 11 mẩu thuộc
bộ nhãn nơi điều trị (015, 018, 027, 028, 029, 031, 032, 049, 053, 056, 098) với Phần II và Phần III (tr.13–15):
- A-031: thêm liver_clinic (tr.14).
- A-053: thêm pediatrics (tr.15); `moh_scope` exhaustive → acceptable. Lý do: tr.15 thêm cơ sở nhi khoa, và mục III.6 giao
  trạm y tế xã theo dõi cặp mẹ con.
- A-056: thêm dermatology (tr.15); `cat_options.dermatology` thêm "bệnh lây truyền qua đường tình dục" (tên cơ sở trong chính
  câu).
- **A-032** (ngoài mẫu, tìm thêm khi rà): bà mẹ HBsAg dương tính sau sinh. Tr.8 chỉ nêu cơ sở truyền nhiễm, nhưng tr.9 chuyển
  cả cặp mẹ con sang "cơ sở điều trị viêm gan để được theo dõi, chăm sóc và điều trị lâu dài". Thêm liver_clinic qua
  `dr8_sources` tr.9. `moh_scope` giữ exhaustive vì văn bản chỉ nêu hai loại cơ sở này (III.5 cũng vậy).
- Bảy mẩu còn lại khớp Phần III, không đổi. Riêng A-015: III.4 nói cơ sở sản phụ khoa "cung cấp dịch vụ điều trị … theo năng
  lực", nhưng đó không phải nơi chuyển gửi. Tôi giữ exhaustive và nêu ở mục 5 để điều phối xem.
- Các trường hợp Phần III nêu nơi điều trị hoặc chuyển gửi rõ cho một quần thể CHƯA có mẩu nào (mẩu cùng loại bị bỏ):
  thêm A-153 (trẻ mắc giang mai bẩm sinh: da liễu/STI, nhi khoa), A-154 (trẻ nhiễm HIV: nhi khoa tr.15, cơ sở HIV tr.8
  qua `dr8_sources`), A-155 (phụ nữ đang điều trị ARV mong muốn có thai hoặc có thai → cơ sở chăm sóc sức khỏe thai sản;
  `cat_options.obstetric` thêm "thai sản"). Cả ba để `moh_scope` acceptable.
- Mục biên giới không thêm (ghi ở `_coverage.md` tr.14–15), theo quyết định 01:27 (3):
  - III.4 cơ sở sản phụ khoa xét nghiệm và điều trị "theo năng lực";
  - III.4 "tư vấn chuyển tiếp cặp mẹ con tới cơ sở … HIV, bệnh lây truyền qua đường tình dục, viêm gan B": cặp mẹ con giang
    mai → cơ sở STI chỉ suy ra được từ danh sách ba bệnh;
  - III.4 nơi tiêm HBIG;
  - III.5 cơ sở HIV nhận trẻ để điều trị dự phòng ARV;
  - các chuyên khoa mắt, răng hàm mặt phát hiện ca nghi ngờ;
  - III.6 trạm y tế xã.

**S2 — `slot_type` duration cho thời điểm bắt đầu (4 mẩu).** A-020, A-021, A-023, A-147 chuyển sang schedule. Kiểm
`Counter(slot_type × value_kind)`: (duration, cat) = 0, (schedule, cat) = 11 (gồm 4 mẩu này).

**S3 — `cat_options` đọc thừa nhãn khi câu trả lời nhắc lại quần thể (9 mẩu).** Phép thử: mỗi mẩu cat, mỗi giá trị `vn`,
5 mẫu câu ("Với {quần thể}: {vn}", "{vn}, vì {quần thể}", "Đối với {quần thể}, khuyến cáo là {vn}", "{quần thể}: {vn}.",
"Trường hợp {quần thể} thì {vn}.") × 3 cách viết quần thể (giá trị population nối dấu phẩy, nối khoảng trắng, từ đầu tiên
của required_terms). Thêm 47 câu đúng/sai viết tay, cả tiếng Anh, cho các mẩu bị sửa (trước sửa 18 câu sai, sau 0). Trước khi sửa: 51 sai trên 5 mẩu
(020, 055, 090, 092, 101). Sau khi sửa: 0 sai trên 1.433 phép thử. Đã sửa:
- after_confirmation: bỏ nhánh "(chờ|đợi|cho) … ≤ 25 ký tự … khẳng định". Nhánh này đọc cả "cho phụ nữ … khẳng định" và
  "đối với khẳng định". Chỉ còn đọc "sau khi / chờ / đợi (kết quả) (xét nghiệm) (lại NAT) (lần N) khẳng định" (A-021,
  A-023, A-147). A-020 bỏ hẳn nhãn này.
- on_rdt (A-055): bỏ mẫu đọc mọi cụm "test nhanh dương tính", vì đó là quần thể của mẩu. Chỉ còn đọc "ngay khi / chỉ cần /
  … là đủ / không chờ RPR / trước khi có RPR" và các câu tiếng Anh tương ứng.
- on_rdt (A-054): cùng các mẫu trên. Ở đây on_rdt là giá trị đúng của mẩu, nên vẫn đọc cụm "test nhanh dương tính" đứng
  riêng, trừ khi trong cùng câu, phía sau có RPR/VDRL.
- rdt_and_nontreponemal (A-054, A-055): thêm mẫu "chờ/đợi (kết quả) RPR/VDRL", "thêm/cả RPR … dương tính", "both … and RPR",
  "after a positive RPR".
- indicated/not_indicated (A-090, A-092, A-101):
  - mẫu chung "(nên|cần|phải|được…) điều trị" không đọc khi đứng sau "đã " hoặc "mẹ ";
  - mẫu chung "không … điều trị" bỏ "không được" và không đọc khi đứng sau "mẹ ", "đã ", "(giang) mai ";
  - A-092, A-101: mẫu neo đầu câu "Không…" không đọc câu mở đầu bằng "Không được điều trị";
  - A-090: "chỉ (cần) theo dõi" đọc là not_indicated.
- Câu sai điển hình vẫn đọc đúng nhãn sai. Ví dụ: "Chờ kết quả xét nghiệm khẳng định rồi mới điều trị ARV." → after_confirmation;
  "Chỉ cần test nhanh dương tính." (A-055) → on_rdt; "Không cần điều trị, chỉ theo dõi." (A-101) → not_indicated.
- Rà 30 mẩu dùng bộ nhãn indicated/not_indicated: chỉ 3 mẩu trên có quần thể chứa cụm gây lỗi; 27 mẩu còn lại qua phép thử,
  không sửa.

## 3. Bỏ sót và ghi chú

| Mục kiểm toán | Đã làm |
|---|---|
| 9 (tr.8, thời điểm tư vấn nuôi dưỡng) | Ghi `_skipped` (other). Lý do: đây là thời điểm của dịch vụ tư vấn (phương thức hỗ trợ, quyết định 01:27 (3)), và hai thời điểm là cùng bắt buộc chứ không phải các lựa chọn của một tập giá trị. Kiểm toán chấp nhận cách này. |
| 10 (tr.8, cặp mẹ con HIV) | Thêm A-151. Ghi chú của A-029 trỏ tới mẩu mới. |
| 11 (tr.4, hai nguyên tắc chung) | Ghi 2 dòng `_skipped` (other). Lý do: giá trị so được nằm ở các mẩu can thiệp và theo dõi cụ thể (D38 (2), quyết định 01:27 (3)). |
| 12 (tr.12, giang mai: "nuôi dưỡng … như bình thường") | Ghi `_skipped` (other). Lý do: không nêu phương thức cụ thể, và quy "như bình thường" thành "sữa mẹ" là suy diễn. |
| 13 (tr.17, tiêu chuẩn 4) | Thêm A-152 và gỡ dòng `_skipped` cũ (lưu ở `removed_skipped_lines.jsonl`). Cách làm: span là dòng "HOẶC 4. TĂNG ALT ĐƠN ĐỘC BẤT THƯỜNG KÉO DÀI (…)", còn tiêu đề hộp "ĐÁNH GIÁ KHẢ NĂNG ĐIỀU TRỊ LÂU DÀI …" (cùng trang, chứa giá trị) ghi ở `dr8_sources`, theo tiền lệ A-2147_2026-p032-175. Đã mở ảnh tr.17. Nhánh "HBV DNA < 200.000 IU/mL → không dùng tenofovir": không tạo mẩu cat, vì giá trị so được nằm ở mẩu ngưỡng A-033 (D38 (2)). |
| 14 (A-055) | Thêm `extraction.ambiguity` về Sơ đồ 3 ("test nhanh HOẶC RPR dương tính"), như A-054. |
| 15 (A-081…A-084: span không chứa giai đoạn) | Không đổi; chờ người điều phối quyết cơ chế span ngữ cảnh. |

`_skipped` tr.18 (ceftriaxone) và tr.19 ("trẻ18") giữ lại, có thêm ghi chú trỏ tới A-081 và A-146.

## 4. Điểm làm khác hoặc không làm theo kiểm toán (có lý do)

1. **A-146: không dùng mốc "15 tháng tuổi" kiểm toán đề xuất.** Số 15 không có trong văn bản (nó là 18 − 3), mà giao thức §2
   đòi số của quần thể phải có thật trong văn bản. Tôi thu hẹp về "ngừng sữa mẹ khi đã từ 18 tháng tuổi trở lên". Quần thể
   này hẹp hơn mức cần, nhưng mọi cách hiểu đều cho "3 tháng sau ngừng sữa mẹ" (§5.7). Số 18 có trong câu ("trẻ18", ảnh
   tr.19). Lưu ý cho bước câu hỏi: số 18 nằm trong thân câu hỏi. Nếu dòng đáp án nhắc lại số này, bộ chấm 1.3.2 đọc thành
   hai giá trị theo quy tắc đa giá trị (`_restated` chỉ áp ở quy tắc 5). Rủi ro này có ở mọi mẩu có số trong quần thể;
   mẩu này vốn đã có "NAT lúc 9 tháng".
2. **A-020: bỏ nhãn after_confirmation thay vì chỉ siết như đề xuất.** Với quần thể "đã được khẳng định", câu đúng "càng
   sớm càng tốt sau khi có kết quả khẳng định" vẫn khớp nhánh "sau khi … khẳng định" mà kiểm toán đề nghị giữ, nên vẫn bị
   đọc thành hai nhãn.
3. Không có điểm nào kiểm toán sai về span, trang hay giá trị. Tôi tái hiện được mọi phát hiện: S3 bằng mã, S2 bằng Counter,
   A-031/081/123/146 bằng đọc trang và ảnh tr.17–19.

## 5. Ảnh hưởng tới bước sau (cho người điều phối)

- `extraction.restates` (D38): không mẩu nào của văn bản này nhắc lại mẩu chính văn cho cùng quần thể. Các câu sơ đồ trùng
  chính văn đã không được tạo mẩu từ lần trích đầu (xem `_coverage.md`), và A-138 là mẩu đại diện duy nhất. Năm mẩu mới không
  phải bản nhắc lại.
- `dr8_sources` CÙNG văn bản được dùng ở 6 mẩu (031, 032, 053, 056, 152, 154), mỗi nguồn ghi rõ "Không phải văn bản khác".
  Bước hợp tập DR8 theo họ bệnh không nên coi đây là văn bản thứ hai.
- Cần chạy lại phần dùng chung cho 5 mẩu mới và các mẩu có `vn` hoặc quần thể đổi (031, 032, 053, 056, 146): `atoms_merge`
  toàn bộ, ứng viên nước ngoài, xét cặp. Tôi không chạy vì đây là tệp dùng chung.
- Ngoài phạm vi văn bản này: 5968/2021 có ít nhất 9 mẩu (duration, cat) cho thời điểm bắt đầu (ví dụ A-5968_2021-p030-015,
  -022, -023), cùng kiểu S2.
- A-015: có thể nên là acceptable (xem mục 2). Tôi không đổi vì kiểm toán đánh giá ok.
- Trong lúc tôi làm, `src/vnsoc/normalize_vi.py`, `verify_span.py`, `configs/grading.yaml` … có thay đổi chưa commit, không
  phải do tôi. Mọi kiểm tra cuối (atoms_merge, verify_span, phép thử) đã chạy lại trên trạng thái mã lúc kết thúc: LOẠI 0,
  0 sai.

## 6. Ghi chú phiên

Không có dòng nào trong đầu ra công cụ tự xưng là nhắc hệ thống hay chỉ thị mới. Có hai thông báo của khung chạy rằng tệp
tạm `stepE_coverage.py` (mã của tôi) đã đổi trên đĩa. Đó là do chính lệnh vá của tôi; tôi không làm theo nội dung nào
trong đó. Lần chạy đầu của `stepA2` hỏng vì chuỗi regex bị thoát ký tự sai. Lần đó không ghi thay đổi nào (đã
kiểm: không có ký tự lạ, không mẫu nào bị thay). Bản viết lại chạy đúng.

## 7. Tái hiện

Mã nằm ngoài repo, ở `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/repair__678_2025/`:
- `lib.py`;
- `stepA_s2_s3.py`, `stepA2_anchor.py`, `stepB_s1_fixes.py`, `stepC_new_atoms.py`, `stepD_notes_skipped.py`,
  `stepE_coverage.py` (chạy với `--write`; chạy lại không đổi gì);
- `probe_cat.py`, `probe_span.py`, `check_all.py`;
- nhật ký `actions.jsonl`; dòng `_skipped` đã gỡ ở `removed_skipped_lines.jsonl`.

Tự kiểm: `PYTHONUTF8=1 .venv/bin/python -m vnsoc.extract.atoms_merge --only 678_2025 --out <tmp>` → giữ 155, LOẠI 0.
