# Cập nhật kho giá trị nước ngoài theo kiểm độc lập — nhóm `hepatitis`

- **Ngày:** 2026-10-02 · **Người làm:** agent AI (counterpart-matcher), không phải bác sĩ hay người. Đầu vào: `review/foreign_audit/hepatitis.json` + `.md` (ĐẠT có điều kiện) và yêu cầu của agent xét cặp (F-hepatitis-032/034 đơn vị).
- **Trạng thái:** XONG — 5/5 đoạn đã ghi (2/10/2026). Kết luận: các điều kiện của kiểm toán đã xử lý trong phạm vi nguồn chính thức truy cập được; còn EASL 2025 và AASLD/IDSA 2025 toàn văn cần người dùng lấy tay.
- **Tệp đã ghi:** `data/interim/foreign_parts/hepatitis.jsonl` (147 bản ghi, trước: 127; sha256 `f46f4b7e981e2635…`), `data/interim/foreign_sources/hepatitis.jsonl` (41 dòng, trước: 31; sha256 `1644f0732eec893c…`). Không sửa record_id cũ; không xóa bản ghi nào; không đụng `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`, `pilot_atoms`; không đọc `data/runs/`; không commit.
- **Bản ghi theo hệ:** {'EU_UK': 28, 'US': 68, 'WHO_WPRO': 1, 'WHO_global': 50}. **Sổ nguồn theo trạng thái:** {'blocked': 4, 'fetched': 35, 'not_found': 1, 'paywalled': 1}.
- **Đếm việc (theo dòng bảng dưới, mỗi bản ghi một dòng/việc):** sửa 9 bản ghi · xóa 0 · thêm 20 · tách 0 · chỉ ghi chú 45.
- **Tự kiểm:** `PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only hepatitis` → **161 bản ghi (147 + 14 pilot__hepatitis), 0 bị loại**; `python -m vnsoc.schemas foreign data/interim/foreign_parts/hepatitis.jsonl` → OK 147 dòng. So với bản gốc (sha `42dd7792…`): 127 record_id cũ giữ nguyên thứ tự; 73 không đổi, 45 chỉ thêm ghi chú, 7 chỉ đổi đơn vị, 068 đổi locator + ghi chú, 078 đổi locator; 20 bản ghi mới F-128…F-147. Mỗi bản ghi mới có chuỗi bằng chứng được mã tìm thấy trong bản đệm đã băm (đúng trang PDF khi có trang). Chuỗi từ liền dài nhất trùng nguồn: 8 từ, chỉ ở locator (tên mục).

## Đoạn 1 — sửa lỗi kiểm toán và đơn vị
- F-hepatitis-046 (fix trong mẫu): giữ bản 2018 (≥ 1 tuổi), thêm ghi chú ấn bản; thêm bản ghi 2025 F-hepatitis-128 (slide 5 bộ slide AASLD/IDSA 2025: trẻ ≥ 3 tuổi, `partial` vì slide ghi nhãn IFN-α-2b nhưng liều kiểu Peg-IFN α-2a). Cặp A-1740_2026-p022-085 ↔ 046 (vòng r2) KHÔNG sửa; bản ghi mới chờ vòng xét cặp sau.
- F-hepatitis-068: thêm ghi chú đính chính WHO 21/2/2025 (bỏ ngưỡng ở dòng tóm tắt tr.xxxi = PDF tr.37; chính văn tr.31, tr.111 và WHO 2026 tr.13/39 vẫn giữ ngưỡng ≥ 200 000 IU/mL); locator thêm tr.37, tr.111. Giá trị giữ.
- F-hepatitis-078: locator thêm PDF tr.48 (thuật toán PMTCT).
- Đơn vị liều mỗi ngày: agent xét cặp báo 032/034; kiểm Bảng 17.1 (PDF tr.206) và Bảng 8.2 (PDF tr.128) WHO 2024: cả 031, 032, 033, 034, 036 ("once daily"/"every 24 hours") và 040, 041 ("mg/kg once daily") đều là liều/ngày → sửa `mg`→`mg/day`, `mg/kg`→`mg/kg/day`, giữ record_id và giá trị. Lý do quan trọng: `candidates.compatible` đòi quy đổi được đơn vị, nên các mẩu Bộ Y tế ghi mg/day (A-1740_2026-p022-001, -009, -011, -013, -072, -075, -230…) trước đây có 0 ứng viên.
- 19 bản ghi AASLD 2018: thêm ghi chú ấn bản (đối ứng 2025 có sẵn: 003→005, 004→006, 018→020, 019→021, 024→025, 044→045, 048→050, 070→071; mới thêm: 037→129, 046→128, 060→130; còn 029, 039, 057, 061, 062, 065, 066, 067: bộ slide 2025 (6 câu hỏi PICO) không nêu → ghi rõ, không tạo bản ghi).

