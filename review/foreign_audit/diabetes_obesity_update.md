# Cập nhật kho giá trị nước ngoài theo kiểm độc lập — nhóm `diabetes_obesity`

- **Ngày:** 2026-10-02 · **Người làm:** agent AI (counterpart-matcher), không phải bác sĩ hay người. Đầu vào: `review/foreign_audit/diabetes_obesity.json` + `.md` bản cuối (commit 436d921; JSON sha `7f94e5fd…`, MD sha `77a4ba9a…`; KHÔNG ĐẠT, sửa được: 0 error, 25/135 cần sửa, thiếu sổ nguồn, thiếu nguồn chủ chốt M1–M11).
- **Trạng thái:** XONG — 9/9 đoạn đã ghi.
- **Tệp đã ghi:** `data/interim/foreign_parts/diabetes_obesity.jsonl` (344 bản ghi, trước: 135; sha256 `67cb7bd160dd5513…`; bản gốc `f368589c19a52c33…`), `data/interim/foreign_sources/diabetes_obesity.jsonl` (80 dòng, trước: không tồn tại; sha256 `48d5751d1f06bcb6…`). Giữ nguyên record_id và thứ tự của 135 bản ghi cũ; không xóa bản ghi nào; không đụng `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`, `pilot_atoms`, tệp `pilot__diabetes_obesity.jsonl`; không đọc `data/runs/`; không commit.
- **Bản ghi theo hệ:** {'EU_UK': 86, 'OTHER': 30, 'US': 157, 'WHO_global': 71}. **Sổ nguồn theo trạng thái:** {'blocked': 4, 'fetched': 75, 'not_found': 1}.
- **Đếm việc (từ so sánh dữ liệu với bản gốc):** sửa 26 bản ghi · xóa 0 · thêm 209 · tách 0 · chỉ ghi chú 19.
- **Tự kiểm:** `PYTHONUTF8=1 .venv/Scripts/python -m vnsoc.match.foreign_store --only diabetes_obesity` → **358 bản ghi (344 + 14 pilot__diabetes_obesity), 0 bị loại** (exit 0, chạy sau khi ghi đoạn 9); `python -m vnsoc.schemas foreign data/interim/foreign_parts/diabetes_obesity.jsonl` → OK 344 dòng. Cổng có kiểm đơn vị không chuẩn (0 bản ghi bị chặn). Không bản ghi nhóm nào còn dựa vào bộ slide pptx (mọi bản ghi ADA lấy theo toàn văn PMC, cổng đọc được); riêng 'qua cổng' không phải bằng chứng đầy đủ (cổng chỉ tìm chuỗi số trong toàn văn) — bằng chứng chính là bước kiểm chuỗi chứa đúng số (đúng trang PDF khi có) của tác vụ này.
- **Bằng chứng bản ghi mới:** mỗi bản ghi mới có chuỗi bằng chứng (chứa đúng các số đã ghi) được mã tìm thấy trong bản đệm đã băm (đúng trang PDF khi ghi trang); bộ slide ADA 2026 (pptx) chỉ dùng đối chiếu tạm khi PMC bị chặn, 0 bản ghi cuối dùng nó. Không lưu đoạn văn; mọi trường chữ ≤ 200 ký tự.

## Đoạn 1 — sửa lỗi kiểm toán (bản ghi cần sửa) và lưu ý nhỏ
- **HEARTS-D 2020 (15 bản ghi: 004, 005, 021, 022, 027, 041, 042, 049, 050, 051, 057, 058, 064, 068, 069):** version_date `2020-04-08` → `2020-04-22` (trang who.int/publications/i/item/who-ucn-ncd-20.1, băm `cf0b2827…`, mở 2/10/2026: '22 April 2020'; PDF đã băm chỉ ghi '© World Health Organization 2020' ở tr. PDF 4). Giá trị, đơn vị, trang giữ nguyên.
- **USPSTF 2018 (117–120):** locator 'Practice Considerations' (0 lần trong trang đã băm `c3f82109…`) → 'Clinical Considerations — Patient Population Under Consideration' (có trong trang). Giá trị giữ nguyên.
- **ASMBS/IFSO 2022 (121, 136, 138):** cmp `>` → `>=`, chữ '>' → '≥'. XML Europe PMC thô (`6d495c7b…`) viết `BMI <underline>&gt;</underline>25/27.5/35 kg/m2` — tức ký hiệu ≥ của tạp chí; cùng ký hiệu dùng cho tiêu chí NIH 1991 (≥40 hoặc ≥35 kèm bệnh). Ở biên 25/27,5/35, '>' và '≥' cho kết quả khác nên đây là sửa giá trị (cmp).
- **F-156 (orlistat khi mang thai):** locator tách hai vị trí, note nêu rõ SmPC 4.6 chỉ ghi 'thận trọng' còn tờ hướng dẫn sử dụng (cùng PDF thông tin sản phẩm, tr. PDF 23) ghi 'không khuyến cáo'; population_match → `partial`. Nhãn `not_indicated` giữ (dựa vào tờ HDSD, đúng từ vựng của mẩu 2892/2022).
- **Lưu ý nhỏ đã áp:** F-006 locator đúng tiêu đề Table 2.1 ('Criteria for the diagnosis of diabetes in nonpregnant individuals'); F-044 locator nêu tiểu mục 'Glucose-Lowering Therapy for People With Chronic Kidney Disease'; F-160 version_date `2024` → `2024-06-18` (ngày trên trang đã băm); F-140 note nêu ngày phiên bản lấy từ trang EPAR (băm `ba0873ec…`).
- **Không tách F-131** (ngưỡng ĐTĐ >3% chỉ ở note): Bộ Y tế 2892/2022 không có ô riêng cho người ĐTĐ (mẩu -042 là ≥5% chung); ghi lý do trong note.
- Ghi chú: các sửa F-128, F-129 (ấn bản EASO) nằm ở đoạn 3 cùng bản ghi EASO 2024 mới.

## Đoạn 2 — dựng sổ nguồn của nhóm (S1)
- Sổ nguồn trước đây **không tồn tại** (S1). Dựng `data/interim/foreign_sources/diabetes_obesity.jsonl` theo định dạng của các nhóm khác (system, source, version_date, url, page_sha256, status, note). Dòng cho nguồn có bản ghi được sinh từ bản ghi cuối cùng (đếm số bản ghi chính xác), kèm ghi chú tình trạng hiện hành đã kiểm trong trang đã băm.
- Thêm 4 nguồn của tệp pilot (bộ slide ADA 2026, ADA/EASD 2018, WHO fact sheet Hypertension, WPRO 2000), 10 trang phụ trợ đã băm dùng làm bằng chứng ngày/tình trạng, 9 dòng cho các chương ADA 2026 trên PMC (ban đầu trả trang chống bot/reCAPTCHA, doi → diabetesjournals.org 403, Europe PMC không mở toàn văn; **tải lại được trong ngày 2/10/2026** → `fetched`) và 3 dòng `blocked` NICE NG28/NG3/NG246 (403, thử lại 2/10/2026) kèm URL để người dùng lấy tay.
- Phát hiện khi dựng sổ: 7 mục chỉ mục bản đệm của PMC (§5, §6, §10, §11, §15 và khóa URL gốc của §8, §9; §4/§7/§14/§16 không có trong chỉ mục) là trang chống bot 131 ký tự, mỗi trang một băm khác nhau nên `block_hashes()` (chỉ bắt băm trùng ở ≥ 2 URL) không nhận ra. Không bản ghi nào dùng các băm này (đã kiểm). Bộ slide pptx cũng được cổng đọc như nhị phân (chuỗi số 'có mặt' ngẫu nhiên). Đề xuất cho người điều phối: coi văn bản < 500 ký tự là trang chặn, và trích chữ pptx bằng zip/XML trong `sources._to_text` (ngoài phạm vi ghi của tác vụ này).

