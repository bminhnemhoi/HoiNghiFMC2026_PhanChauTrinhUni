# Thu thập có mục tiêu giá trị nước ngoài (T2.6b) — nhóm `acute_infect_tox`

- **Ngày:** 2026-10-02 · **Người làm:** counterpart-matcher (agent AI, Sonnet 5.5). Đầu vào: `logs/wf/collect/acute_infect_tox_targets.md` (danh sách cố ý không kèm giá trị Bộ Y tế; không đọc tệp mẩu, không đọc `data/runs/`).
- **Đầu ra:** `data/interim/foreign_parts/acute_infect_tox.jsonl` (nối thêm 31 dòng, bản ghi 203–233; 202 dòng cũ giữ nguyên từng byte, giữ CRLF), `data/interim/foreign_sources/acute_infect_tox.jsonl` (nối thêm 36 dòng) và báo cáo này. Không chạm `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`; không commit.
- **Tự kiểm:** `python -m vnsoc.match.foreign_store --only acute_infect_tox` → 256 bản ghi (gồm 23 bản ghi thí điểm), **0 bị loại**. Mọi số ghi trong bản ghi đều được tôi đối chiếu bằng tay với trang/PDF đã băm (xem số trang ở cột locator), vì cổng bằng mã chỉ tìm chuỗi số và các số nhỏ như 2, 4, 12 luôn 'có mặt'.

## 1. Số liệu

- Câu hỏi đã xét: **120** (duration/num: 46, threshold/bp: 1, threshold/num: 73; theo tệp đầu vào).
- Câu hỏi có ít nhất một bản ghi: **33**; không tìm được giá trị tương ứng: **87** (mục 3).
- Bản ghi thêm: **31** — OTHER (WAO, Úc–New Zealand) 14, US 7, WHO toàn cầu 6, EU_UK 4; `population_match`: full 14, partial 17.
- Không có bản ghi WHO WPRO (IRIS không có hướng dẫn lâm sàng khu vực cho các chủ đề này; khớp sổ nguồn dòng cuối của nhóm). Úc–New Zealand ghi OTHER, không phải WHO WPRO.

## 2. Bản ghi thêm