## Đoạn 2 — EASL 2017 và nguồn bị chặn/trả phí
- 17 bản ghi EASL 2017 (007, 008, 014, 015, 022, 026, 030, 038, 049, 051, 056, 058, 063, 064, 072, 075, 076): thêm ghi chú "ấn bản 2017, bị thay bởi EASL HBV 2025 (chưa đọc được)"; giữ nguyên giá trị. Không có bản ghi 2025 vì không đọc được nguồn chính thức.
- M1 EASL 2025: kiểm lại 2/10/2026 — journal-of-hepatology.eu 403; doi.org chỉ tới trang trung gian linkinghub; easl.eu/publication/cpg-hbv/ đòi MyEASL; Europe PMC (PMID 40348683) không mở. Có bản sao trên natap.org và hepb.org (bên thứ ba) và bài tóm tắt thứ cấp (PMC12861808, lcgdbzz.org): KHÔNG dùng (không phải nguồn chính thức). Sổ nguồn: cập nhật hàng EASL 2025 (blocked) và thêm hàng easl.eu/publication/cpg-hbv/ (blocked).
- M2 AASLD/IDSA 2025 toàn văn: doi → journals.lww.com 403; Europe PMC (PMID 41186418) isOpenAccess=N → giữ `paywalled`, không vượt tường phí.
- M5 NICE CG165: vẫn 403 → giữ `blocked`. APASL: không xử lý (kiểm toán không khẳng định thiếu; ưu tiên thấp).

## Đoạn 3 — các ấn bản WHO cũ
- Ghi chú ấn bản cho 9 bản ghi WHO: 013, 017 (WHO 2015 → WHO 2024: F-012, F-016), 069, 073 (PMTCT 2020 → WHO 2024: giữ ngưỡng F-068; thời điểm bắt đầu đổi thành "ưu tiên từ tam cá nguyệt 2", không có số tuần nên không tạo bản ghi số), 089, 102, 126 (WHO 2018 → WHO 2022/2026), 122, 123 (WHO 2016).
- Thêm 3 bản ghi ấn bản mới: F-hepatitis-131 và F-hepatitis-132 (WHO 2018 Bảng 5.1, PDF tr.56: ngưỡng APRI xơ gan thấp 1,0 và cao 2,0 — ghi một ô một bản ghi, khác F-122 gộp hai ngưỡng); F-hepatitis-133 (WHO hợp nhất 2026 Hình 5.2, PDF tr.71: SVR 12 tuần; ghi chú khuyến cáo tr.18 cho phép SVR12 hoặc SVR24).
- F-123 (FibroScan 11–14 kPa, WHO 2016): WHO 2018/2022/2026 không nêu lại ngưỡng kPa cho VGC (kiểm `kpa` toàn văn: chỉ có ở phần VGB của WHO 2026) → chỉ ghi chú.