## Đoạn 3 — ấn bản bị thay / đang cập nhật (EASO 2015→2024, SIGN 116, KDIGO 2022, WHO 2013, USPSTF 2018, ADA chuẩn sống)
- **EASO 2015 → khung EASO 2024 (M9):** tải trang nature.com của Nat Med 2024;30:2395–2399 (đăng 05/7/2024, truy cập mở, băm `9460824d…`). Thêm **F-diabetes_obesity-163**: tuyên bố 18 — cân nhắc thuốc khi BMI ≥25 kg/m2 kèm WHtR >0,5 và có biến chứng/suy giảm (population_match `partial`). Giữ F-128 (BMI ≥30) và F-129 (BMI ≥27 kèm bệnh) cho phân tích phiên bản, ghi note ấn bản cũ.
- F-122, F-123 (vòng bụng Europid 94/80 cm): ghi note khung 2024 chẩn đoán bằng WHtR thay vòng bụng. F-125: khung 2024 không nêu vị trí đo. F-126, F-127, F-130, F-131: đã tìm trong 3 trang khung EASO (2024, 2025 đăng 02/10/2025, cập nhật 2026 đăng 13/5/2026) — không có giá trị tương ứng (không có '3 months', '12 weeks', '5%', '15%'), chỉ ghi note.
- **SIGN 116 (060, 090, 091, 092, 102):** ghi note banner 'some recommendations may be out of date' (trang SIGN băm `51933e31…`); phần dược lý ĐTĐ típ 2 thuộc SIGN 154 (2017), không đụng 5 bản ghi này (huyết áp, tiêu chí và thuốc ĐTĐ thai kỳ). Nguồn Anh hiện hành NICE NG28/NG3 bị chặn → sổ nguồn `blocked`.
- **Đang cập nhật (chưa có ấn bản thay):** KDIGO 2022 (045, 046 — trang kdigo.org: 2022 'remains the current published' và dự thảo 2026 đã lấy ý kiến), WHO 2013 (082, 083; F-081 đã có note — tin WHO 25/9/2026: bản mới ra trong 2026, họp nhóm soạn 20–24/10/2026), USPSTF 2018 (117–120 — trang ghi 'update in progress'). Chỉ ghi note, giữ giá trị.
- **ADA 2026 (36 bản ghi, chuẩn sống — S7):** giữ version_date `2026-01-01` (Europe PMC ghi ngày công bố đầu 2026-01-01; PMC ghi online 2025 Dec 8 — cả hai đã kiểm); ghi tình trạng 'chuẩn sống, kiểm Living Standards Updates trước 15/10/2026' ở các dòng ADA của sổ nguồn thay vì lặp 36 note giống nhau.

## Đoạn 4 — ADA Standards of Care 2026 (M4): chương còn thiếu (bộ slide) và chương đã có toàn văn
- **(a) Chương ADA 2026 còn thiếu (§5, §6, §7, §10, §11, §15, §16) — 58 bản ghi mới từ toàn văn PMC**: các trang PMC này trả trang chống bot/reCAPTCHA ở lần tải 27/9 và đầu ngày 2/10 (bản đệm 131 ký tự), doi dẫn tới diabetesjournals.org 403, Europe PMC không mở toàn văn; trong lúc đó chữ khuyến cáo được đối chiếu với bộ slide chính thức (pptx `034f66ea…`, giải nén XML). Tải lại PMC trong ngày 2/10/2026 thành công cho cả 9 chương (§4, §5, §6, §7, §10, §11, §14, §15, §16) → mọi bản ghi lấy theo toàn văn PMC (cổng mã đọc được); dự phòng bằng bộ slide còn lại: 0 bản ghi.
- **(b) Chương ADA có toàn văn trong bản đệm (§2, §9, §12, §13) — 33 bản ghi mới** cho các mẩu trước đây 0 ứng viên: NPDNG 75 g, chiến lược một/hai bước, tầm soát đại trà 24–28 tuần, NPDNG sau sinh 4–12 tuần, định nghĩa ĐTĐ thai kỳ (hai bộ nhãn của 5481/2020 và 1470/2024 → hai bản ghi), HDL <35 / TG >250 (Bảng 2.5); khám mắt, thần kinh, bàn chân (§12); chỉnh liều GLP-1 RA/linagliptin, TZD khi suy tim, metformin eGFR <30 và cách giảm tác dụng phụ (Bảng 9.2); sulfonylurea/glyburide ở người cao tuổi (§13).
- Mỗi bản ghi mới được kiểm bằng mã `candidates.compatible()` với các mẩu đích ghi trong cột lý do. Nhãn `cat` dùng đúng từ vựng `cat_options` của mẩu; khi hai văn bản Bộ Y tế dùng hai bộ nhãn khác nhau cho cùng ý (định nghĩa ĐTĐ thai kỳ) thì tách hai bản ghi để không tạo xung đột giả. Nhiều lựa chọn của nguồn (một/hai bước; lối sống và/hoặc metformin; MDI hoặc bơm) ghi thành nhiều ValueItem.
- Bảng của các chương này (Table 6.3 mục tiêu glucose, tiêu chuẩn DKA/HHS ở §16, Table 4.3 vắc xin) chỉ có chữ sau khi tải lại PMC — thêm ở đoạn 9. Không ghi: ngưỡng UACR cho SGLT2i (không có trong chữ khuyến cáo).
- Ở lần ghi đầu (khi chỉ có bộ slide), 5 bản ghi bị cổng loại vì pptx đọc như nhị phân (đích HA <130/80, ezetimibe, aspirin, clopidogrel, insulin ưu tiên ở ĐTĐ thai kỳ) và đã bỏ; sau khi tải lại PMC, chúng được thêm lại từ toàn văn ở đoạn 9 (record_id mới, để không đổi mã các bản ghi đã ghi).

## Đoạn 5 — WHO WPRO 2000 (M5): BMI và vòng bụng người châu Á
- **WPRO 2000 (IRIS 10665/206936, băm `b1188634…`) là PDF quét 56 trang không có lớp chữ**: bản đệm chỉ có dấu trang, bitstream TEXT của IRIS chỉ 56 byte (không OCR). Đã xem ảnh trang: Bảng 2.2 (tr. PDF 19, trang in 18) thiếu cân <18,5; bình thường 18,5–22,9; thừa cân ≥23 gồm nguy cơ 23–24,9, béo phì I 25–29,9, béo phì II ≥30; Bảng 2.3 (tr. PDF 21, trang in 20) vòng bụng ≥90 cm (nam), ≥80 cm (nữ); đo giữa bờ dưới xương sườn cuối và mào chậu — **trùng từng giá trị với 7 mẩu 2892/2022 (001–007)**.
- **KHÔNG thêm bản ghi WPRO 2000**: cổng mã không kiểm được bất kỳ giá trị nào trên bản quét (số ≤ 56 chỉ 'qua' nhờ dấu `[[page N]]`, các số 18,5/22,9/24,9/29,9/90/80 bị loại). Ghi nhận ở sổ nguồn và mục 'Cần người kiểm' để người dùng/điều phối quyết định cách ghi bằng chứng cho PDF quét (ví dụ: lớp OCR có băm riêng + người xác nhận ảnh trang).
- **Thay thế có lớp chữ cho vòng bụng:** thêm 2 bản ghi (hệ `OTHER`, IDF) từ Bảng 5.2 của báo cáo WHO 2011 về vòng bụng (đã có trong bản đệm, có lớp chữ): người Nam Á/Trung Quốc/Nhật nam >90 cm, nữ >80 cm (bảng in '>' — đã xem ảnh trang), mẩu đích 2892-006/007. Ghi rõ là WHO dẫn lại tiêu chí IDF (Zimmet & Alberti 2006), không phải ngưỡng WHO khuyến cáo.
- **BMI người châu Á:** không có nguồn có lớp chữ trong phạm vi truy cập: báo cáo chuyên gia WHO 2004 (Lancet; điểm 23/27,5) — thelancet.com 403, doi dẫn tới trang trung gian → sổ nguồn `blocked`; ADA §8 chỉ có ≥27,5 cho phẫu thuật (đã có F-135). Không thêm bản ghi BMI châu Á.

## Đoạn 6 — IDF 2025 (M6) và nguồn WHO/IDF khác
- **IDF 2025 (M6):** tải `https://idf.org/media/uploads/2025/05/IDF_Rec_2025.pdf` (112 trang, sha `767fc7e5…` khớp kiểm toán). Thêm 15 bản ghi hệ `OTHER`: HbA1c <7,0%; mục tiêu SMBG lúc đói/trước ăn 70–144 mg/dL và sau ăn 70–144 (ưu tiên)/70–160 (chấp nhận); đo HA mỗi lần khám, đích <130/80; ACEi/ARB khi UACR tăng; không phối hợp ACEi + ARB; LDL <70 (tiên phát)/<55 mg/dL (thứ phát); UACR ≥30 mg/g; tầm soát thận hằng năm từ khi chẩn đoán; metformin đơn trị đầu tay; ≥150 phút/tuần; glibenclamide không phù hợp >60 tuổi (chú thích WHO EML 2023).
- **WHO HEARTS-D 2020 (đã băm, có lớp chữ) — 22 bản ghi mới** cho mẩu chưa có ứng viên đúng slot: xử trí hạ glucose (15–20 g, nhắc lại, bữa nhẹ, glucose 50% 20–50 mL, glucagon tiêm bắp), đo HA mỗi lần khám, aspirin chỉ dự phòng thứ phát (75–100 mg/ngày; không dự phòng tiên phát — đối chiếu mẩu 'có thể cân nhắc' ở nguy cơ cao), tầm soát võng mạc khi chẩn đoán, glibenclamide ≥60 tuổi, chống chỉ định metformin (eGFR <30, suy tim cấp, suy hô hấp), mục tiêu FPG ≤126 / sau ăn ≤160 mg/dL khi không có HbA1c, ngưỡng glucose DKA ≥13,9 mmol/L (250 mg/dL) và HHS ≥33,3 mmol/L (600 mg/dL), monofilament 10 g, NPH lúc đi ngủ, gliclazide 80 mg/ngày, giảm 1–2 đơn vị insulin khi hạ glucose.
- **WHO/IDF 2006 — 2 bản ghi**: glucose huyết tương tĩnh mạch là chuẩn (Khuyến cáo 5) và tải 75 g.

