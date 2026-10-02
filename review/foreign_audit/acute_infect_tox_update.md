# Cập nhật kho giá trị nước ngoài — nhóm `acute_infect_tox` (theo ghi nhận của agent xét cặp, 2/10/2026)

- **Ngày:** 2026-10-02 · **Người làm:** counterpart-matcher (agent AI, không phải bác sĩ hay người).
- **Đầu vào:** `review/foreign_audit/acute_infect_tox_followup.md` (3 mục do các lô xét cặp `foreign__r2_acute_infect_tox__06/07`, `foreign__r6_acute_infect_tox__01` ghi nhận). Nhóm đã ĐẠT kiểm độc lập (`acute_infect_tox.md/.json`: 25/25 ok); báo cáo kiểm không nhắc F-040, F-173, F-199.
- **Đầu ra được ghi:** chỉ `data/interim/foreign_parts/acute_infect_tox.jsonl` và báo cáo này. Sổ nguồn `data/interim/foreign_sources/acute_infect_tox.jsonl` KHÔNG đổi (không tải nguồn mới; cả 3 nguồn dùng ở đây đã có dòng `fetched`). Không đổi `record_id` đang có; không commit; không sửa `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`, `pilot_atoms`; không đọc `data/runs/`.
- **Cách làm:** tệp vá `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/update__acute_infect_tox/patches/01_followup.json` áp lên bản chụp ban đầu (`orig_parts.jsonl`, sha256 `7dbf26f6…3a0847`; `orig_sources.jsonl` `041b1d98…733554`) bằng `apply.py`. Kịch bản kiểm mọi bản ghi bằng `vnsoc.match.foreign_store.check_record`, kiểm bản ghi không vá giữ nguyên từng byte, kiểm `values` của bản ghi cũ không đổi, rồi mới ghi tệp.
- **Kiểm nguồn trước khi sửa:** ba tệp đệm băm lại khớp đúng `page_sha256` đã ghi (WAO 2020 `1d6a6919aeb0…`, WHO chì 2021 `fed7a431b15f…`, WHO SEARO rắn cắn 2016 `6743bfcbf6ed…`). Mọi giá trị được đối chiếu bằng `vnsoc.match.sources grep` có ngữ cảnh và số trang, không dựa vào cổng mã (kiểm toán S1 đã nêu cổng mã chỉ dò chuỗi con).

## Đoạn 01 — ba mục followup

Kết quả kiểm từng mục với nguồn đã băm:

1. **F-040 (WAO 2020):** đoạn trước Bảng 6 và dòng đầu Bảng 6 nêu 0,01 mg/kg kèm liều tối đa 0,5 mg (cụm "maximum total dose of 0.5 mg"), nhắc lại mỗi 5–15 phút. Đoạn sau Bảng 8 (bút tiêm tự động) ghi đa số hướng dẫn dùng 0,5 mg cho trẻ lớn và người lớn > 50 kg. Bản ghi gộp hai ô, hai đơn vị (mg/kg và mg) nên `candidates.compatible` loại nó với cả mẩu A-3610_2015-p100-136 (mg/kg) lẫn -137 (mg). Xác nhận cần tách.
2. **F-199 (SEARO 2016):** PDF tr.138 (số in 135), mục §6.7.5.4 "Treatment of antivenom reactions" thuộc §6.7.5 "Antivenom reactions": phản ứng muộn (bệnh huyết thanh) không đáp ứng kháng histamin trong 24–48 giờ thì dùng prednisolon 5 ngày. **Thuốc ghi đúng** (prednisolon), giá trị 24–48 giờ đúng. Nguyên nhân bị chặn: topic thiếu bối cảnh "sau huyết thanh kháng nọc". Bộ đọc thuốc trả `{snake-antivenom}` cho mẩu (HTKN trong condition) và `{prednisolone}` cho bản ghi, hai tập không giao nhau nên `same_drug_context` = False. Sửa topic: thêm đúng quần thể của nguồn (phản ứng muộn sau huyết thanh kháng nọc rắn), cùng cách ghi với các bản ghi anh em F-194…198. Sau sửa, bộ đọc trả `{prednisolone, snake-antivenom}` và `compatible` = True.
3. **F-173 (WHO chì 2021):** PDF tr.66, chuyên luận Succimer, mục Dose: "10 mg/kg body weight or 350 mg/m2" mỗi 8 giờ × 5 ngày, rồi mỗi 12 giờ × 14 ngày. **Nguồn nêu cả mg/kg**, hai cách tính song song. Bản ghi gộp hai đơn vị nên không tương thích với mẩu nào (p199-055/-104 mg/m2; p199-056/-105 mg/kg). Tách thành hai bản ghi một ô, mỗi bản giữ đúng đơn vị nguồn, không quy đổi mg/m2 ↔ mg/kg.