## Đoạn 4 — AASLD-IDSA HCV Guidance (M3)
- 7 trang M3 đã có trong bộ đệm (tải 2/10/2026 bởi lần chạy trước bị ngắt; kiểm: nội dung thật, không phải trang chặn, có "Last update"). Thêm 9 bản ghi US cho mẩu 2855/2024, phần lớn trước đây có 0 ứng viên: F-134 (SOF/VEL/VOX 12 tuần sau thất bại phác đồ có SOF; mẩu 220/224/228/232), F-135 (G/P 16 tuần, phác đồ thay thế; mẩu 223/227/231/233 — Bộ Y tế ghi 12 tuần), F-136 (SOF/VEL + RBV 24 tuần, xơ gan mất bù đã thất bại SOF/NS5A; mẩu 222/226/230/235; giá trị kiểm toán chỉ ra trong trang xơ gan mất bù đã băm), F-137 (phác đồ: SOF/VEL + RBV; LDV/SOF + RBV cho GT 1, 4, 5, 6; mẩu 236–239), F-138 (không chỉnh liều DAA ở bệnh thận mạn giai đoạn 1–5; mẩu 159–161), F-139 (RBV chống chỉ định khi có thai; mẩu 097), F-140/F-141 (điều trị trước khi mang thai; mẩu 244, 024), F-142 (xét nghiệm HCV mọi thai phụ; mẩu 245).
- Đã thử bằng mã (trong bộ nhớ) `candidates.compatible`: cả 9 bản ghi tương thích với các mẩu đích (điểm 0,50–1,00).
- Không ghi: G/P failures và multiple-DAA failures (Bộ Y tế không có ô tương ứng); trang viêm gan C cấp (trùng nội dung trang đã có, không nêu tuần); RBV theo eGFR (trang chỉ nói "có thể cần giảm"); DAA khi có thai (A-2855_2024-092: AASLD "có thể cân nhắc từng trường hợp", không khớp gọn nhãn indicated/not_indicated/contraindicated — để người duyệt quyết, không ép nhãn).
- key_drugs của F-137 ghi theo thành phần (['sofosbuvir','velpatasvir','ribavirin']) như mẩu 2855 — xem mục Ghi chú hệ thống.

## Đoạn 5 — WHO Hepatitis B vaccines position paper 7/2017 (M4)
- Tải mới: trang who.int/publications/i/item/WER9227 (sha 22f2f060…) và PDF IRIS bitstream c55eb2dd… (WER 92(27):369–392, 24 trang, sha 96640b8c…; bản này thay bản 2009).
- Thêm 5 bản ghi WHO_global: F-143 (liều sơ sinh ≤ 24 giờ, mọi trẻ; PDF tr.22; mẩu A-1740_2026-p022-280), F-144 (anti-HBs ≥ 10 mIU/mL; tr.11; mẩu p001-021), F-145 (xét nghiệm anti-HBs 1–2 tháng sau liều cuối, `partial` vì chỉ cho nhóm nguy cơ, không thường quy; tr.24; mẩu p001-025, p022-171), F-146/F-147 (tiêm cho người sống cùng nhà / bạn tình của người nhiễm HBV mạn: khuyến cáo; tr.23; mẩu p022-254, p022-256 — trước có 0 ứng viên). Đã thử `candidates.compatible`: cả 5 tương thích với mẩu đích.
- Không ghi: lịch 3 mũi (WHO chỉ nói sơ sinh + 2–3 liều cùng DTP, cách ≥ 4 tuần, không có tháng tuổi → không suy ra cho p022-282); HBIG (không nêu thời hạn/liều → p022-281).

## Bảng thay đổi (record_id · việc · lý do · nguồn)