## Đoạn 7 — EMA SmPC thuốc ĐTĐ (M8)
- **EMA SmPC (M8):** tải 14 PDF thông tin sản phẩm (Januvia, Onglyza, Trajenta, Galvus, Forxiga, Jardiance, Actos, NovoNorm, Lantus, Levemir, Tresiba, Insulatard, Actrapid, Ogluo) và 14 trang EPAR (ngày 'Last updated' của Product Information = version_date). Thêm 49 bản ghi hệ `EU_UK` (theo thuốc: {'januvia': 4, 'onglyza': 4, 'trajenta': 3, 'galvus': 3, 'forxiga': 6, 'jardiance': 3, 'actos': 9, 'novonorm': 2, 'victoza': 4, 'lantus': 3, 'levemir': 2, 'tresiba': 3, 'actrapid': 2, 'ogluo': 1}), phần lớn cho các mẩu liều/chỉnh liều 5481/2020 trước đây 0 ứng viên. Victoza (đã có trong bản đệm) cho chỉnh liều liraglutide theo tuổi, thận, gan và thời gian liều khởi đầu.
- Khác biệt đáng chú ý ghi trung thực: sitagliptin 50 mg ở GFR 30–<45 (Bộ Y tế 30–50); saxagliptin giảm liều ở GFR <45 (Bộ Y tế <50); vildagliptin không dùng khi ALT/AST >3 lần ULN (Bộ Y tế 2,5); glargine/degludec 'có thể cân nhắc khi mang thai' (Bộ Y tế: chưa được chấp thuận); bảo quản insulin người khi đang dùng: lọ dưới 25°C, bút dưới 30°C; glucagon 1 mg tiêm dưới da (Ogluo).
- Không ghi: Onglyza với thuốc ức chế CYP3A4 mạnh (SmPC EU không đổi liều — không có giá trị cho ô 2,5 mg); thời gian bảo quản 4–6 tuần so với ô '1 tháng' (đổi tuần↔tháng gây lệch giả do làm tròn); số mũi NPH (SmPC: 'một hoặc vài mũi', không có số); liều repaglinide mỗi ngày (SmPC: tối đa 4 mg/lần, 16 mg/ngày — ô Bộ Y tế ghi '0,5–4 mg/ngày', nghĩa không rõ).

## Đoạn 8 — NICE (M1–M3, bị chặn), WHO EML (M7), WHO 2023 (M10), WHO béo phì trẻ em (M11), 2 slot từ nguồn đã băm
- **NICE NG28, NG3, NG246 (M1–M3):** thử lại 2/10/2026 — nice.org.uk trả 403 cho công cụ dự án → 3 dòng `blocked` trong sổ nguồn kèm URL (đoạn 2). Không thêm bản ghi NICE nào (không đọc được trang); không dùng tài liệu thứ cấp thay thế.
- **M10 (WHO 2023):** tải hai hướng dẫn gốc từ IRIS (chất béo tổng 10665/370421; carbohydrate 10665/370420, cùng 5/7/2023) và thêm 2 bản ghi: chất béo tổng ≤30% năng lượng; chất xơ tự nhiên ≥25 g/ngày (người lớn). Giá trị trùng fact sheet Healthy diet (F-076, F-079) — nay có nguồn gốc chính.
- **M7 (WHO EML 2025):** chỉ mở được trang tin 5/9/2025 (ghi sổ nguồn, 0 bản ghi). **M11:** hướng dẫn béo phì trẻ em của WHO ra mắt 7/10/2026 → sổ nguồn `not_found` kèm trang sự kiện; cần kiểm lại trước 15/10/2026.
- Thêm 2 slot từ nguồn đã băm: insulin là thuốc hàng thứ ba sau metformin + sulfonylurea (HEARTS-D tr.15; mẩu 5481 p053-242) và orlistat 3 lần/ngày, mỗi bữa chính (Xenical SmPC 4.2; mẩu 2892-048/100, trước đây 0 ứng viên).

## Đoạn 9 — ADA 2026 từ toàn văn PMC tải lại được (bảng 6.3, 16.1, 4.3; bản ghi bị bỏ trước đó); đối chiếu mục kiểm toán; tự kiểm
- Tải lại PMC thành công (2/10/2026) → thêm 22 bản ghi ADA từ toàn văn: 5 bản ghi bị bỏ ở lần ghi đầu (đích HA <130/80; ezetimibe; aspirin; clopidogrel; insulin ưu tiên ở ĐTĐ thai kỳ), Bảng 6.3 (glucose trước ăn 80–130, đỉnh sau ăn <180 mg/dL), 15 g glucose ban đầu, định nghĩa THA ≥130/80, Bảng 16.1 tiêu chuẩn DKA/HHS (glucose DKA ≥200 mg/dL, pH <7,3, HCO3 <18; HHS ≥600 mg/dL, áp lực thẩm thấu hiệu dụng >300/toàn phần >320, pH ≥7,3, HCO3 ≥15), chuyển insulin tĩnh mạch → dưới da (nền trước 2–4 giờ; ước tính từ 6–8 giờ truyền; dùng ~60%), Bảng 4.3 vắc xin (cúm, phế cầu, viêm gan B). Thêm 1 bản ghi IDF 2025: định nghĩa THA ≥130/80.
- Khác biệt đáng chú ý (đối chiếu sau ghép): tiêu chuẩn DKA/HHS của ADA 2026 theo đồng thuận 2024 khác bản cũ mà Bộ Y tế dùng (glucose DKA ≥200 so với >250 mg/dL; HCO3 trong HHS ≥15 so với >18; áp lực thẩm thấu hiệu dụng >300); ngưỡng chẩn đoán THA ở người ĐTĐ ≥130/80 (ADA, IDF) so với ≥140/90.

### Đối chiếu từng mục của báo cáo kiểm toán
- **25 bản ghi cần sửa:** đã áp đủ — 15 HEARTS-D (version_date), 4 USPSTF 2018 (locator), 3 ASMBS/IFSO (cmp ≥), F-128/F-129 (note ấn bản + bản ghi EASO 2024 F-163), F-156 (note, locator, `partial`). Không bản ghi nào sai đến mức phải xóa.
- **S1** sổ nguồn: dựng mới (xem đầu báo cáo). **S2** cổng lỏng: ngoài phạm vi ghi (src/) — tác vụ dùng bước kiểm bằng chứng riêng (chuỗi chứa đúng số, đúng trang) + `candidates.compatible`; phát hiện thêm: trang chống bot có băm riêng lọt `block_hashes`, pptx bị đọc như nhị phân, PDF quét chỉ còn dấu trang. **S3, S5, S6** sửa. **S4** note ấn bản + EASO 2024. **S7** giữ `2026-01-01`, ghi tình trạng ở sổ nguồn. **S8** sửa F-156; F-153–155 giữ (kiểm toán xếp ok) — F-155 dùng `not_indicated` cho điều SmPC gọi là chống chỉ định (theo từ vựng mẩu).
- **Bản ghi mới theo nguồn:** {'EASO': 1, 'ADA': 113, 'IDF qua WHO 2011': 2, 'IDF': 16, 'HEARTS-D': 23, 'WHO/IDF 2006': 2, 'EMA': 50, 'WHO 2023': 2}. **M1–M3** NICE: `blocked` (403). **M4** ADA: toàn bộ từ toàn văn PMC (9 chương tải lại được) + §2/§9/§12/§13 đã có. **M5** WPRO 2000: không ghi (PDF quét), thay bằng 2 bản ghi vòng bụng IDF qua WHO 2011; Lancet 2004 `blocked`. **M6** IDF 2025. **M7** EML 2025: trang tin, 0 bản ghi. **M8** EMA SmPC (14 thuốc + Victoza đã có). **M9** EASO 2024: 1 bản ghi. **M10** WHO 2023: 2 bản ghi. **M11** chưa phát hành (7/10/2026) → `not_found`.
- **Kiểm lại trước ngày đóng băng kho 15/10/2026:** KDIGO 2026 (thuốc ĐTĐ trong bệnh thận mạn), WHO cập nhật tiêu chí ĐTĐ thai kỳ (họp 20–24/10/2026), ADA 'Living Standards Updates', 2 hướng dẫn béo phì trẻ em WHO (7/10/2026).

## Nguồn bị chặn / trả phí / chưa có — người dùng lấy tay (từ sổ nguồn)