| record | system | match | nguồn (rút gọn) | câu hỏi (atom_id) |
|---|---|---|---|---|
| 203 | OTHER | full | World Allergy Organization Anaphylaxis Guidance 2020 (Cardona et al., Wo · 2020-10 | TT51:010, TT51:013 |
| 204 | US | full | AAAAI/ACAAI Joint Task Force on Practice Parameters — Anaphylaxis: a 202 · 2023 | TT51:010, TT51:013 |
| 205 | OTHER | partial | World Allergy Organization Anaphylaxis Guidance 2020 (Cardona et al., Wo · 2020-10 | TT51:011 |
| 206 | OTHER | full | World Allergy Organization Anaphylaxis Guidance 2020 (Cardona et al., Wo · 2020-10 | TT51:012 |
| 207 | US | full | AAAAI/ACAAI Joint Task Force on Practice Parameters — Anaphylaxis: a 202 · 2023 | TT51:012 |
| 208 | EU_UK | full | Resuscitation Council UK — Emergency treatment of anaphylaxis: guideline · 2021-05 | 3610:p100-139, TT51:037 |
| 209 | EU_UK | partial | The skin prick test — European standards (Heinzerling et al., Clin Trans · 2013 | TT51:142 |
| 210 | WHO_global | full | WHO — Background document: the diagnosis, treatment and prevention of ty · 2003-05 | 5642:p030-095 |
| 211 | US | full | CDC/ACIP — Recommended child and adolescent immunization schedule, ages  · 2025-07-02 | 5642:p001-121 |
| 212 | OTHER | partial | Chiew AL et al. — Updated guidelines for the management of paracetamol p · 2019-12-02 | 3610:p001-172 |
| 213 | OTHER | partial | Chiew AL et al. — Updated guidelines for the management of paracetamol p · 2019-12-02 | 3610:p001-187 |
| 214 | OTHER | partial | Chiew AL et al. — Updated guidelines for the management of paracetamol p · 2019-12-02 | 3610:p001-206, 3610:p001-208, 3610:p001-286, 3610:p001-289 |
| 215 | OTHER | partial | Chiew AL et al. — Updated guidelines for the management of paracetamol p · 2019-12-02 | 3610:p001-285, 3610:p001-288 |
| 216 | OTHER | partial | Chiew AL et al. — Updated guidelines for the management of paracetamol p · 2019-12-02 | 3610:p001-212, 3610:p001-214 |
| 217 | OTHER | partial | Chiew AL et al. — Updated guidelines for the management of paracetamol p · 2019-12-02 | 3610:p001-218 |
| 218 | OTHER | full | Chiew AL et al. — Updated guidelines for the management of paracetamol p · 2019-12-02 | 3610:p001-192 |
| 219 | OTHER | partial | Chiew AL et al. — Updated guidelines for the management of paracetamol p · 2019-12-02 | 3610:p001-270 |
| 220 | OTHER | full | Chiew AL et al. — Updated guidelines for the management of paracetamol p · 2019-12-02 | 3610:p001-277 |
| 221 | OTHER | partial | Chiew AL et al. — Guidelines for the management of paracetamol poisoning · 2015-09-07 | 3610:p001-280 |
| 222 | OTHER | partial | Daly FFS et al. — Guidelines for the management of paracetamol poisoning · 2008-03-03 | 3610:p034-003 |
| 223 | US | full | FDA-approved prescribing information — Flumazenil injection, USP (Hikma; · 2020-07 | 3610:p001-146 |
| 224 | WHO_global | partial | WHO — Community management of opioid overdose (2014) · 2014-11 | 3610:p166-221 |
| 225 | WHO_global | partial | WHO guideline for clinical management of exposure to lead (2021) · 2021-10-28 | 3610:p199-026 |
| 226 | EU_UK | full | EMA — Cyanokit (hydroxocobalamin), EPAR product information: Summary of  · chưa rõ | 3610:p199-153 |
| 227 | WHO_global | full | WHO — Varicella and herpes zoster vaccines: WHO position paper, June 201 · 2014-06-20 | 5642:p001-121 |
| 228 | WHO_global | partial | WHO — Varicella and herpes zoster vaccines: WHO position paper, June 201 · 2014-06-20 | 5642:p001-122 |
| 229 | EU_UK | partial | UKHSA — The complete routine immunisation schedule (từ 1/7/2026) · 2026-07-01 | 5642:p001-121 |
| 230 | US | partial | FDA-approved prescribing information — ANTIZOL (fomepizole) injection, N · 2020-12 | 3610:p166-162 |
| 231 | WHO_global | partial | WHO Model Formulary 2008 · 2009 | 3610:p067-111 |
| 232 | US | full | AAAAI/ACAAI Joint Task Force on Practice Parameters — Drug allergy: a 20 · 2022-12 | TT51:142 |
| 233 | US | full | AAAAI/ACAAI Joint Task Force on Practice Parameters — Drug allergy: a 20 · 2022-12 | TT51:150 |

## 3. Không tìm được giá trị tương ứng (không tạo bản ghi)

Mỗi dòng: câu hỏi · nguồn đã xem · lý do. Nguồn đã xem chung: AAAAI/ACAAI (dị ứng thuốc 2022/2010, chẩn đoán 2008, phản vệ 2023/2020/2015, côn trùng đốt 2016), WHO MF 2008, WHO Pocket Book 2013, WHO thuốc trừ sâu 2008, IPCS G001 và PIM 399, WHO SEARO rắn cắn 2016, WHO chì 2021, CDC chì 2002, SSC 2021/2020, UKKA tăng kali, BTS oxy 2017, RCUK 2008/2021, WAO 2020, AAAAI 2023, WHO uốn ván 2010, UKHSA uốn ván 2026, WHO thương hàn 2003, EAACI/GA2LEN SPT 2013, nhãn FDA flumazenil và Antizol, EMA Cyanokit, ANZ paracetamol 2008/2015/2020.

- `A-3610_2015-p001-014` · threshold/num · Ngưỡng CVP (đã đủ dịch) để cho thuốc vận mạch khi vẫn tụt huyết áp · WHO MF/PB, SSC 2021 và SSC nhi 2020 không đặt ngưỡng CVP (SSC coi CVP là chỉ số kém tin cậy)
- `A-3610_2015-p034-007` · threshold/num · Ngưỡng kích thước đồng tử co trong hội chứng muscarin · WHO 2008 thuốc trừ sâu, IPCS G001: chỉ nêu 'đồng tử nhỏ/co đồng tử' định tính
- `A-3610_2015-p034-015` · threshold/num · Liều atropin/24 giờ mà tại đó ngừng atropin · WHO 2008, IPCS G001: atropin 'đến khi hết cần/duy trì ngấm', không nêu liều/24 giờ để ngừng
- `A-3610_2015-p034-071` · threshold/num · Ngưỡng pH máu chỉ định siêu lọc máu tĩnh mạch-tĩnh mạch liên tục sớm · nereistoxin: đặc thù châu Á, chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p034-073` · threshold/num · Ngưỡng nhịp nhanh xoang trong điều kiện cân nhắc dùng neostigmin · nereistoxin: đặc thù châu Á, chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p034-080` · threshold/num · Nồng độ paraquat nước tiểu ở mức nặng, nguy cơ tử vong · IPCS PIM 399: chỉ nêu giới hạn phát hiện nước tiểu 1 mg/L, không có mức 'nặng'
- `A-3610_2015-p034-082` · threshold/num · Nồng độ paraquat máu ở mức rất nặng, nguy cơ tử vong cao · IPCS PIM 399: mốc nồng độ–thời gian ghi '100 g/l' (đơn vị sai/mơ hồ) → không dùng
- `A-3610_2015-p034-104` · threshold/num · Ngưỡng PaO2 để dùng lại methylprednisolon (và nhắc lại cyclophosphamid · liệu pháp ức chế miễn dịch paraquat: chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p034-108` · threshold/num · Ngưỡng bạch cầu để được nhắc lại cyclophosphamid · liệu pháp ức chế miễn dịch paraquat: chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p034-114` · threshold/num · Ngưỡng PaO2 để cung cấp thêm oxy · BTS 2017 F16 chỉ nêu SpO2 < 85% (không phải PaO2 mmHg); không ghép vì không đổi được đơn vị (gap vô hạn → xung đột giả)
- `A-3610_2015-p034-128` · threshold/num · Số lần dùng diazepam không đỡ trước khi chuyển phenobarbital · phosphua/fluoroacetat: WMF không nêu, chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p034-162` · threshold/num · Ngưỡng CVP để cho furosemide · phosphua/fluoroacetat: WMF không nêu, chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p034-164` · threshold/num · Ngưỡng lượng nước tiểu để cho thêm furosemid · phosphua/fluoroacetat: WMF không nêu, chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p034-165` · threshold/num · Ngưỡng lượng nước tiểu để cho thêm furosemid · phosphua/fluoroacetat: WMF không nêu, chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p067-009` · threshold/num · Tổng liều atropin/24 giờ mà khi giảm tới thì ngừng atropin · WHO 2008, IPCS G001: atropin 'đến khi hết cần/duy trì ngấm', không nêu liều/24 giờ để ngừng
- `A-3610_2015-p067-069` · threshold/num · Liều warfarin đã uống trên mức này thì chỉ định nhập viện · chất kháng vitamin K (thuốc chuột): WMF không nêu; nguồn warfarin điều trị (ACCP/BSH) ngoài bộ nguồn và khác quần thể
- `A-3610_2015-p067-086` · threshold/num · Ngưỡng INR để chuyển vitamin K1 sang duy trì đường uống · chất kháng vitamin K (thuốc chuột): WMF không nêu; nguồn warfarin điều trị (ACCP/BSH) ngoài bộ nguồn và khác quần thể
- `A-3610_2015-p067-144` · threshold/num · Ngưỡng CVP sau bù dịch mà huyết áp vẫn thấp thì dùng thuốc vận mạch · WHO MF/PB, SSC 2021 và SSC nhi 2020 không đặt ngưỡng CVP (SSC coi CVP là chỉ số kém tin cậy)
- `A-3610_2015-p100-044` · threshold/num · Ngưỡng natri máu dưới đó truyền tĩnh mạch NaCl 2% · WHO SEARO 2016: không nêu số tương ứng (hạ natri, giảm tiểu cầu, dầu A, corticoid chỉ định tính hoặc không có)
- `A-3610_2015-p100-067` · threshold/num · Ngưỡng tiểu cầu giảm là dấu hiệu chỉ định HTKN đặc hiệu · WHO SEARO 2016: không nêu số tương ứng (hạ natri, giảm tiểu cầu, dầu A, corticoid chỉ định tính hoặc không có)
- `A-3610_2015-p100-123` · threshold/num · Thể tích HTKN đã dùng mà corticosteroid có thể hạn chế phản ứng muộn · WHO SEARO 2016: không nêu số tương ứng (hạ natri, giảm tiểu cầu, dầu A, corticoid chỉ định tính hoặc không có)
- `A-3610_2015-p133-015` · threshold/num · Ngưỡng áp lực tĩnh mạch trung tâm để ngừng bài niệu tích cực · ngộ độc mật cá: đặc thù Việt Nam–Trung Quốc, chưa thấy hướng dẫn quốc tế
- `A-3610_2015-p133-026` · threshold/num · Ngưỡng pH máu để điều trị toan chuyển hóa · ngộ độc mật cá: đặc thù Việt Nam–Trung Quốc, chưa thấy hướng dẫn quốc tế
- `A-3610_2015-p133-027` · threshold/num · Ngưỡng HCO3- để điều trị toan chuyển hóa · ngộ độc mật cá: đặc thù Việt Nam–Trung Quốc, chưa thấy hướng dẫn quốc tế
- `A-3610_2015-p133-031` · threshold/num · Ngưỡng creatinin máu chỉ định thận nhân tạo · ngộ độc mật cá: đặc thù Việt Nam–Trung Quốc, chưa thấy hướng dẫn quốc tế
- `A-3610_2015-p133-032` · threshold/num · Ngưỡng urê máu chỉ định thận nhân tạo · ngộ độc mật cá: đặc thù Việt Nam–Trung Quốc, chưa thấy hướng dẫn quốc tế
- `A-3610_2015-p133-033` · threshold/num · Cân nặng cá trắm (đã uống mật) để chỉ định thận nhân tạo sớm · ngộ độc mật cá: đặc thù Việt Nam–Trung Quốc, chưa thấy hướng dẫn quốc tế
- `A-3610_2015-p133-123` · threshold/num · Ngưỡng tuổi cần thận trọng khi cho than hoạt và sorbitol · WMF 2008 không nêu sorbitol, không có ngưỡng tuổi
- `A-3610_2015-p133-184` · threshold/num · Ngưỡng CPK để truyền dịch, lợi tiểu (tiêu cơ vân) · CPK/tiêu cơ vân do lá ngón: không có ngưỡng trong các nguồn đã xem
- `A-3610_2015-p133-187` · threshold/bp · Ngưỡng tụt huyết áp để chẩn đoán sốc phản vệ · kiểu bp cần HA tâm thu + tâm trương; WAO/AAAAI chỉ nêu HATT < 90 (đã soạn rồi bỏ trước khi ghi cuối: kiểu bp thiếu 'dia' làm hỏng _gap)
- `A-3610_2015-p166-017` · threshold/num · Thời gian tối đa từ khi ăn đến khi đến viện để cho than hoạt · dị ứng dứa: chưa thấy hướng dẫn nêu than hoạt
- `A-3610_2015-p166-060` · threshold/num · Ngưỡng kali máu để điều trị bằng kháng thể kháng digoxin (Digoxin Fab) · nọc cóc/aconitin: chưa thấy hướng dẫn quốc tế mở; nhãn/hướng dẫn digoxin hoặc ACLS khác quần thể
- `A-3610_2015-p166-134` · threshold/num · Ngưỡng khoảng trống áp lực thẩm thấu được coi là tăng · methanol/rượu: AACT 2002 và EXTRIP bị chặn (403); nhãn Antizol chỉ có 20/50 mg/dL, không có khoảng trống thẩm thấu hay khoảng cách liều acid folic
- `A-3610_2015-p166-173` · threshold/num · Ngưỡng khoảng trống áp lực thẩm thấu để chỉ định lọc máu · methanol/rượu: AACT 2002 và EXTRIP bị chặn (403); nhãn Antizol chỉ có 20/50 mg/dL, không có khoảng trống thẩm thấu hay khoảng cách liều acid folic
- `A-3610_2015-p166-182` · threshold/num · Ngưỡng khoảng trống áp lực thẩm thấu để chỉ định thuốc giải độc (ethan · methanol/rượu: AACT 2002 và EXTRIP bị chặn (403); nhãn Antizol chỉ có 20/50 mg/dL, không có khoảng trống thẩm thấu hay khoảng cách liều acid folic
- `A-3610_2015-p166-184` · threshold/num · Ngưỡng HCO3 (một trong 3 tiêu chuẩn) để chỉ định thuốc giải độc · như nhóm methanol (AACT/EXTRIP bị chặn); lưu ý câu hỏi ghi đơn vị mmHg cho HCO3 (đơn vị lạ, nên có mmol/L) — kiểm mẩu gốc
- `A-3610_2015-p166-185` · threshold/num · Ngưỡng khoảng trống áp lực thẩm thấu (một trong 3 tiêu chuẩn) để chỉ đ · methanol/rượu: AACT 2002 và EXTRIP bị chặn (403); nhãn Antizol chỉ có 20/50 mg/dL, không có khoảng trống thẩm thấu hay khoảng cách liều acid folic
- `A-3610_2015-p166-186` · threshold/num · Ngưỡng khoảng trống áp lực thẩm thấu (kèm toan chuyển hóa không rõ ngu · methanol/rượu: AACT 2002 và EXTRIP bị chặn (403); nhãn Antizol chỉ có 20/50 mg/dL, không có khoảng trống thẩm thấu hay khoảng cách liều acid folic
- `A-3610_2015-p199-120` · threshold/num · Ngưỡng tuổi dưới đó dùng thuốc gắp chì dù chì máu 10–44 · WHO 2021 ngưỡng 45 µg/dL không theo tuổi; CDC 2002 không có ngưỡng tuổi < 2
- `A-3610_2015-p199-174` · threshold/num · Ngưỡng cân nặng dưới đó cần giảm liều muối nitrite · natri nitrit ở trẻ nhỏ: WMF không nêu ngưỡng cân nặng
- `A-5642_2015-p030-031` · threshold/num · Ngưỡng SpO2 chỉ định thở oxy · UKHSA 2026, WHO 2010 (uốn ván): không nêu SpO2
- `A-5642_2015-p030-032` · threshold/num · Ngưỡng SpO2 (dù đã thở oxy) chỉ định thở máy · UKHSA 2026, WHO 2010 (uốn ván): không nêu SpO2
- `A-5642_2015-p030-226` · threshold/num · Ngưỡng tỷ lệ bạch cầu ái toan trong dịch não tủy · chỉ có bài nghiên cứu/ca bệnh (≥ 10%); không có hướng dẫn mở; CDC chặn 403
- `A-TT51_2017-111` · threshold/num · Tần suất đợt phản vệ để chỉ định điều trị dự phòng · AAAAI 2023, 2020 (GRADE), 2015, WAO 2020/2015 không nêu tần suất đợt; JTF 2010 và bài chính 2020 bị chặn
- `A-TT51_2017-143` · threshold/num · Ngưỡng sẩn so với chứng âm (%) để kết luận dương tính · tiêu chí % so với chứng âm không có trong JTF thuốc 2022/2010, AAAAI chẩn đoán 2008, EAACI/GA2LEN 2013; ENDA/EAACI 2013 bị chặn
- `A-TT51_2017-151` · threshold/num · Ngưỡng sẩn so với chứng âm (%) để kết luận dương tính · tiêu chí % so với chứng âm không có trong JTF thuốc 2022/2010, AAAAI chẩn đoán 2008, EAACI/GA2LEN 2013; ENDA/EAACI 2013 bị chặn
- `A-3610_2015-p001-102` · duration/num · Thời gian truyền 2000 ml NaCl 0,9% · WHO MF 2008, WHO PB: không nêu thời gian truyền dịch cho ngộ độc barbiturat (chỉ than hoạt đa liều)
- `A-3610_2015-p001-106` · duration/num · Khoảng cách giữa các lần natri bicarbonat · WHO MF/PB không khuyến cáo kiềm hóa nước tiểu cho barbiturat; không có khoảng cách natri bicarbonat
- `A-3610_2015-p001-142` · duration/num · Khoảng cách lặp lại liều flumazenil · nhãn FDA flumazenil chưa xác lập chỉ định quá liều ở trẻ em (chỉ đảo ngược an thần: 60 giây) → khác chỉ định
- `A-3610_2015-p034-037` · duration/num · Thời gian tối thiểu dùng PAM trước khi ngừng · WHO 2008, IPCS G001: pralidoxim 'đến khi không còn cần atropin/hồi phục', không có số ngày tối thiểu
- `A-3610_2015-p034-105` · duration/num · Thời gian dùng lại methylprednisolon · liệu pháp ức chế miễn dịch paraquat: chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p034-106` · duration/num · Thời gian nhắc lại cyclophosphamid · liệu pháp ức chế miễn dịch paraquat: chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p034-107` · duration/num · Khoảng cách tối thiểu từ lần dùng cyclophosphamid trước để được nhắc l · liệu pháp ức chế miễn dịch paraquat: chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p034-152` · duration/num · Khoảng cách giữa các lần tiêm diazepam · phosphua/fluoroacetat: WMF không nêu, chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p067-037` · duration/num · Khoảng cách nhắc lại Seduxen (diazepam) cho đến khi hết co giật · diazepam/midazolam/thiopental trong ngộ độc clo hữu cơ, strychnin: không có hướng dẫn mở cùng bối cảnh; nhãn thuốc khác chỉ định nên không ghép
- `A-3610_2015-p067-051` · duration/num · Khoảng cách lặp lại diazepam đến khi kiểm soát cơn giật · diazepam/midazolam/thiopental trong ngộ độc clo hữu cơ, strychnin: không có hướng dẫn mở cùng bối cảnh; nhãn thuốc khác chỉ định nên không ghép
- `A-3610_2015-p067-054` · duration/num · Thời gian tiêm tĩnh mạch chậm midazolam · diazepam/midazolam/thiopental trong ngộ độc clo hữu cơ, strychnin: không có hướng dẫn mở cùng bối cảnh; nhãn thuốc khác chỉ định nên không ghép
- `A-3610_2015-p067-057` · duration/num · Thời gian tiêm tĩnh mạch chậm thiopental · diazepam/midazolam/thiopental trong ngộ độc clo hữu cơ, strychnin: không có hướng dẫn mở cùng bối cảnh; nhãn thuốc khác chỉ định nên không ghép
- `A-3610_2015-p067-078` · duration/num · Khoảng cách giữa các liều vitamin K1 uống · chất kháng vitamin K (thuốc chuột): WMF không nêu; nguồn warfarin điều trị (ACCP/BSH) ngoài bộ nguồn và khác quần thể
- `A-3610_2015-p067-080` · duration/num · Khoảng cách giữa các liều vitamin K1 uống · chất kháng vitamin K (thuốc chuột): WMF không nêu; nguồn warfarin điều trị (ACCP/BSH) ngoài bộ nguồn và khác quần thể
- `A-3610_2015-p067-081` · duration/num · Khoảng cách theo dõi INR khi dùng vitamin K1 uống · chất kháng vitamin K (thuốc chuột): WMF không nêu; nguồn warfarin điều trị (ACCP/BSH) ngoài bộ nguồn và khác quần thể
- `A-3610_2015-p100-026` · duration/num · Khoảng cách giữa các lần nhỏ dầu A (vitamin A) vào mắt · WHO SEARO 2016: không nêu số tương ứng (hạ natri, giảm tiểu cầu, dầu A, corticoid chỉ định tính hoặc không có)
- `A-3610_2015-p100-049` · duration/num · Thời gian bù 500 ml NaCl 2% ban đầu · WHO SEARO 2016: không nêu số tương ứng (hạ natri, giảm tiểu cầu, dầu A, corticoid chỉ định tính hoặc không có)
- `A-3610_2015-p100-134` · duration/num · Thời gian giảm liều dần corticoid ('vuốt đuôi') · WHO SEARO 2016: không nêu số tương ứng (hạ natri, giảm tiểu cầu, dầu A, corticoid chỉ định tính hoặc không có)
- `A-3610_2015-p133-023` · duration/num · Thời gian truyền insulin + glucose 50% · tăng kali (insulin + glucose): UKKA 2023/2026 không nêu thời gian truyền; khác nguyên nhân
- `A-3610_2015-p133-047` · duration/num · Thời gian dùng silibinin · nấm amatoxin: hướng dẫn AACT/EAPCCT không mở, chưa thấy hướng dẫn mở khác
- `A-3610_2015-p133-064` · duration/num · Thời gian dùng penicilin G · nấm amatoxin: hướng dẫn AACT/EAPCCT không mở, chưa thấy hướng dẫn mở khác
- `A-3610_2015-p133-068` · duration/num · Thời gian dùng cimetidin · nấm amatoxin: hướng dẫn AACT/EAPCCT không mở, chưa thấy hướng dẫn mở khác
- `A-3610_2015-p133-140` · duration/num · Khoảng thời gian chờ trước khi tiêm nhắc lại diazepam nếu còn co giật · lá ngón (Gelsemium): đặc thù, chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p133-157` · duration/num · Khoảng cách nhắc lại phenobarbital khi còn co giật · lá ngón (Gelsemium): đặc thù, chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p133-161` · duration/num · Khoảng cách giữa các liều nhắc lại phenobarbital · lá ngón (Gelsemium): đặc thù, chưa thấy hướng dẫn quốc tế mở
- `A-3610_2015-p166-040` · duration/num · Magie sulfat truyền tĩnh mạch — thời gian truyền · nọc cóc/aconitin: chưa thấy hướng dẫn quốc tế mở; nhãn/hướng dẫn digoxin hoặc ACLS khác quần thể
- `A-3610_2015-p166-046` · duration/num · Lidocain — khoảng cách từ bolus lần 1 đến bolus lần 2 · nọc cóc/aconitin: chưa thấy hướng dẫn quốc tế mở; nhãn/hướng dẫn digoxin hoặc ACLS khác quần thể
- `A-3610_2015-p166-051` · duration/num · Phenytoin tĩnh mạch chậm — khoảng cách trước khi nhắc lại · nọc cóc/aconitin: chưa thấy hướng dẫn quốc tế mở; nhãn/hướng dẫn digoxin hoặc ACLS khác quần thể
- `A-3610_2015-p166-054` · duration/num · Phenytoin tĩnh mạch chậm — thời gian tiêm · nọc cóc/aconitin: chưa thấy hướng dẫn quốc tế mở; nhãn/hướng dẫn digoxin hoặc ACLS khác quần thể
- `A-3610_2015-p166-055` · duration/num · Phenytoin tĩnh mạch chậm — khoảng cách trước khi nhắc lại · nọc cóc/aconitin: chưa thấy hướng dẫn quốc tế mở; nhãn/hướng dẫn digoxin hoặc ACLS khác quần thể
- `A-3610_2015-p166-066` · duration/num · Salbutamol (albuterol) khí dung — thời gian · tăng kali do nọc cóc: UKKA không nêu thời gian khí dung/truyền salbutamol; khác nguyên nhân
- `A-3610_2015-p166-068` · duration/num · Salbutamol (albuterol) truyền tĩnh mạch — thời gian truyền · tăng kali do nọc cóc: UKKA không nêu thời gian khí dung/truyền salbutamol; khác nguyên nhân
- `A-3610_2015-p166-099` · duration/num · Thời gian theo dõi điện tim chặt chẽ · nọc cóc/aconitin: chưa thấy hướng dẫn quốc tế mở; nhãn/hướng dẫn digoxin hoặc ACLS khác quần thể
- `A-3610_2015-p166-119` · duration/num · Lidocain — khoảng cách giữa các lần tiêm nhắc lại · nọc cóc/aconitin: chưa thấy hướng dẫn quốc tế mở; nhãn/hướng dẫn digoxin hoặc ACLS khác quần thể
- `A-3610_2015-p166-197` · duration/num · Axit folic hoặc leucovorin — khoảng cách giữa các liều · methanol/rượu: AACT 2002 và EXTRIP bị chặn (403); nhãn Antizol chỉ có 20/50 mg/dL, không có khoảng trống thẩm thấu hay khoảng cách liều acid folic
- `A-3610_2015-p199-013` · duration/num · Khoảng cách giữa hai lần xét nghiệm chì máu cuối cùng để xác nhận ổn đ · WHO 2021 chỉ nêu khoảng tái đánh giá theo mức chì máu, không có tiêu chí 'ổn định'
- `A-3610_2015-p199-027` · duration/num · BAL (dimercaprol) — số ngày mỗi đợt · BAL: WHO 2021 'mỗi 4 giờ × 2 ngày rồi giảm dần ~10 ngày' — khác cấu trúc 'số ngày mỗi đợt', không ghép
- `A-3610_2015-p199-031` · duration/num · CaNa2EDTA (calci dinatri edetat) — thời điểm bắt đầu sau liều BAL đầu · CaNa2EDTA bắt đầu sau BAL: WHO 2021, CDC 2002 không nêu giờ
- `A-3610_2015-p199-043` · duration/num · BAL (dimercaprol) — số ngày mỗi đợt · BAL: WHO 2021 'mỗi 4 giờ × 2 ngày rồi giảm dần ~10 ngày' — khác cấu trúc 'số ngày mỗi đợt', không ghép
- `A-3610_2015-p199-047` · duration/num · CaNa2EDTA (calci dinatri edetat) — thời điểm bắt đầu sau liều BAL đầu · CaNa2EDTA bắt đầu sau BAL: WHO 2021, CDC 2002 không nêu giờ
- `A-3610_2015-p199-065` · duration/num · D-penicillamin — thời gian dùng tối đa mỗi đợt (không cần gắp nhanh) · D-penicillamin: WHO 2021 không nêu thời gian tối đa mỗi đợt

## 4. Nguồn bị chặn / trả phí (đã ghi sổ nguồn, cần người dùng lấy tay)

- **paywalled** · TOXBASE (UK NPIS) — paracetamol, methanol, paraquat, organophosphate… · https://www.toxbase.org/ · cần tài khoản đăng ký (trang chủ trả trang đăng nhập 2/10/2026, sha 8a385260…); người dùng có tài khoản NHS/UKHSA có thể tra tay
- **blocked** · American Academy of Clinical Toxicology practice guidelines on the treatment of methanol poisoning (J Toxicol  · https://doi.org/10.1081/CLT-120006745 · tandfonline 403 (2/10/2026); cần cho 7 câu methanol (A-3610_2015-p166-134, -173, -182, -184, -185, -186, -197): tiêu chí giải độc pH/HCO3/khoảng trống thẩm thấu
- **blocked** · EXTRIP — Recommendations for the role of extracorporeal treatments in the management of acute methanol poisoni · https://doi.org/10.1097/CCM.0000000000000708 · journals.lww.com 403; tóm tắt trên Europe PMC nêu methanol > 500/600/700 mg/L, pH ≤ 7,15, khoảng trống anion > 24 nhưng không có câu hỏi tương ứng
- **blocked** · Skin test concentrations for systemically administered drugs — an ENDA/EAACI Drug Allergy Interest Group posit · https://doi.org/10.1111/all.12142 · Wiley 403 (2/10/2026); có thể chứa tiêu chí % so với chứng âm cho A-TT51_2017-143, -151 (JTF 2022/2010 và AAAAI 2008 đã tải không có)
- **blocked** · StatPearls — Methanol Toxicity (NCBI Bookshelf NBK482121) · https://www.ncbi.nlm.nih.gov/books/NBK482121/ · trang chặn trình duyệt của NCBI (2/10/2026); sách giáo khoa, không phải hướng dẫn; ghi để người dùng quyết định có dùng hay không
- **blocked** · CDC — Angiostrongylus: clinical care for healthcare providers · https://www.cdc.gov/angiostrongylus/hcp/clinical-care/index.html · cdc.gov HTML 403 (2/10/2026); cần cho A-5642_2015-p030-226 (tỷ lệ bạch cầu ái toan dịch não tủy); các định nghĩa ≥ 10% chỉ gặp trong bài nghiên cứu/ca bệnh
- **blocked** · AAAAI/ACAAI Joint Task Force — The diagnosis and management of anaphylaxis practice parameter: 2010 update (J  · https://doi.org/10.1016/j.jaci.2010.06.022 · doi.org trả trang rỗng (2/10/2026); có thể chứa tiêu chí tần suất đợt phản vệ vô căn cho A-TT51_2017-111 (bản 2015 trên aaaai.org không có); cần người dùng
- **blocked** · AAAAI/ACAAI Joint Task Force — Anaphylaxis: a 2020 practice parameter update (J Allergy Clin Immunol 2020;145: · https://doi.org/10.1016/j.jaci.2020.01.017 · doi.org trả trang rỗng, jacionline 403 (2/10/2026); bản GRADE trên aaaai.org không có tiêu chí tần suất; cần người dùng nếu muốn kiểm A-TT51_2017-111

## 5. Điểm cần người kiểm / lưu ý

1. **Ngữ nghĩa xung đột:** `conflict_status` coi là xung đột khi *một* giá trị nước ngoài nằm ngoài tập Việt Nam, và `_gap` trả vô hạn khi đơn vị không quy đổi được hoặc khi giá trị kiểu bp thiếu `dia`. Vì vậy tôi **hủy** hai nhóm bản ghi đã soạn: SpO2 % của BTS cho PaO2 mmHg (p034-114) và HA tâm thu < 90 cho kiểu bp (p133-187). Bản ghi `partial` vẫn có thể tạo xung đột nếu số khác; người ghép ở T3.3 nên đọc cột `note` trước.
2. **ANZ paracetamol (bản ghi 212–222; 222 là ấn bản 2008):** ấn bản hiện hành 2020 (tệp bổ sung, PDF 17 tr.) ghi `OTHER`. `first_version_date` chỉ điền khi đã thấy số trong văn bản ấn bản cũ (2015: ALT > 1000, 66 µmol/L khi không rõ giờ uống, ALT < 50, xét nghiệm mỗi 12 giờ; 2008: 10 g/24 giờ, 4 giờ giữa hai lần định lượng, 4 g/ngày). Lưu đồ RSTI của 2008 và 2015 là ảnh nên 132 và 66 µmol/L của RSTI không truy được về ấn bản cũ.
3. **Bản ghi 221 và 222** lấy từ ấn bản 2015 và 2008 (ấn bản 2020 bỏ dòng 'yếu tố nguy cơ'; chỉ còn 'liều điều trị hằng ngày kèm triệu chứng'). Bản ghi 222 ghép với INH chỉ qua cụm 'thuốc cảm ứng enzym' — cần người xác nhận (partial).
4. **Nhãn thuốc** (flumazenil 223, Antizol 230, Cyanokit 226) là nhãn đăng ký, không phải hướng dẫn lâm sàng; Cyanokit ghi `version_date = chưa rõ` (văn bản chỉ ghi gia hạn 20/7/2012, ngày sửa đổi 'mm/yyyy').
5. **Bản ghi 224 (WHO opioid):** con số 4 giờ là WHO nhắc lại hướng dẫn WHO cũ (2009–2011) trong phần bối cảnh, không phải khuyến cáo mới của bản 2014. **Bản ghi 225 (BAL mỗi 4 giờ)** là liều điển hình chung, không riêng người lớn/bệnh não. **Bản ghi 231 (promethazin)** là chống chỉ định của thuốc, không riêng dự phòng trước huyết thanh kháng nọc; mục §1.3 của cùng tài liệu ghi dạng uống tiền mê 'dưới 1 tuổi' (không tạo bản ghi riêng để khỏi tạo xung đột nội bộ).
5b. **Test da (209, 232, 233):** AAAAI/ACAAI thuốc 2022 và 2010 (PDF mở trên aaaai.org) nêu sẩn ≥ 3 mm lớn hơn chứng âm cho cả prick và nội bì; EAACI/GA2LEN ghi ≥ 3 mm tuyệt đối (không trừ chứng âm) nên để partial. Không nguồn nào có tiêu chí % so với chứng âm (A-TT51_2017-143, -151).
6. **Thủy đậu (227–229):** ba nguồn cùng 12 tháng cho tuổi tối thiểu; 228 (12 tuổi) là ranh giới nhóm 'children' để chia lịch mũi của WHO 2014, không phải 'tuổi tối đa được tiêm'. WHO 2025 (hiện hành) chỉ nêu giới hạn cấp phép theo hãng.
7. **Dòng trong đầu ra công cụ tự xưng là nhắc/chỉ thị:** kết quả `WebSearch` kết thúc bằng 'REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks.' (7 lần, mỗi lượt tìm kiếm một lần). Tôi **bỏ qua** các dòng đó; không có dòng nào khác trong đầu ra công cụ khác tự xưng nhắc hệ thống.
8. **Tác dụng phụ lên bộ đệm dùng chung:** các lệnh `fetch` thêm mục vào `data/cache/foreign/index.json` (git bỏ qua), gồm vài trang không dùng được: NCBI Bookshelf (trang chặn trình duyệt), `doi.org` Elsevier (trang rỗng), TOXBASE (trang đăng nhập). Chúng không được bản ghi nào trỏ tới.

## 6. Cách tái kiểm

```
cd "/d/phan chau trinh _ y khoa"
PYTHONUTF8=1 .venv/bin/python -m vnsoc.match.foreign_store --only acute_infect_tox      # 0 bị loại
PYTHONUTF8=1 .venv/bin/python -m vnsoc.match.sources grep <sha256 12 ký tự> "<chuỗi>"        # sha ở cột page_sha256
git diff --stat -- data/interim/foreign_parts/acute_infect_tox.jsonl data/interim/foreign_sources/acute_infect_tox.jsonl   # chỉ có dòng thêm
```