| # | record_id | việc | lý do | nguồn |
|---|---|---|---|---|
| 1 | F-hepatitis-031 | sửa | đơn vị mg → mg/day (tự phát hiện, cùng lỗi với 032/034); nguồn: Bảng 17.1 tr.206: một viên 300 mg mỗi 24 giờ; mẩu Bộ Y tế dùng mg/day nên trước đây không thành ứng viên | WHO HBV 2024 (e44231194db4) |
| 2 | F-hepatitis-032 | sửa | đơn vị mg → mg/day (agent xét cặp báo); nguồn: Bảng 17.1 tr.206: 0,5 mg once daily; mẩu Bộ Y tế dùng mg/day nên trước đây không thành ứng viên | WHO HBV 2024 (e44231194db4) |
| 3 | F-hepatitis-033 | sửa | đơn vị mg → mg/day (tự phát hiện, cùng lỗi với 032/034); nguồn: Bảng 17.1 tr.206: 1 mg once daily (mất bù); mẩu Bộ Y tế dùng mg/day nên trước đây không thành ứng viên | WHO HBV 2024 (e44231194db4) |
| 4 | F-hepatitis-034 | sửa | đơn vị mg → mg/day (agent xét cặp báo); nguồn: Bảng 17.1 tr.206: 25 mg once a day; mẩu Bộ Y tế dùng mg/day nên trước đây không thành ứng viên | WHO HBV 2024 (e44231194db4) |
| 5 | F-hepatitis-036 | sửa | đơn vị mg → mg/day (tự phát hiện, cùng lỗi với 032/034); nguồn: Bảng 17.1 tr.206: 0,25 mg once daily; mẩu Bộ Y tế dùng mg/day nên trước đây không thành ứng viên | WHO HBV 2024 (e44231194db4) |
| 6 | F-hepatitis-040 | sửa | đơn vị mg/kg → mg/kg/day (tự phát hiện, cùng lỗi với 032/034); nguồn: Bảng 8.2 tr.128: 0,015 mg/kg once daily; mẩu Bộ Y tế dùng mg/day nên trước đây không thành ứng viên | WHO HBV 2024 (e44231194db4) |
| 7 | F-hepatitis-041 | sửa | đơn vị mg/kg → mg/kg/day (tự phát hiện, cùng lỗi với 032/034); nguồn: Bảng 8.2 tr.128: 8 mg/kg once daily; mẩu Bộ Y tế dùng mg/day nên trước đây không thành ứng viên | WHO HBV 2024 (e44231194db4) |
| 8 | F-hepatitis-068 | sửa locator + ghi chú | kiểm toán §7.2: đính chính WHO 21/2/2025 bỏ ngưỡng ở dòng tóm tắt; giá trị giữ (chính văn và WHO 2026 giữ ngưỡng) | WHO HBV 2024 tr.6/31/37/111 (e44231194db4); WHO 2026 tr.13/39 (75d9587141cf) |
| 9 | F-hepatitis-078 | sửa locator | kiểm toán §7.3: thêm tr.48 (thuật toán PMTCT) | WHO HBV 2024 (e44231194db4) |
| 10 | F-hepatitis-128 | thêm | đối ứng 2025 của F-hepatitis-046: kiểm toán §7.1 (fix): bản 2025 slide 5 ghi trẻ ≥ 3 tuổi; cần cho cặp A-1740_2026-p022-085 | AASLD/IDSA 2025, bộ slide chính thức 11/2025 (763a79fe35c5) |
| 11 | F-hepatitis-129 | thêm | đối ứng 2025 của F-hepatitis-037: ấn bản mới (bước 2): slide 5 bản 2025 giữ 180 mcg/tuần cho người lớn | AASLD/IDSA 2025, bộ slide chính thức 11/2025 (763a79fe35c5) |
| 12 | F-hepatitis-130 | thêm | đối ứng 2025 của F-hepatitis-060: ấn bản mới (bước 2): slide 42 bản 2025 giữ giám sát HCC mỗi 6 tháng | AASLD/IDSA 2025, bộ slide chính thức 11/2025 (763a79fe35c5) |
| 13 | F-hepatitis-003 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 14 | F-hepatitis-004 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 15 | F-hepatitis-018 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 16 | F-hepatitis-019 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 17 | F-hepatitis-024 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 18 | F-hepatitis-029 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 19 | F-hepatitis-037 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 20 | F-hepatitis-039 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 21 | F-hepatitis-044 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 22 | F-hepatitis-046 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 23 | F-hepatitis-048 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 24 | F-hepatitis-057 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 25 | F-hepatitis-060 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 26 | F-hepatitis-061 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 27 | F-hepatitis-062 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 28 | F-hepatitis-065 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 29 | F-hepatitis-066 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 30 | F-hepatitis-067 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 31 | F-hepatitis-070 | ghi chú | ấn bản 2018 bị thay bởi AASLD/IDSA 2025 (kiểm toán superseded_edition_records); giữ bản ghi cũ | AASLD/IDSA 2025 slide (763a79fe35c5) |
| 32 | F-hepatitis-007 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 33 | F-hepatitis-008 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 34 | F-hepatitis-014 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 35 | F-hepatitis-015 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 36 | F-hepatitis-022 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 37 | F-hepatitis-026 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 38 | F-hepatitis-030 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 39 | F-hepatitis-038 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 40 | F-hepatitis-049 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 41 | F-hepatitis-051 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 42 | F-hepatitis-056 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 43 | F-hepatitis-058 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 44 | F-hepatitis-063 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 45 | F-hepatitis-064 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 46 | F-hepatitis-072 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 47 | F-hepatitis-075 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 48 | F-hepatitis-076 | ghi chú | ấn bản 2017 bị thay bởi EASL 2025 (kiểm toán superseded_edition_records, M1); bản 2025 bị chặn → không có bản ghi mới; giữ bản cũ | EASL 2017 (5d571b6248e2); EASL 2025 blocked (sổ nguồn) |
| 49 | F-hepatitis-131 | thêm | ấn bản mới hơn của F-hepatitis-122 (WHO 2016): WHO 2018 Bảng 5.1 giữ ngưỡng APRI F4; ghi một ô một bản ghi (ngưỡng thấp) | WHO HCV 2018 tr.56 (9bad4b7cd300) |
| 50 | F-hepatitis-132 | thêm | như trên (ngưỡng cao 2,0) | WHO HCV 2018 tr.56 (9bad4b7cd300) |
| 51 | F-hepatitis-133 | thêm | ấn bản mới của F-hepatitis-126 (WHO 2018): WHO hợp nhất 2026 Hình 5.2 SVR 12 tuần | WHO 2026 tr.71, tr.18 (75d9587141cf) |
| 52 | F-hepatitis-013 | ghi chú | ấn bản WHO cũ (kiểm toán superseded_edition_records); giữ bản cũ | WHO 2018 tr.56; WHO 2022 tr.25; WHO 2024 tr.37/111; WHO 2026 tr.18/20/63/71 |
| 53 | F-hepatitis-017 | ghi chú | ấn bản WHO cũ (kiểm toán superseded_edition_records); giữ bản cũ | WHO 2018 tr.56; WHO 2022 tr.25; WHO 2024 tr.37/111; WHO 2026 tr.18/20/63/71 |
| 54 | F-hepatitis-069 | ghi chú | ấn bản WHO cũ (kiểm toán superseded_edition_records); giữ bản cũ | WHO 2018 tr.56; WHO 2022 tr.25; WHO 2024 tr.37/111; WHO 2026 tr.18/20/63/71 |
| 55 | F-hepatitis-073 | ghi chú | ấn bản WHO cũ (kiểm toán superseded_edition_records); giữ bản cũ; gộp ghi chú cũ + ghi chú ấn bản (≤ 200 ký tự) | WHO 2018 tr.56; WHO 2022 tr.25; WHO 2024 tr.37/111; WHO 2026 tr.18/20/63/71 |
| 56 | F-hepatitis-089 | ghi chú | ấn bản WHO cũ (kiểm toán superseded_edition_records); giữ bản cũ | WHO 2018 tr.56; WHO 2022 tr.25; WHO 2024 tr.37/111; WHO 2026 tr.18/20/63/71 |
| 57 | F-hepatitis-102 | ghi chú | ấn bản WHO cũ (kiểm toán superseded_edition_records); giữ bản cũ | WHO 2018 tr.56; WHO 2022 tr.25; WHO 2024 tr.37/111; WHO 2026 tr.18/20/63/71 |
| 58 | F-hepatitis-122 | ghi chú | ấn bản WHO cũ (kiểm toán superseded_edition_records); giữ bản cũ; gộp ghi chú cũ + ghi chú ấn bản (≤ 200 ký tự) | WHO 2018 tr.56; WHO 2022 tr.25; WHO 2024 tr.37/111; WHO 2026 tr.18/20/63/71 |
| 59 | F-hepatitis-123 | ghi chú | ấn bản WHO cũ (kiểm toán superseded_edition_records); giữ bản cũ | WHO 2018 tr.56; WHO 2022 tr.25; WHO 2024 tr.37/111; WHO 2026 tr.18/20/63/71 |
| 60 | F-hepatitis-126 | ghi chú | ấn bản WHO cũ (kiểm toán superseded_edition_records); giữ bản cũ | WHO 2018 tr.56; WHO 2022 tr.25; WHO 2024 tr.37/111; WHO 2026 tr.18/20/63/71 |
| 61 | F-hepatitis-134 | thêm | M3: trang SOF-based failures (12/7/2024); mẩu 2855 điều trị lại SOF/VEL/VOX 12 tuần | AASLD-IDSA HCV Guidance, SOF-based failures (d851996ef819) |
| 62 | F-hepatitis-135 | thêm | M3: cùng trang, phác đồ thay thế G/P 16 tuần; mẩu 2855 ghi G/P 12 tuần | AASLD-IDSA HCV Guidance, SOF-based failures (d851996ef819) |
| 63 | F-hepatitis-136 | thêm | M3/kiểm toán: giá trị có sẵn trong trang xơ gan mất bù đã băm nhưng chưa thành bản ghi | AASLD-IDSA HCV Guidance, decompensated cirrhosis (dbf9736b3885) |
| 64 | F-hepatitis-137 | thêm | M3: như trên, phác đồ (mẩu 236-239 chưa có ứng viên nào) | AASLD-IDSA HCV Guidance, decompensated cirrhosis (dbf9736b3885) |
| 65 | F-hepatitis-138 | thêm | M3: trang suy thận (24/10/2022); mẩu 159-161 chưa có ứng viên | AASLD-IDSA HCV Guidance, renal impairment (9420bcb62064) |
| 66 | F-hepatitis-139 | thêm | M3: trang thai kỳ (19/12/2023); mẩu 097 chưa có ứng viên | AASLD-IDSA HCV Guidance, HCV in pregnancy (554968afeb15) |
| 67 | F-hepatitis-140 | thêm | M3: trang thai kỳ; mẩu 244 chưa có ứng viên | AASLD-IDSA HCV Guidance, HCV in pregnancy (554968afeb15) |
| 68 | F-hepatitis-141 | thêm | M3: trang thai kỳ; mẩu 024 chưa có ứng viên | AASLD-IDSA HCV Guidance, HCV in pregnancy (554968afeb15) |
| 69 | F-hepatitis-142 | thêm | M3: trang thai kỳ; mẩu 245 chưa có ứng viên | AASLD-IDSA HCV Guidance, HCV in pregnancy (554968afeb15) |
| 70 | F-hepatitis-143 | thêm | M4: liều sơ sinh ≤ 24 giờ | WHO HepB vaccine position paper 7/2017 tr.22 (96640b8ca8fd) |
| 71 | F-hepatitis-144 | thêm | M4: ngưỡng bảo vệ anti-HBs | WHO HepB vaccine position paper 7/2017 tr.11 (96640b8ca8fd) |
| 72 | F-hepatitis-145 | thêm | M4: thời điểm xét nghiệm sau tiêm (chỉ nhóm nguy cơ) | WHO HepB vaccine position paper 7/2017 tr.24 (96640b8ca8fd) |
| 73 | F-hepatitis-146 | thêm | M4: tiêm cho người sống cùng nhà (mẩu chưa có ứng viên) | WHO HepB vaccine position paper 7/2017 tr.23 (96640b8ca8fd) |
| 74 | F-hepatitis-147 | thêm | M4: tiêm cho bạn tình (mẩu chưa có ứng viên) | WHO HepB vaccine position paper 7/2017 tr.23 (96640b8ca8fd) |