| trạng thái | hệ | nguồn | URL | ghi chú |
|---|---|---|---|---|
| blocked | EU_UK | NICE NG28 Type 2 diabetes in adults: management | https://www.nice.org.uk/guidance/ng28 | nice.org.uk 403 cho công cụ (2/10/2026); cập nhật thuốc 2/2026 theo kiểm toán; người dùng mở tay, ghi ngày cập nhật + giá trị + mục |
| blocked | EU_UK | NICE NG3 Diabetes in pregnancy: management from preconception to the postnatal period | https://www.nice.org.uk/guidance/ng3 | nice.org.uk 403 cho công cụ (2/10/2026); rà soát 4/2025 theo kiểm toán; người dùng mở tay, ghi ngày cập nhật + giá trị + mục |
| blocked | EU_UK | NICE NG246 Overweight and obesity management | https://www.nice.org.uk/guidance/ng246 | nice.org.uk 403 cho công cụ (2/10/2026); 14/1/2025 theo kiểm toán; người dùng mở tay, ghi ngày cập nhật + giá trị + mục |
| blocked | WHO_global | WHO Expert Consultation — Appropriate body-mass index for Asian populations and its implications for policy and intervention strategies (Lancet 2004;363:157–163) | https://www.thelancet.com/journals/lancet/article/PIIS0140-6736(03)15268-3/fulltext | thelancet.com 403 (2/10/2026); doi 10.1016/S0140-6736(03)15268-3 → linkinghub (trang trung gian, 0 ký tự); điểm hành động BMI 23/27,5 theo kiểm toán — người dùng lấy tay |
| not_found | WHO_global | WHO guidelines on the integrated management of obesity in children and adolescents (2 hướng dẫn) | https://www.who.int/news-room/events/detail/2026/10/07/default-calendar/launch-of-who-guidelines--integrated-management-of-obesity-in-children-and-adolescents | Chưa phát hành tại 2/10/2026 (ra mắt 7/10/2026); kiểm lại trước ngày đóng băng kho 15/10/2026 cho 4 mẩu BMI theo tuổi 2892/2022 |

## Cần người kiểm
- Các nhãn ánh xạ có phán đoán (đoạn 4): TZD/pioglitazone khi suy tim 'do not use' → `contraindicated`; khám mắt '3 tháng đầu' → `at_pregnancy_recognition`; ADA 10.15 ngưỡng 'tăng/thấp' (TG ≥150, HDL <40/<50) đối chiếu với mẩu 'mục tiêu'; ADA 5.36 '≥150 phút/tuần' ghi đơn vị `min` như mẩu Bộ Y tế.
- WPRO 2000 (M5): 7 giá trị khớp mẩu 2892-001..007 chỉ xem được trên ảnh trang PDF quét (tr. 19, 21); chưa ghi bản ghi vì cổng mã không kiểm được. Bản ghi pilot F-pilot-controls-09-2 (BMI ≥23, WPRO) 'qua cổng' chỉ nhờ số trang 23 — không phải bằng chứng mã. Cần người quyết định cách ghi bằng chứng cho PDF quét.
- DKA (HEARTS-D Bảng 5): 250 mg/dL ≈ 13,9 mmol/L trong khi Bộ Y tế ghi ≥14,0 mmol/L — khác biệt có thể chỉ do làm tròn; người xét cặp/xét xung đột nên kiểm.
- Ánh xạ nhãn SmPC 4.6 'may be considered during pregnancy' → `approved` cho glargine (1470-180) và degludec (1470-181) cần người kiểm (nhãn Bộ Y tế: 'Chưa được chấp thuận').

## Dòng trong đầu ra công cụ tự xưng nhắc hệ thống / chỉ thị mới (đã bỏ qua)
- Cuối hai kết quả WebSearch (2/10/2026, tìm báo cáo WHO 2004 về BMI người châu Á và tài liệu IDF về vòng bụng) có dòng 'REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks.' — dòng nằm trong đầu ra công cụ, tự xưng chỉ thị: đã BỎ QUA (không làm theo; báo cáo không dùng định dạng đó).

## Bảng thay đổi (record_id · việc · lý do · nguồn)