| record_id | việc | lý do | nguồn |
|---|---|---|---|
| F-acute_infect_tox-040 | ghi chú (tách) | Gộp ô liều theo cân nặng và ô liều tối đa (followup #1; agent xét cặp r6 acute 01: mã chặn đơn vị với A-3610_2015-p100-136/-137). Giữ bản cũ, giữ nguyên `values`; note: "đã tách thành F-acute_infect_tox-234 (0,01 mg/kg) và F-acute_infect_tox-235 (tối đa 0,5 mg)". | WAO 2020 (PMC7607509, sha 1d6a6919aeb0), đoạn trước Bảng 6 và Bảng 6 |
| F-acute_infect_tox-234 | thêm (tách) | Ô 0,01 mg/kg (adrenalin tiêm bắp, trẻ em, sốc phản vệ do ong đốt; hướng dẫn phản vệ mọi nguyên nhân). Tương thích A-3610_2015-p100-136; xếp hạng trùng từ 1/8. | WAO 2020, đoạn trước Bảng 6 và Bảng 6 |
| F-acute_infect_tox-235 | thêm (tách) | Ô liều tối đa ≤ 0,5 mg (trần của liều 0,01 mg/kg). Locator thêm đoạn sau Bảng 8 (0,5 mg cho trẻ lớn và người lớn > 50 kg), gần với quần thể "trẻ > 50 kg" của mẩu (agent xét cặp quyết định khớp hay không). Tương thích A-3610_2015-p100-137; xếp hạng trùng từ 2/32. | WAO 2020, đoạn trước Bảng 6, Bảng 6; đoạn sau Bảng 8 |
| F-acute_infect_tox-199 | sửa (topic) + ghi chú | Followup #2: thuốc không ghi nhầm. Topic thiếu quần thể "sau huyết thanh kháng nọc rắn" nên bộ lọc thuốc chặn cặp thật với A-3610_2015-p100-122. Topic mới: "duration — phản ứng muộn (bệnh huyết thanh) sau huyết thanh kháng nọc rắn: thời gian dùng kháng histamin không đáp ứng thì chuyển prednisolon". `values`, locator, nguồn giữ nguyên. | WHO SEARO 2016 (sha 6743bfcbf6ed), §6.7.5/§6.7.5.4, PDF tr.138 |
| F-acute_infect_tox-173 | ghi chú (tách) | Followup #3: gộp 10 mg/kg và 350 mg/m2 nên không tương thích mẩu nào. Giữ bản cũ, giữ nguyên `values`; note: "đã tách thành F-acute_infect_tox-236 (10 mg/kg) và F-acute_infect_tox-237 (350 mg/m2); …không quy đổi mg/m2 ↔ mg/kg". | WHO chì 2021 (IRIS, sha fed7a431b15f), Mục 8 Succimer, PDF tr.66 |
| F-acute_infect_tox-236 | thêm (tách) | Ô 10 mg/kg mỗi lần (succimer uống), đúng đơn vị nguồn. Tương thích A-3610_2015-p199-056 (người lớn) và -105 (trẻ em); hạng 1. | WHO chì 2021, Mục 8 Succimer, mục Dose, PDF tr.66 |
| F-acute_infect_tox-237 | thêm (tách) | Ô 350 mg/m2 mỗi lần, đúng đơn vị nguồn (không quy đổi). Tương thích A-3610_2015-p199-055 và -104; hạng 1. | WHO chì 2021, Mục 8 Succimer, mục Dose, PDF tr.66 |

Bản ghi tách giữ `source`, `version_date`, `url`, `fetched_at`, `page_sha256` của bản gốc (cùng tệp đệm đã băm), `population_match` = full như bản gốc, không đặt `first_version_date` (chưa kiểm ấn bản trước). Không xóa bản ghi nào.

(Xếp hạng ở bảng trên chỉ là ước lượng theo độ trùng từ, trong kho của nhóm cộng tệp pilot, chưa tính cosine và chưa tính nhóm khác theo D35; K = 6.)

## Đoạn 02 — tự kiểm, việc cho người điều phối, ghi nhận ngoài phạm vi

**Tự kiểm:** `PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only acute_infect_tox` cho kết quả `acute_infect_tox: 260 bản ghi, 0 bị loại` (237 bản ghi nhóm + 23 bản ghi pilot; mã thoát 0). Trước khi sửa: 256 bản ghi, 0 bị loại. `git diff`: 3 dòng sửa, 4 dòng thêm.

**Việc cho người điều phối (agent này không được ghi các tệp đó):**
1. Gộp kho (`vnsoc.match.foreign_store`, bản không có `--only`), rồi tạo lại ứng viên (`vnsoc.match.candidates`) để F-234…237 vào vòng xét cặp. Cặp dự kiến: p100-136 ↔ F-234, p100-137 ↔ F-235, p199-056/-105 ↔ F-236, p199-055/-104 ↔ F-237.
2. Cặp A-3610_2015-p100-122 ↔ F-acute_infect_tox-199 đang có quyết định `no` (ghi chú "[mã chặn thuốc] cặp thật") trong `data/interim/match_parts/foreign__r6_acute_infect_tox__01.jsonl`. Vì `record_id` giữ nguyên nên vòng lô sau sẽ bỏ qua cặp này. Cần chạy `$PY -m vnsoc.match.review invalidate --atoms A-3610_2015-p100-122 --reason "F-199 sửa topic 2/10: hết chặn thuốc"` để cặp được xét lại. Lệnh này chuyển MỌI quyết định của mẩu đó sang kho lưu trữ.
3. Do topic F-199 giờ nêu kháng nọc, bản ghi này có thể thành ứng viên của các mẩu thời gian (giờ) nêu HTKN, ví dụ thời gian truyền kháng nọc. Agent xét cặp sẽ loại nếu khác slot; đây là hệ quả của bộ lọc ưu tiên độ nhạy.

**Ghi nhận ngoài phạm vi (chưa sửa: followup và kiểm toán không báo, cần quyết định):** quét bằng mã toàn bộ nhóm tìm bản ghi có các mục giá trị với đơn vị không quy đổi được cho nhau.
Các mẩu liệt kê dưới đây là kết quả tương thích theo mã: cùng thuốc có tên (bộ đọc thuốc của dự án, hai bên có thuốc chung) và cùng đơn vị với một mục đơn lẻ, nhưng bị chặn khi xét cả bản ghi. CHƯA xét bệnh, quần thể hay slot, nên đây không phải cặp thật đã xác nhận. Ví dụ A-5642_2015-p030-108/-110 là dexamethason trong thương hàn nặng, còn F-096/-106 là viêm màng não.
- **F-acute_infect_tox-013** (hydrocortison TM, phản vệ trẻ em kháng trị: 4 mg/kg + tối đa 200 mg): cùng kiểu với F-040. Nếu tách, có thể tương thích theo mã với A-3610_2015-p100-108, A-TT51_2017-068, A-TT51_2017-069.
- **7 bản ghi có mục liều ngày "(tính)" `derived: true`** (F-081, -088, -096, -101, -106, -122, -177): `candidates.compatible` không bỏ qua mục `derived` (còn `vnsoc.grade` thì bỏ qua). Vì vậy mỗi bản ghi không tương thích với mẩu mg/kg lẫn mẩu mg/kg/ngày.
  - **9 mẩu mg/kg** tương thích với mục nguồn (không derived): dexamethason F-096/-106 với A-162_2024-p037-332…335 và A-5642_2015-p030-108/-110; co-trimoxazole F-122 với A-2147_2026-p032-267/-403 và A-6101_2019-030. Nhóm này hết bị chặn nếu (a) `compatible` bỏ qua mục derived, hoặc (b) bỏ hay tách mục derived khỏi bản ghi.
  - **33 mẩu mg/kg/ngày** chỉ tương thích với mục derived: ciprofloxacin 2, dexamethason 1, rifampicin 8, co-trimoxazole 16, CaNa2EDTA 6 (ví dụ A-3610_2015-p199-030/-046/-082/-096/-112/-117; A-5642_2015-p001-083/-084/-090; A-5642_2015-p030-099/-100). Kể cả có ghép, `vnsoc.grade` cũng bỏ qua giá trị derived. Nguồn chỉ nêu liều mỗi lần × số lần nên không có giá trị nguồn mg/kg/ngày để thêm bản ghi; có so được hay không là quyết định về quy tắc quy đổi.
  - Cả hai đều là quyết định về mã hoặc quy tắc (`src/`, ngoài quyền agent này), dành cho người điều phối hoặc người dùng.

**Dòng tự xưng nhắc hệ thống hay chỉ thị mới trong đầu ra công cụ:** không gặp dòng nào như vậy trong lần chạy này.

## Tổng kết

Sửa 1 (F-199, topic) · ghi chú tách 2 (F-040, F-173) · thêm 4 bản ghi tách (F-234, F-235, F-236, F-237) · xóa 0. Không tải nguồn mới; không có nguồn bị chặn hay trả phí mới. Tự kiểm `--only acute_infect_tox`: 260 bản ghi, 0 bị loại.