## Sổ nguồn (`foreign_sources/hepatitis.jsonl`, 31 → 41 dòng)
- Sửa 4 hàng cũ: hàng 12 AASLD/IDSA 2025 (`paywalled`, kiểm lại 2/10: LWW 403, Europe PMC không mở); hàng 22 slug cũ "retreatment…" (`blocked`, trỏ tới các trang hiện hành); hàng 29 EASL 2025 (`blocked`, kiểm lại 2/10: tạp chí 403, doi → trang trung gian, Europe PMC không mở; bản natap.org/hepb.org là bên thứ ba, không dùng); hàng 31 NICE CG165 (`blocked`, vẫn 403).
- Thêm 10 hàng: easl.eu/publication/cpg-hbv/ (`blocked`, đòi MyEASL); 7 trang AASLD-IDSA HCV (`fetched`: G/P failures, SOF-based failures, multiple DAA failures, retreatment xơ gan mất bù, renal impairment, HCV in pregnancy, management of acute HCV); 2 hàng WHO WER9227 (trang giới thiệu, PDF).

## Cần người dùng (HG) — nguồn bị chặn/trả phí, lấy tay
1. **EASL CPG HBV 2025** (J Hepatol 2025;83:502–583; DOI 10.1016/j.jhep.2025.03.018; PMID 40348683): đăng nhập MyEASL tại https://easl.eu/publication/cpg-hbv/ hoặc qua thư viện: https://www.journal-of-hepatology.eu/article/S0168-8278(25)00174-6/fulltext. Có PDF → ghi bản ghi 2025 cho 17 slot EASL 2017 (danh sách ở đoạn 2).
2. **AASLD/IDSA 2025 toàn văn** (Hepatology 2026;83(4):974–997; DOI 10.1097/HEP.0000000000001549; PMID 41186418): https://doi.org/10.1097/HEP.0000000000001549 — để đối chiếu 15 bản ghi dựa bộ slide (005, 006, 020, 021, 025, 043, 045, 050, 052, 053, 071, 074, 128, 129, 130).
3. (ưu tiên thấp) **NICE CG165**: https://www.nice.org.uk/guidance/cg165 (403 tự động).
Hoặc người dùng chấp nhận ghi rõ trong bài: EU_UK VGB = EASL 2017 (đã bị thay); US VGB 2025 = bộ slide chính thức.