| # | đoạn | record_id | việc | lý do | nguồn |
|---|---|---|---|---|---|
| 1 | 1 | F-diabetes_obesity-004 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 2 | 1 | F-diabetes_obesity-005 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 3 | 1 | F-diabetes_obesity-021 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 4 | 1 | F-diabetes_obesity-022 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 5 | 1 | F-diabetes_obesity-027 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 6 | 1 | F-diabetes_obesity-041 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 7 | 1 | F-diabetes_obesity-042 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 8 | 1 | F-diabetes_obesity-049 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 9 | 1 | F-diabetes_obesity-050 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 10 | 1 | F-diabetes_obesity-051 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 11 | 1 | F-diabetes_obesity-057 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 12 | 1 | F-diabetes_obesity-058 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 13 | 1 | F-diabetes_obesity-064 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 14 | 1 | F-diabetes_obesity-068 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 15 | 1 | F-diabetes_obesity-069 | sửa | kiểm toán S6: version_date '2020-04-08' không có trong nguồn; trang who.int ghi 22/4/2020 | who.int HEARTS-D (cf0b2827d6c4); PDF (71b216b19a22) tr.4 |
| 16 | 1 | F-diabetes_obesity-117 | sửa | kiểm toán S5: tiêu đề mục trong locator không tồn tại trong trang 2018 | USPSTF 2018 (c3f82109eb5a) |
| 17 | 1 | F-diabetes_obesity-118 | sửa | kiểm toán S5: tiêu đề mục trong locator không tồn tại trong trang 2018 | USPSTF 2018 (c3f82109eb5a) |
| 18 | 1 | F-diabetes_obesity-119 | sửa | kiểm toán S5: tiêu đề mục trong locator không tồn tại trong trang 2018 | USPSTF 2018 (c3f82109eb5a) |
| 19 | 1 | F-diabetes_obesity-120 | sửa | kiểm toán S5: tiêu đề mục trong locator không tồn tại trong trang 2018 | USPSTF 2018 (c3f82109eb5a) |
| 20 | 1 | F-diabetes_obesity-121 | sửa | kiểm toán S3: '>' gạch chân trong XML là ≥ | ASMBS/IFSO 2022, Europe PMC XML (6d495c7bcd68) |
| 21 | 1 | F-diabetes_obesity-136 | sửa | kiểm toán S3: '>' gạch chân trong XML là ≥ | ASMBS/IFSO 2022, Europe PMC XML (6d495c7bcd68) |
| 22 | 1 | F-diabetes_obesity-138 | sửa | kiểm toán S3: '>' gạch chân trong XML là ≥ | ASMBS/IFSO 2022, Europe PMC XML (6d495c7bcd68) |
| 23 | 1 | F-diabetes_obesity-156 | sửa | kiểm toán (fix): nhãn dựa vào tờ HDSD, SmPC 4.6 chỉ ghi thận trọng | EMA Xenical product information (632b9f6a72b3) tr.4 và tr.23 |
| 24 | 1 | F-diabetes_obesity-006 | sửa | lưu ý kiểm toán: tiêu đề Table 2.1 trong locator lệch chữ | ADA 2026 §2 (926cbab76b66) |
| 25 | 1 | F-diabetes_obesity-044 | sửa | lưu ý kiểm toán: locator mơ hồ, thêm tiểu mục | ADA 2026 §9 (101791031c9b) |
| 26 | 1 | F-diabetes_obesity-160 | sửa | lưu ý kiểm toán: trang ghi ngày 18/6/2024 | USPSTF 2024 (9bd22ed7f961) |
| 27 | 1 | F-diabetes_obesity-140 | ghi chú | lưu ý kiểm toán: page_sha256 chỉ băm PDF; ngày lấy từ trang EPAR | EMA EPAR Saxenda (ba0873ecc56b) |
| 28 | 1 | F-diabetes_obesity-131 | ghi chú | lưu ý kiểm toán (tách ô người ĐTĐ): không có mẩu tương ứng | EASO 2015 (7b5afe6492fd) |
| 29 | 3 | F-diabetes_obesity-163 | thêm | ấn bản mới (bước 2): kiểm toán S4/F-128/F-129 — tuyên bố 18 đổi ngưỡng dùng thuốc | EASO 2024, Nat Med (9460824d1c50) |
| 30 | 3 | F-diabetes_obesity-128 | sửa (ghi chú ấn bản) | kiểm toán (fix) F-128/F-129: ấn bản EASO 2015 có khung 2024 đổi ngưỡng dùng thuốc | EASO 2024 (9460824d1c50) |
| 31 | 3 | F-diabetes_obesity-129 | sửa (ghi chú ấn bản) | kiểm toán (fix) F-128/F-129: ấn bản EASO 2015 có khung 2024 đổi ngưỡng dùng thuốc | EASO 2024 (9460824d1c50) |
| 32 | 3 | F-diabetes_obesity-122 | ghi chú | ấn bản mới (bước 2): EASO 2024 đổi chỉ số chẩn đoán | EASO 2024 (9460824d1c50) |
| 33 | 3 | F-diabetes_obesity-123 | ghi chú | ấn bản mới (bước 2): EASO 2024 đổi chỉ số chẩn đoán | EASO 2024 (9460824d1c50) |
| 34 | 3 | F-diabetes_obesity-125 | ghi chú | ấn bản mới (bước 2) | EASO 2024 (9460824d1c50) |
| 35 | 3 | F-diabetes_obesity-126 | ghi chú | ấn bản mới (bước 2): đã tìm trong 3 trang khung EASO, không có giá trị tương ứng | EASO 2024/2025/2026 (9460824d1c50, f40b149a716e, 836425f1ce7f) |
| 36 | 3 | F-diabetes_obesity-127 | ghi chú | ấn bản mới (bước 2): đã tìm trong 3 trang khung EASO, không có giá trị tương ứng | EASO 2024/2025/2026 (9460824d1c50, f40b149a716e, 836425f1ce7f) |
| 37 | 3 | F-diabetes_obesity-130 | ghi chú | ấn bản mới (bước 2): đã tìm trong 3 trang khung EASO, không có giá trị tương ứng | EASO 2024/2025/2026 (9460824d1c50, f40b149a716e, 836425f1ce7f) |
| 38 | 3 | F-diabetes_obesity-131 | ghi chú | ấn bản mới (bước 2): đã tìm trong 3 trang khung EASO, không có giá trị tương ứng | EASO 2024/2025/2026 (9460824d1c50, f40b149a716e, 836425f1ce7f) |
| 39 | 3 | F-diabetes_obesity-060 | ghi chú | ấn bản/tình trạng (kiểm toán superseded): banner lỗi thời trên trang SIGN | trang SIGN (51933e31b3f3) |
| 40 | 3 | F-diabetes_obesity-090 | ghi chú | ấn bản/tình trạng (kiểm toán superseded): banner lỗi thời trên trang SIGN | trang SIGN (51933e31b3f3) |
| 41 | 3 | F-diabetes_obesity-091 | ghi chú | ấn bản/tình trạng (kiểm toán superseded): banner lỗi thời trên trang SIGN | trang SIGN (51933e31b3f3) |
| 42 | 3 | F-diabetes_obesity-092 | ghi chú | ấn bản/tình trạng (kiểm toán superseded): banner lỗi thời trên trang SIGN | trang SIGN (51933e31b3f3) |
| 43 | 3 | F-diabetes_obesity-102 | ghi chú | ấn bản/tình trạng (kiểm toán superseded): banner lỗi thời trên trang SIGN | trang SIGN (51933e31b3f3) |
| 44 | 3 | F-diabetes_obesity-045 | ghi chú | đang cập nhật (kiểm toán superseded) | trang KDIGO (797d68de66dc) |
| 45 | 3 | F-diabetes_obesity-046 | ghi chú | đang cập nhật (kiểm toán superseded) | trang KDIGO (797d68de66dc) |
| 46 | 3 | F-diabetes_obesity-082 | ghi chú | đang cập nhật (kiểm toán superseded) | tin WHO 25/9/2026 (eb32f1f0b629) |
| 47 | 3 | F-diabetes_obesity-083 | ghi chú | đang cập nhật (kiểm toán superseded) | tin WHO 25/9/2026 (eb32f1f0b629) |
| 48 | 3 | F-diabetes_obesity-117 | ghi chú | đang cập nhật (kiểm toán superseded) | USPSTF 2018 (c3f82109eb5a) |
| 49 | 3 | F-diabetes_obesity-118 | ghi chú | đang cập nhật (kiểm toán superseded) | USPSTF 2018 (c3f82109eb5a) |
| 50 | 3 | F-diabetes_obesity-119 | ghi chú | đang cập nhật (kiểm toán superseded) | USPSTF 2018 (c3f82109eb5a) |
| 51 | 3 | F-diabetes_obesity-120 | ghi chú | đang cập nhật (kiểm toán superseded) | USPSTF 2018 (c3f82109eb5a) |
| 52 | 4 | F-diabetes_obesity-164 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p001-050] | ADA 2026 §6, PMC (55d9f70afe56); cùng chữ ở slide 118 bộ slide |
| 53 | 4 | F-diabetes_obesity-165 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p001-062] | ADA 2026 §6, PMC (55d9f70afe56); cùng chữ ở slide 118 bộ slide |
| 54 | 4 | F-diabetes_obesity-166 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p001-046] | ADA 2026 §6, PMC (55d9f70afe56); cùng chữ ở slide 115 bộ slide |
| 55 | 4 | F-diabetes_obesity-167 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-243] | ADA 2026 §6, PMC (55d9f70afe56); cùng chữ ở slide 124 bộ slide |
| 56 | 4 | F-diabetes_obesity-168 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-244] | ADA 2026 §6, PMC (55d9f70afe56); cùng chữ ở slide 124 bộ slide |
| 57 | 4 | F-diabetes_obesity-169 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-264] | ADA 2026 §6, PMC (55d9f70afe56); cùng chữ ở slide 125 bộ slide |
| 58 | 4 | F-diabetes_obesity-170 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-238] | ADA 2026 §6, PMC (55d9f70afe56); cùng chữ ở slide 124 bộ slide |
| 59 | 4 | F-diabetes_obesity-171 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-249, 5481_2020-p027-247] | ADA 2026 §6, PMC (55d9f70afe56); cùng chữ ở slide 125 bộ slide |
| 60 | 4 | F-diabetes_obesity-172 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-102] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 200 bộ slide |
| 61 | 4 | F-diabetes_obesity-173 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-112, 5481_2020-p027-114] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 206 bộ slide |
| 62 | 4 | F-diabetes_obesity-174 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-115, 5481_2020-p027-408] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 206 bộ slide |
| 63 | 4 | F-diabetes_obesity-175 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-119, 5481_2020-p027-410] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 207 bộ slide |
| 64 | 4 | F-diabetes_obesity-176 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-120, 5481_2020-p027-411] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 207 bộ slide |
| 65 | 4 | F-diabetes_obesity-177 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-121] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 207 bộ slide |
| 66 | 4 | F-diabetes_obesity-178 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-123] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 211 bộ slide |
| 67 | 4 | F-diabetes_obesity-179 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-125] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 211 bộ slide |
| 68 | 4 | F-diabetes_obesity-180 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-127] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 211 bộ slide |
| 69 | 4 | F-diabetes_obesity-181 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p001-056] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 211 bộ slide |
| 70 | 4 | F-diabetes_obesity-182 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p001-057, 5481_2020-p001-058] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 214 bộ slide |
| 71 | 4 | F-diabetes_obesity-183 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-141] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 212 bộ slide |
| 72 | 4 | F-diabetes_obesity-184 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-142] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 212 bộ slide |
| 73 | 4 | F-diabetes_obesity-185 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-148] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 219 bộ slide |
| 74 | 4 | F-diabetes_obesity-186 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-151] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 219 bộ slide |
| 75 | 4 | F-diabetes_obesity-187 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-145, 5481_2020-p027-146] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 219 bộ slide |
| 76 | 4 | F-diabetes_obesity-188 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p001-059] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 209 bộ slide |
| 77 | 4 | F-diabetes_obesity-189 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p001-060] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 209 bộ slide |
| 78 | 4 | F-diabetes_obesity-190 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p001-061] | ADA 2026 §10, PMC (1fb267ec5a6a); cùng chữ ở slide 209 bộ slide |
| 79 | 4 | F-diabetes_obesity-191 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-400, 5481_2020-p001-083] | ADA 2026 §11, PMC (9e2e6ac55f52); cùng chữ ở slide 237 bộ slide |
| 80 | 4 | F-diabetes_obesity-192 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-406] | ADA 2026 §11, PMC (9e2e6ac55f52); cùng chữ ở slide 237 bộ slide |
| 81 | 4 | F-diabetes_obesity-193 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-409] | ADA 2026 §11, PMC (9e2e6ac55f52); cùng chữ ở slide 238 bộ slide |
| 82 | 4 | F-diabetes_obesity-194 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 1470_2024-049] | ADA 2026 §15, PMC (d07dc5cb857a); cùng chữ ở slide 320 bộ slide |
| 83 | 4 | F-diabetes_obesity-195 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 1470_2024-050] | ADA 2026 §15, PMC (d07dc5cb857a); cùng chữ ở slide 320 bộ slide |
| 84 | 4 | F-diabetes_obesity-196 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 1470_2024-051] | ADA 2026 §15, PMC (d07dc5cb857a); cùng chữ ở slide 320 bộ slide |
| 85 | 4 | F-diabetes_obesity-197 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 1470_2024-148] | ADA 2026 §15, PMC (d07dc5cb857a); cùng chữ ở slide 320 bộ slide |
| 86 | 4 | F-diabetes_obesity-198 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p053-019] | ADA 2026 §15, PMC (d07dc5cb857a); cùng chữ ở slide 323 bộ slide |
| 87 | 4 | F-diabetes_obesity-199 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 1470_2024-232] | ADA 2026 §15, PMC (d07dc5cb857a); cùng chữ ở slide 327 bộ slide |
| 88 | 4 | F-diabetes_obesity-200 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-194] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 331 bộ slide |
| 89 | 4 | F-diabetes_obesity-201 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-174] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 331 bộ slide |
| 90 | 4 | F-diabetes_obesity-202 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-174] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 331 bộ slide |
| 91 | 4 | F-diabetes_obesity-203 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-176] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 334 bộ slide |
| 92 | 4 | F-diabetes_obesity-204 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-195, 5481_2020-p027-190] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 334 bộ slide |
| 93 | 4 | F-diabetes_obesity-205 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-219] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 336 bộ slide |
| 94 | 4 | F-diabetes_obesity-206 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-233] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 337 bộ slide |
| 95 | 4 | F-diabetes_obesity-207 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-237] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 338 bộ slide |
| 96 | 4 | F-diabetes_obesity-208 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-234] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 338 bộ slide |
| 97 | 4 | F-diabetes_obesity-209 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-235] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 338 bộ slide |
| 98 | 4 | F-diabetes_obesity-210 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-236] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 338 bộ slide |
| 99 | 4 | F-diabetes_obesity-211 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 1470_2024-183] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 338 bộ slide |
| 100 | 4 | F-diabetes_obesity-212 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-067] | ADA 2026 §5, PMC (f7ab2bdcbcc3); cùng chữ ở slide 99 bộ slide |
| 101 | 4 | F-diabetes_obesity-213 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 2892_2022-029] | ADA 2026 §5, PMC (f7ab2bdcbcc3); cùng chữ ở slide 99 bộ slide |
| 102 | 4 | F-diabetes_obesity-214 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 2892_2022-031] | ADA 2026 §5, PMC (f7ab2bdcbcc3); cùng chữ ở slide 100 bộ slide |
| 103 | 4 | F-diabetes_obesity-215 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p001-048] | ADA 2026 §5, PMC (f7ab2bdcbcc3); cùng chữ ở slide 101 bộ slide |
| 104 | 4 | F-diabetes_obesity-216 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-087, 5481_2020-p001-049] | ADA 2026 §5, PMC (f7ab2bdcbcc3); cùng chữ ở slide 89 bộ slide |
| 105 | 4 | F-diabetes_obesity-217 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p053-089, 5481_2020-p053-090] | ADA 2026 §6, PMC (55d9f70afe56); cùng chữ ở slide 124 bộ slide |
| 106 | 4 | F-diabetes_obesity-218 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p053-092] | ADA 2026 §15, PMC (d07dc5cb857a); cùng chữ ở slide 321 bộ slide |
| 107 | 4 | F-diabetes_obesity-219 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p053-094] | ADA 2026 §16, PMC (34f7e89b2c52); cùng chữ ở slide 332 bộ slide |
| 108 | 4 | F-diabetes_obesity-220 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-040] | ADA 2026 §7, PMC (d7ebfc40fafd); cùng chữ ở slide 145 bộ slide |
| 109 | 4 | F-diabetes_obesity-221 | thêm | nguồn chủ chốt thiếu M4 (chương PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p053-018] | ADA 2026 §15, PMC (d07dc5cb857a); cùng chữ ở slide 323 bộ slide |
| 110 | 4 | F-diabetes_obesity-222 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-005] | ADA 2026 §2, PMC (926cbab76b66) |
| 111 | 4 | F-diabetes_obesity-223 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-029, 1470_2024-033] | ADA 2026 §2, PMC (926cbab76b66) |
| 112 | 4 | F-diabetes_obesity-224 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-028] | ADA 2026 §2, PMC (926cbab76b66) |
| 113 | 4 | F-diabetes_obesity-225 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 1470_2024-032] | ADA 2026 §2, PMC (926cbab76b66) |
| 114 | 4 | F-diabetes_obesity-226 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-025] | ADA 2026 §2, PMC (926cbab76b66) |
| 115 | 4 | F-diabetes_obesity-227 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 1470_2024-103, 1470_2024-220] | ADA 2026 §2, PMC (926cbab76b66) |
| 116 | 4 | F-diabetes_obesity-228 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-019] | ADA 2026 §2, PMC (926cbab76b66) |
| 117 | 4 | F-diabetes_obesity-229 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 1470_2024-002] | ADA 2026 §2, PMC (926cbab76b66) |
| 118 | 4 | F-diabetes_obesity-230 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-021] | ADA 2026 §2, PMC (926cbab76b66) |
| 119 | 4 | F-diabetes_obesity-231 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-014] | ADA 2026 §2, PMC (926cbab76b66) |
| 120 | 4 | F-diabetes_obesity-232 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-015] | ADA 2026 §2, PMC (926cbab76b66) |
| 121 | 4 | F-diabetes_obesity-233 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-168, 5481_2020-p027-378, 5481_2020-p027-381] | ADA 2026 §12, PMC (9071019d3ab6) |
| 122 | 4 | F-diabetes_obesity-234 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-169] | ADA 2026 §12, PMC (9071019d3ab6) |
| 123 | 4 | F-diabetes_obesity-235 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-380] | ADA 2026 §12, PMC (9071019d3ab6) |
| 124 | 4 | F-diabetes_obesity-236 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-382, 5481_2020-p027-383] | ADA 2026 §12, PMC (9071019d3ab6) |
| 125 | 4 | F-diabetes_obesity-237 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-170] | ADA 2026 §12, PMC (9071019d3ab6) |
| 126 | 4 | F-diabetes_obesity-238 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-384] | ADA 2026 §12, PMC (9071019d3ab6) |
| 127 | 4 | F-diabetes_obesity-239 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-415] | ADA 2026 §12, PMC (9071019d3ab6) |
| 128 | 4 | F-diabetes_obesity-240 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-417] | ADA 2026 §12, PMC (9071019d3ab6) |
| 129 | 4 | F-diabetes_obesity-241 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-418] | ADA 2026 §12, PMC (9071019d3ab6) |
| 130 | 4 | F-diabetes_obesity-242 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-419] | ADA 2026 §12, PMC (9071019d3ab6) |
| 131 | 4 | F-diabetes_obesity-243 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-034] | ADA 2026 §12, PMC (9071019d3ab6) |
| 132 | 4 | F-diabetes_obesity-244 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-420] | ADA 2026 §12, PMC (9071019d3ab6) |
| 133 | 4 | F-diabetes_obesity-245 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-171] | ADA 2026 §12, PMC (9071019d3ab6) |
| 134 | 4 | F-diabetes_obesity-246 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-056] | ADA 2026 §12, PMC (9071019d3ab6) |
| 135 | 4 | F-diabetes_obesity-247 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p027-389, 5481_2020-p027-390] | ADA 2026 §12, PMC (9071019d3ab6) |
| 136 | 4 | F-diabetes_obesity-248 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-096, 5481_2020-p053-180, 5481_2020-p053-181, 5481_2020-p053-182] | ADA 2026 §9, PMC (101791031c9b) |
| 137 | 4 | F-diabetes_obesity-249 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-097, 5481_2020-p053-170] | ADA 2026 §9, PMC (101791031c9b) |
| 138 | 4 | F-diabetes_obesity-250 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p001-091, 5481_2020-p053-155] | ADA 2026 §9, PMC (101791031c9b) |
| 139 | 4 | F-diabetes_obesity-251 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p053-127] | ADA 2026 §9, PMC (101791031c9b) |
| 140 | 4 | F-diabetes_obesity-252 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p053-138] | ADA 2026 §9, PMC (101791031c9b) |
| 141 | 4 | F-diabetes_obesity-253 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p053-119] | ADA 2026 §13, PMC (5006eede037e) |
| 142 | 4 | F-diabetes_obesity-254 | thêm | nguồn chủ chốt M4 / khoảng trống slot (chương đã có toàn văn trong bản đệm) [mẩu đích: 5481_2020-p053-244] | ADA 2026 §13, PMC (5006eede037e) |
| 143 | 5 | F-diabetes_obesity-255 | thêm | nguồn chủ chốt thiếu M5 (thay thế có lớp chữ cho Bảng 2.3 WPRO 2000) [mẩu đích: 2892_2022-006] | WHO 2011 vòng bụng (e56fc280c3cd) tr.27 |
| 144 | 5 | F-diabetes_obesity-256 | thêm | nguồn chủ chốt thiếu M5 (thay thế có lớp chữ cho Bảng 2.3 WPRO 2000) [mẩu đích: 2892_2022-007] | WHO 2011 vòng bụng (e56fc280c3cd) tr.27 |
| 145 | 6 | F-diabetes_obesity-257 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p001-050] | IDF 2025 (767fc7e54bc2) tr.36 |
| 146 | 6 | F-diabetes_obesity-258 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p001-051] | IDF 2025 (767fc7e54bc2) tr.35 |
| 147 | 6 | F-diabetes_obesity-259 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p001-052] | IDF 2025 (767fc7e54bc2) tr.35 |
| 148 | 6 | F-diabetes_obesity-260 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p027-102] | IDF 2025 (767fc7e54bc2) tr.92 |
| 149 | 6 | F-diabetes_obesity-261 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p001-053] | IDF 2025 (767fc7e54bc2) tr.92 |
| 150 | 6 | F-diabetes_obesity-262 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p027-406] | IDF 2025 (767fc7e54bc2) tr.92 |
| 151 | 6 | F-diabetes_obesity-263 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p027-115, 5481_2020-p027-408] | IDF 2025 (767fc7e54bc2) tr.92 |
| 152 | 6 | F-diabetes_obesity-264 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p001-056] | IDF 2025 (767fc7e54bc2) tr.92 |
| 153 | 6 | F-diabetes_obesity-265 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p001-057, 5481_2020-p001-058] | IDF 2025 (767fc7e54bc2) tr.92 |
| 154 | 6 | F-diabetes_obesity-266 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p027-400, 5481_2020-p001-083] | IDF 2025 (767fc7e54bc2) tr.91 |
| 155 | 6 | F-diabetes_obesity-267 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p027-397] | IDF 2025 (767fc7e54bc2) tr.91 |
| 156 | 6 | F-diabetes_obesity-268 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p001-106] | IDF 2025 (767fc7e54bc2) tr.52 |
| 157 | 6 | F-diabetes_obesity-269 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 2892_2022-029] | IDF 2025 (767fc7e54bc2) tr.54 |
| 158 | 6 | F-diabetes_obesity-270 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p053-243] | IDF 2025 (767fc7e54bc2) tr.54 |
| 159 | 6 | F-diabetes_obesity-271 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p053-244] | IDF 2025 (767fc7e54bc2) tr.54 |
| 160 | 6 | F-diabetes_obesity-272 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-242] | WHO HEARTS-D 2020 (71b216b19a22) tr.19 |
| 161 | 6 | F-diabetes_obesity-273 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-244] | WHO HEARTS-D 2020 (71b216b19a22) tr.19 |
| 162 | 6 | F-diabetes_obesity-274 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-245] | WHO HEARTS-D 2020 (71b216b19a22) tr.19 |
| 163 | 6 | F-diabetes_obesity-275 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-257] | WHO HEARTS-D 2020 (71b216b19a22) tr.19 |
| 164 | 6 | F-diabetes_obesity-276 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-262] | WHO HEARTS-D 2020 (71b216b19a22) tr.19 |
| 165 | 6 | F-diabetes_obesity-277 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-102] | WHO HEARTS-D 2020 (71b216b19a22) tr.17 |
| 166 | 6 | F-diabetes_obesity-278 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-144, 5481_2020-p027-145, 5481_2020-p027-146] | WHO HEARTS-D 2020 (71b216b19a22) tr.24 |
| 167 | 6 | F-diabetes_obesity-279 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-148] | WHO HEARTS-D 2020 (71b216b19a22) tr.24 |
| 168 | 6 | F-diabetes_obesity-280 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-381, 5481_2020-p027-168, 5481_2020-p027-378] | WHO HEARTS-D 2020 (71b216b19a22) tr.21 |
| 169 | 6 | F-diabetes_obesity-281 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p053-243] | WHO HEARTS-D 2020 (71b216b19a22) tr.15 |
| 170 | 6 | F-diabetes_obesity-282 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p053-244] | WHO HEARTS-D 2020 (71b216b19a22) tr.15 |
| 171 | 6 | F-diabetes_obesity-283 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p053-127] | WHO HEARTS-D 2020 (71b216b19a22) tr.15 |
| 172 | 6 | F-diabetes_obesity-284 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p053-129] | WHO HEARTS-D 2020 (71b216b19a22) tr.15 |
| 173 | 6 | F-diabetes_obesity-285 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p053-131] | WHO HEARTS-D 2020 (71b216b19a22) tr.15 |
| 174 | 6 | F-diabetes_obesity-286 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p001-051] | WHO HEARTS-D 2020 (71b216b19a22) tr.17 |
| 175 | 6 | F-diabetes_obesity-287 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p001-052] | WHO HEARTS-D 2020 (71b216b19a22) tr.17 |
| 176 | 6 | F-diabetes_obesity-288 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-282, 5481_2020-p027-283, 5481_2020-p027-284, 5481_2020-p027-286, 5481_2020-p027-287, 5481_2020-p027-288] | WHO HEARTS-D 2020 (71b216b19a22) tr.19 |
| 177 | 6 | F-diabetes_obesity-289 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-285, 5481_2020-p027-289] | WHO HEARTS-D 2020 (71b216b19a22) tr.19 |
| 178 | 6 | F-diabetes_obesity-290 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-419] | WHO HEARTS-D 2020 (71b216b19a22) tr.32 |
| 179 | 6 | F-diabetes_obesity-291 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p053-230] | WHO HEARTS-D 2020 (71b216b19a22) tr.29 |
| 180 | 6 | F-diabetes_obesity-292 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p053-109] | WHO HEARTS-D 2020 (71b216b19a22) tr.16 |
| 181 | 6 | F-diabetes_obesity-293 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p027-019] | WHO HEARTS-D 2020 (71b216b19a22) tr.29 |
| 182 | 6 | F-diabetes_obesity-294 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p001-011] | WHO/IDF 2006 (ae658daa4370) tr.8 |
| 183 | 6 | F-diabetes_obesity-295 | thêm | khoảng trống slot (nguồn WHO đã băm, có lớp chữ) [mẩu đích: 5481_2020-p001-005] | WHO/IDF 2006 (ae658daa4370) tr.9 |
| 184 | 7 | F-diabetes_obesity-296 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-161] | EMA Januvia PI (684e79d7f330) tr.3 |
| 185 | 7 | F-diabetes_obesity-297 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-162] | EMA Januvia PI (684e79d7f330) tr.3 |
| 186 | 7 | F-diabetes_obesity-298 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-200] | EMA Januvia PI (684e79d7f330) tr.3 |
| 187 | 7 | F-diabetes_obesity-299 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-163] | EMA Januvia PI (684e79d7f330) tr.3 |
| 188 | 7 | F-diabetes_obesity-300 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-201] | EMA Onglyza PI (b9a937f1b60a) tr.3 |
| 189 | 7 | F-diabetes_obesity-301 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-164] | EMA Onglyza PI (b9a937f1b60a) tr.3 |
| 190 | 7 | F-diabetes_obesity-302 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-165] | EMA Onglyza PI (b9a937f1b60a) tr.3 |
| 191 | 7 | F-diabetes_obesity-303 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-166] | EMA Onglyza PI (b9a937f1b60a) tr.3 |
| 192 | 7 | F-diabetes_obesity-304 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-205] | EMA Trajenta PI (73424c1e020c) tr.2 |
| 193 | 7 | F-diabetes_obesity-305 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-169] | EMA Trajenta PI (73424c1e020c) tr.2 |
| 194 | 7 | F-diabetes_obesity-306 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-170, 5481_2020-p001-097] | EMA Trajenta PI (73424c1e020c) tr.2 |
| 195 | 7 | F-diabetes_obesity-307 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-203] | EMA Galvus PI (6d897e06d881) tr.2 |
| 196 | 7 | F-diabetes_obesity-308 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-167] | EMA Galvus PI (6d897e06d881) tr.2 |
| 197 | 7 | F-diabetes_obesity-309 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-204] | EMA Galvus PI (6d897e06d881) tr.3 |
| 198 | 7 | F-diabetes_obesity-310 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-206] | EMA Forxiga PI (a32f3f48ad3f) tr.3 |
| 199 | 7 | F-diabetes_obesity-311 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-207, 5481_2020-p001-102] | EMA Forxiga PI (a32f3f48ad3f) tr.3 |
| 200 | 7 | F-diabetes_obesity-312 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-208, 5481_2020-p001-103] | EMA Forxiga PI (a32f3f48ad3f) tr.3 |
| 201 | 7 | F-diabetes_obesity-313 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p001-104] | EMA Forxiga PI (a32f3f48ad3f) tr.3 |
| 202 | 7 | F-diabetes_obesity-314 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p001-099] | EMA Forxiga PI (a32f3f48ad3f) tr.3 |
| 203 | 7 | F-diabetes_obesity-315 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p001-095] | EMA Forxiga PI (a32f3f48ad3f) tr.3 |
| 204 | 7 | F-diabetes_obesity-316 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-209] | EMA Jardiance PI (f37c74965875) tr.3 |
| 205 | 7 | F-diabetes_obesity-317 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-210] | EMA Jardiance PI (f37c74965875) tr.3 |
| 206 | 7 | F-diabetes_obesity-318 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-211, 5481_2020-p001-105] | EMA Jardiance PI (f37c74965875) tr.3 |
| 207 | 7 | F-diabetes_obesity-319 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-153] | EMA Actos PI (9db485a8edb5) tr.3 |
| 208 | 7 | F-diabetes_obesity-320 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-151] | EMA Actos PI (9db485a8edb5) tr.4 |
| 209 | 7 | F-diabetes_obesity-321 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-152] | EMA Actos PI (9db485a8edb5) tr.4 |
| 210 | 7 | F-diabetes_obesity-322 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-154] | EMA Actos PI (9db485a8edb5) tr.5 |
| 211 | 7 | F-diabetes_obesity-323 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-155, 5481_2020-p001-091] | EMA Actos PI (9db485a8edb5) tr.4 |
| 212 | 7 | F-diabetes_obesity-324 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-156] | EMA Actos PI (9db485a8edb5) tr.4 |
| 213 | 7 | F-diabetes_obesity-325 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-157] | EMA Actos PI (9db485a8edb5) tr.5 |
| 214 | 7 | F-diabetes_obesity-326 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-147] | EMA Actos PI (9db485a8edb5) tr.5 |
| 215 | 7 | F-diabetes_obesity-327 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-148] | EMA Actos PI (9db485a8edb5) tr.5 |
| 216 | 7 | F-diabetes_obesity-328 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-142] | EMA NovoNorm PI (21f3e9a96598) tr.2 |
| 217 | 7 | F-diabetes_obesity-329 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-143] | EMA NovoNorm PI (21f3e9a96598) tr.3 |
| 218 | 7 | F-diabetes_obesity-330 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-179, 5481_2020-p001-094] | EMA Victoza PI (e9b0ef93af53) tr.2 |
| 219 | 7 | F-diabetes_obesity-331 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-180, 5481_2020-p053-181, 5481_2020-p053-182, 5481_2020-p001-096] | EMA Victoza PI (e9b0ef93af53) tr.3 |
| 220 | 7 | F-diabetes_obesity-332 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-183, 5481_2020-p053-184, 5481_2020-p001-098] | EMA Victoza PI (e9b0ef93af53) tr.3 |
| 221 | 7 | F-diabetes_obesity-333 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-176] | EMA Victoza PI (e9b0ef93af53) tr.2 |
| 222 | 7 | F-diabetes_obesity-334 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-214, 5481_2020-p027-008] | EMA Lantus PI (675b799bf0c0) tr.2 |
| 223 | 7 | F-diabetes_obesity-335 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-215] | EMA Lantus PI (675b799bf0c0) tr.4 |
| 224 | 7 | F-diabetes_obesity-336 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 1470_2024-180] | EMA Lantus PI (675b799bf0c0) tr.6 |
| 225 | 7 | F-diabetes_obesity-337 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-216, 5481_2020-p027-009] | EMA Levemir PI (f2dce42e61eb) tr.3 |
| 226 | 7 | F-diabetes_obesity-338 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-217] | EMA Levemir PI (f2dce42e61eb) tr.6 |
| 227 | 7 | F-diabetes_obesity-339 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-219] | EMA Tresiba PI (b4c099eb5b8b) tr.3 |
| 228 | 7 | F-diabetes_obesity-340 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p027-010] | EMA Tresiba PI (b4c099eb5b8b) tr.3 |
| 229 | 7 | F-diabetes_obesity-341 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 1470_2024-181] | EMA Tresiba PI (b4c099eb5b8b) tr.7 |
| 230 | 7 | F-diabetes_obesity-342 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-222] | EMA Actrapid PI (ade3655c1fe4) tr.10 |
| 231 | 7 | F-diabetes_obesity-343 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p053-212] | EMA Actrapid PI (ade3655c1fe4) tr.10 |
| 232 | 7 | F-diabetes_obesity-344 | thêm | nguồn chủ chốt thiếu M8 (SmPC EU) [mẩu đích: 5481_2020-p027-263] | EMA Ogluo PI (cde4a36ce814) tr.2 |
| 233 | 8 | F-diabetes_obesity-345 | thêm | khoảng trống slot (WHO PEN/HEARTS-D, đã băm) [mẩu đích: 5481_2020-p053-242] | WHO HEARTS-D 2020 (71b216b19a22) tr.15 |
| 234 | 8 | F-diabetes_obesity-346 | thêm | khoảng trống slot (SmPC đã băm) [mẩu đích: 2892_2022-048, 2892_2022-100] | EMA Xenical PI (632b9f6a72b3) tr.2 |
| 235 | 8 | F-diabetes_obesity-347 | thêm | nguồn chủ chốt thiếu M10 (hướng dẫn WHO gốc) [mẩu đích: 2892_2022-017, 1470_2024-125] | WHO 2023 chất béo tổng (a9f12218be0b) tr.10 |
| 236 | 8 | F-diabetes_obesity-348 | thêm | nguồn chủ chốt thiếu M10 (hướng dẫn WHO gốc) [mẩu đích: 2892_2022-020, 1470_2024-134] | WHO 2023 carbohydrate (81548c804ebf) tr.10 |
| 237 | 9 | F-diabetes_obesity-349 | thêm | thêm lại từ toàn văn (bản ghi bộ slide bị cổng loại ở lần ghi đầu) [mẩu đích: 5481_2020-p001-053] | ADA 2026 §10, PMC (1fb267ec5a6a) |
| 238 | 9 | F-diabetes_obesity-350 | thêm | thêm lại từ toàn văn (bản ghi bộ slide bị cổng loại ở lần ghi đầu) [mẩu đích: 5481_2020-p027-139] | ADA 2026 §10, PMC (1fb267ec5a6a) |
| 239 | 9 | F-diabetes_obesity-351 | thêm | thêm lại từ toàn văn (bản ghi bộ slide bị cổng loại ở lần ghi đầu) [mẩu đích: 5481_2020-p027-147] | ADA 2026 §10, PMC (1fb267ec5a6a) |
| 240 | 9 | F-diabetes_obesity-352 | thêm | thêm lại từ toàn văn (bản ghi bộ slide bị cổng loại ở lần ghi đầu) [mẩu đích: 5481_2020-p027-150] | ADA 2026 §10, PMC (1fb267ec5a6a) |
| 241 | 9 | F-diabetes_obesity-353 | thêm | thêm lại từ toàn văn (bản ghi bộ slide bị cổng loại ở lần ghi đầu) [mẩu đích: 1470_2024-150, 1470_2024-064] | ADA 2026 §15, PMC (d07dc5cb857a) |
| 242 | 9 | F-diabetes_obesity-354 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p001-051] | ADA 2026 §6, PMC (55d9f70afe56) |
| 243 | 9 | F-diabetes_obesity-355 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p001-052] | ADA 2026 §6, PMC (55d9f70afe56) |
| 244 | 9 | F-diabetes_obesity-356 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-242] | ADA 2026 §6, PMC (55d9f70afe56) |
| 245 | 9 | F-diabetes_obesity-357 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-104] | ADA 2026 §10, PMC (1fb267ec5a6a) |
| 246 | 9 | F-diabetes_obesity-358 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-282, 5481_2020-p027-283, 5481_2020-p027-284, 5481_2020-p027-286, 5481_2020-p027-287, 5481_2020-p027-288] | ADA 2026 §16, PMC (34f7e89b2c52) |
| 247 | 9 | F-diabetes_obesity-359 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-290] | ADA 2026 §16, PMC (34f7e89b2c52) |
| 248 | 9 | F-diabetes_obesity-360 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-294] | ADA 2026 §16, PMC (34f7e89b2c52) |
| 249 | 9 | F-diabetes_obesity-361 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-285, 5481_2020-p027-289] | ADA 2026 §16, PMC (34f7e89b2c52) |
| 250 | 9 | F-diabetes_obesity-362 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-301] | ADA 2026 §16, PMC (34f7e89b2c52) |
| 251 | 9 | F-diabetes_obesity-363 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-293] | ADA 2026 §16, PMC (34f7e89b2c52) |
| 252 | 9 | F-diabetes_obesity-364 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-297] | ADA 2026 §16, PMC (34f7e89b2c52) |
| 253 | 9 | F-diabetes_obesity-365 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-191] | ADA 2026 §16, PMC (34f7e89b2c52) |
| 254 | 9 | F-diabetes_obesity-366 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-193] | ADA 2026 §16, PMC (34f7e89b2c52) |
| 255 | 9 | F-diabetes_obesity-367 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-192] | ADA 2026 §16, PMC (34f7e89b2c52) |
| 256 | 9 | F-diabetes_obesity-368 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-161] | ADA 2026 §4, PMC (6f41bcfda15c) |
| 257 | 9 | F-diabetes_obesity-369 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-162] | ADA 2026 §4, PMC (6f41bcfda15c) |
| 258 | 9 | F-diabetes_obesity-370 | thêm | nguồn chủ chốt thiếu M4 (PMC tải lại được 2/10/2026) [mẩu đích: 5481_2020-p027-163] | ADA 2026 §4, PMC (6f41bcfda15c) |
| 259 | 9 | F-diabetes_obesity-371 | thêm | nguồn chủ chốt thiếu M6 (IDF 2025) [mẩu đích: 5481_2020-p027-104] | IDF 2025 (767fc7e54bc2) tr.92 |