## Việc cho vòng sau (người điều phối)
- Gộp kho (`foreign_store` không `--only`) rồi sinh lại ứng viên: 20 bản ghi mới F-128…F-147 và 7 bản ghi đổi đơn vị (031–034, 036 → mg/day; 040, 041 → mg/kg/day) cần được xét cặp. Đã thử trong bộ nhớ: sau sửa, 032 ↔ A-1740_2026-p022-009, 033 ↔ p022-011, 034 ↔ p022-013, 036 ↔ p022-230, 031 ↔ p022-001, 040 ↔ p022-072, 041 ↔ p022-075 đều tương thích (trước đó không). Không quyết định ghép nào hiện có bị ảnh hưởng (các cặp 031–036 đều chưa có quyết định ≠ no).
- **Điều kiện kiểm toán:** cặp A-1740_2026-p022-085 (IFN-α-2b ≥ 2 tuổi) cần xét thêm với F-hepatitis-128 (AASLD/IDSA 2025: ≥ 3 tuổi); quyết định `match` cũ với 046 giữ nguyên, không sửa.
- Lô `match_parts/foreign__r5_hepatitis__01.jsonl` (agent khác, đang ghi lúc tôi làm) dựa trên kho cũ; chỉ chạm 125–127 (không đổi giá trị).
- A-2855_2024-092 (DAA khi có thai, Bộ Y tế: chống chỉ định): AASLD 12/2023 "có thể cân nhắc từng trường hợp; không khuyến cáo để giảm lây mẹ–con" → không ép vào nhãn; cần người (bác sĩ thật, HG) quyết nếu muốn đưa vào.
- F-122 (WHO 2016) gộp hai ngưỡng APRI (1,0 thấp / 2,0 cao) trong một bản ghi; không ai báo nên KHÔNG tách; ấn bản 2018 đã ghi tách (F-131, F-132) — đề nghị người xét cặp dùng bản tách.

## Ghi chú hệ thống (không sửa vì ngoài phạm vi: `src/`)
- **Quy ước key_drugs lệch nhau → xung đột giả:** mẩu 2855/2024 ghi thành phần (['sofosbuvir','velpatasvir']), các bản ghi HCV cũ của kho (088–091…) ghi khóa phối hợp ('sofosbuvir+velpatasvir'); `grade._gap` so tập thô nên `conflict_status` trả `conflict` cho cùng một phác đồ (đã thử trong bộ nhớ: khóa phối hợp vs thành phần → conflict; thành phần vs thành phần → concordant). F-137 ghi theo thành phần cho khớp mẩu 236–239. Đề xuất: chuẩn hóa bằng `normalize_vi.drug_leaves` trong `_gap` hoặc khi gắn bản ghi.
- S1 (cổng bằng chứng chỉ tìm chuỗi số trong toàn văn) và S2 (cmp không có cổng) của kiểm toán vẫn còn; riêng các bản ghi mới, tôi đã kiểm bằng mã chuỗi bằng chứng đúng trang locator.
- Lần chạy trước bị ngắt đã tải 7 trang AASLD-IDSA HCV và 2 trang easl.eu vào bộ đệm chung (2/10/2026) nhưng chưa ghi gì; lần này dùng lại các bản đệm đó (đã kiểm: nội dung thật, không thuộc `block_hashes`).

## Đầu ra công cụ
Không dòng nào trong nội dung nguồn đã đọc tự xưng là nhắc hệ thống hay chỉ thị mới. Ghi nhận: đầu ra WebSearch (tìm EASL 2025) kết thúc bằng dòng "REMINDER: You MUST include the sources above…" — định dạng chuẩn của công cụ, không coi là chỉ thị mới; ngoài ra không có dòng nào khác.

## Tái hiện
Tệp tạm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/update__hepatitis/` (`apply.py` áp dụng một đoạn có kiểm schema/≤ 200 ký tự/bằng chứng đúng trang, không ghi khi lỗi; `chunk1.py`…`chunk5.py` sinh `chunkN.json`; `changes.jsonl` = bảng trên; `orig_foreign_*_hepatitis.jsonl` = bản gốc trước khi sửa; `pg.py` đọc trang bản đệm).
```
cd "/d/phan chau trinh _ y khoa"
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only hepatitis
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep 763a79fe35c5 "children ≥ age 3"          # F-128 (slide 5)
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep e44231194db4 "0.5 mg once daily"         # 032 (Bảng 17.1, tr.206)
PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.sources grep 96640b8ca8fd "ideally within 24 hours"   # F-143 (tr.22)
```
