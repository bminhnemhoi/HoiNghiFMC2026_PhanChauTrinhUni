# Thu thập có mục tiêu giá trị nước ngoài, vòng 2 (T2.6b, `_u`) — nhóm `dengue_hfmd`

- **Ngày:** 2026-10-02 · **Người làm:** counterpart-matcher (agent AI). Đầu vào: `logs/wf/collect/dengue_hfmd_targets_u.md` (100 câu hỏi; danh sách không kèm giá trị Bộ Y tế; không đọc tệp mẩu, không đọc `data/runs/`, không đọc lý do của các lô xét cặp — chỉ đọc mã bản ghi đã bị loại để không thêm lại).
- **Đầu ra:** `data/interim/foreign_parts/dengue_hfmd.jsonl` (nối thêm 53 dòng, bản ghi 126–178; 125 dòng cũ giữ nguyên từng byte, LF), `data/interim/foreign_sources/dengue_hfmd.jsonl` (nối thêm 2 dòng) và báo cáo này. Không chạm `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`; không commit.
- **Tự kiểm:** `python -m vnsoc.match.foreign_store --only dengue_hfmd` → 198 bản ghi (gồm 20 bản ghi thí điểm), **0 bị loại**. Mọi số và tên thuốc đều được tôi đối chiếu bằng mắt với trang PDF đã băm (trang ghi ở locator); cổng mã chỉ tìm chuỗi trong toàn văn nên không đủ làm bằng chứng một mình (xem mục 5).
- **Quy tắc D41(1) (nhãn thuốc):** không bản ghi nào dùng FDA PI/DailyMed/EMA SmPC; không có gì phải xóa. Mỗi lựa chọn thuốc/dịch tương đương là một mục `drugs` riêng, `text` của mục chỉ nêu đúng thuốc của mục (không ghi 'A và/hoặc B').
- **Note:** mỗi bản ghi ghi atom_id đầy đủ của mọi câu hỏi nó trả lời (kiểm bằng `ATOM_ID_RE`; mọi atom_id thuộc tệp đầu vào).

## 1. Số liệu

- Câu hỏi đã xét: **100/100** (first_line/drugs 44, threshold/num 56; theo tệp đầu vào). Không có câu hỏi 'chưa xét'.
- Câu hỏi có ít nhất một bản ghi: **32** (thuốc 22, ngưỡng 10); không tìm được giá trị tương ứng: **68** (mục 3).
- Bản ghi thêm: **53** — WHO_global 36 (WHO 2025: 2, WHO/TDR 2012: 13, WHO 2009: 12, WHO Pocket book 2013: 9), OTHER 12 (WHO SEARO 2011), WHO_WPRO 3 (tài liệu tập huấn 2013), US 2 (CDC 2024); EU_UK 0 (không có hướng dẫn dengue của Anh/EU, như sổ nguồn). `population_match`: full 23, partial 30.
- WHO SEARO ghi `OTHER` (WHO khu vực Đông Nam Á, không phải WPRO), theo cách kho đang ghi.

## 2. Bản ghi thêm

| record | system | match | nguồn | vị trí (rút gọn) | giá trị | câu hỏi (atom_id) |
|---|---|---|---|---|---|---|
| 126 | WHO_global | full | WHO 2025 arbovirus | Recommendations summary PDF p.15; §4.2.1 paracetamol PDF p.42 (in 2… | paracetamol / metamizole | p001-019 |
| 127 | WHO_global | full | WHO 2009 dengue | Ch.2 §2.3.2.1 Group A (home care), PDF p.46 (in 34) | paracetamol | p001-019 |
| 128 | WHO_global | full | WHO/TDR 2012 handbook | §2.2.1 Group A treatment, PDF p.35 (in 25) | paracetamol | p001-019 |
| 129 | OTHER | full | WHO SEARO 2011 | Ch.6 Box 12 handout for home care (fever), PDF p.59 (in 44) | paracetamol | p001-019 |
| 130 | WHO_global | partial | WHO Pocket book 2013 | §6.10 Dengue – treatment (home care), PDF p.212 (in 188) | paracetamol | p001-019 |
| 131 | WHO_global | full | WHO 2009 dengue | Ch.2 §2.3.2.1 Group A (home care), PDF p.46 (in 34) | oral-rehydration-salts | p001-027 |
| 132 | OTHER | full | WHO SEARO 2011 | Ch.6 Box 12 handout for home care (fluids), PDF p.59 (in 44) | oral-rehydration-salts | p001-027 |
| 133 | WHO_global | partial | WHO Pocket book 2013 | §6.10 Dengue – treatment (home care), PDF p.212 (in 188) | oral-rehydration-salts | p001-027 |
| 134 | WHO_global | full | WHO Pocket book 2013 | §6.10.1 Severe dengue – fluid management, patients in shock, PDF p.… | ringer-lactate / sodium-chloride | p001-097, p001-186, p001-207 |
| 135 | WHO_global | full | WHO 2009 dengue | Textbox M choice of IV fluids for resuscitation, PDF p.62 (in 50); … | sodium-chloride | p001-097, p001-186, p001-432 |
| 136 | WHO_global | full | WHO/TDR 2012 handbook | Textbox L choice of IV fluids for resuscitation, PDF p.121 (in 111)… | sodium-chloride | p001-097, p001-186, p001-432 |
| 137 | WHO_WPRO | partial | WHO WPRO 2013 (tập huấn) | Module 8A session 8.3A slide 10 (what IV fluids to give), PDF p.51 … | sodium-chloride | p001-097, p001-186, p001-432 |
| 138 | WHO_global | partial | WHO 2009 dengue | Textbox M choice of IV fluids for resuscitation (colloids), PDF p.6… | dextran / hydroxyethyl-starch / gelatin | p001-115 |
| 139 | WHO_global | partial | WHO/TDR 2012 handbook | Textbox L choice of IV fluids for resuscitation (colloids), PDF p.1… | dextran / hydroxyethyl-starch / gelatin | p001-115 |
| 140 | OTHER | partial | WHO SEARO 2011 | Ch.6 IV fluid therapy in DHF (general principles), PDF p.61 (in 46) | dextran / hydroxyethyl-starch | p001-115 |
| 141 | OTHER | partial | WHO SEARO 2011 | Ch.6 management of fluid overload, PDF p.68 (in 53) | furosemide | p001-277, p001-279, p001-423, p071-067 |
| 142 | WHO_global | full | WHO 2009 dengue | Ch.2 §2.3.3.1 fluid overload (action plan), PDF p.55 (in 43) | furosemide | p001-417 |
| 143 | WHO_global | full | WHO/TDR 2012 handbook | §2.3.2 fluid overload, scenario 1, PDF p.55 (in 45) | furosemide | p001-417 |
| 144 | WHO_global | partial | WHO/TDR 2012 handbook | §2.3.2 pulmonary oedema and ARDS, PDF p.56 (in 46); thuốc nêu ở §2.… | furosemide | p001-423 |
| 145 | WHO_global | partial | WHO Pocket book 2013 | §6.10.1 treatment of fluid overload, PDF p.216 (in 192) | furosemide | p001-417, p001-423 |
| 146 | OTHER | partial | WHO SEARO 2011 | Ch.6 management in hospital (correction of laboratory abnormalities… | sodium-bicarbonate | p001-325, p036-082 |
| 147 | WHO_global | partial | WHO 2009 dengue | Ch.2 §2.3.3.2 other complications of dengue, PDF p.55 (in 43) | sodium-bicarbonate | p001-325 |
| 148 | WHO_global | partial | WHO/TDR 2012 handbook | §2.2.3.6 metabolic acidosis, PDF p.47 (in 37) | sodium-bicarbonate | p001-325 |
| 149 | OTHER | partial | WHO SEARO 2011 | Ch.6 Box 14 laboratory investigations ABCS (C – calcium), PDF p.64 … | calcium-gluconate | p001-330 |
| 150 | OTHER | full | WHO SEARO 2011 | Ch.6 management of encephalopathy, PDF p.69 (in 54) | lactulose | p001-362, p001-499 |
| 151 | WHO_global | partial | WHO Pocket book 2013 | §6.10.1 supportive care PDF p.216 (in 192) → Chart 9 convulsions, P… | diazepam | p001-388 |
| 152 | WHO_global | partial | WHO Pocket book 2013 | §6.10.1 supportive care PDF p.216 (in 192) → Chart 9 convulsions, P… | phenobarbital / phenytoin | p001-392 |
| 153 | WHO_global | partial | WHO/TDR 2012 handbook | §2.2.3.3 treatment of haemorrhagic complications, PDF p.45 (in 35) | adrenaline | p071-106 |
| 154 | WHO_global | partial | WHO/TDR 2012 handbook | §2.3.2 fluid overload, scenarios 4 and 5, PDF p.56 (in 46) | dopamine | p036-271, p036-341 |
| 155 | OTHER | full | WHO SEARO 2011 | Ch.6 Box 12 handout for home care (fever), PDF p.59 (in 44) | >39 °C | p001-017 |
| 156 | WHO_global | partial | WHO Pocket book 2013 | §10.3 Management of fever – antipyretic treatment, PDF p.329 (in 305) | >=39 °C | p001-017 |
| 157 | WHO_global | full | WHO 2009 dengue | Ch.2 §2.3.2.1 Group A (return immediately), PDF p.46 (in 34) | >4–6 h | p001-038 |
| 158 | WHO_global | full | WHO/TDR 2012 handbook | §2.2.1 Group A (return immediately), PDF p.35 (in 25) | >4–6 h | p001-038 |
| 159 | OTHER | full | WHO SEARO 2011 | Ch.6 Box 11 warning signs; Box 12 home care handout, PDF p.59 (in 44) | 4–6 h | p001-038 |
| 160 | WHO_global | partial | WHO 2025 arbovirus | §5.2.2.3 practical info – CRT standardization protocol, PDF p.68 (i… | >3 s | p001-065 |
| 161 | WHO_global | full | WHO/TDR 2012 handbook | §1.1.4 severe dengue – compensated shock, PDF p.14 (in 4) | >2 s | p001-065 |
| 162 | WHO_global | full | WHO 2009 dengue | Ch.2 §2.1.4 severe dengue (circulatory compromise or shock), PDF p.… | >3 s | p001-065 |
| 163 | WHO_global | full | WHO 2009 dengue | Textbox D haemodynamic assessment (compensated shock), PDF p.59 (in… | >2 s | p001-065 |
| 164 | OTHER | partial | WHO SEARO 2011 | Ch.4 clinical manifestations of DHF (shock), PDF p.36 (in 21) | >3 s | p001-065 |
| 165 | WHO_WPRO | partial | WHO WPRO 2013 (tập huấn) | Module 6 slide 6 haemodynamic assessment, PDF p.38 (in 26) | >2 s | p001-065 |
| 166 | US | partial | CDC 2024 pocket guide | Hemodynamic assessment table (compensated shock), PDF p.7 | >2 s | p001-065 |
| 167 | WHO_global | full | WHO Pocket book 2013 | §6.10.1 severe dengue – diagnosis (circulatory compromise or shock)… | >3 s | p001-065 |
| 168 | US | partial | CDC 2024 pocket guide | Group B2 algorithm (dengue with warning signs), PDF p.4 | >1 ml/kg/h | p001-086 |
| 169 | WHO_global | full | WHO 2009 dengue | Ch.2 treatment of hypotensive shock, PDF p.50 (in 38) | >50 % | p001-228 |
| 170 | WHO_global | full | WHO/TDR 2012 handbook | §2.2.3.1 treatment of profound (hypotensive) shock, PDF p.41 (in 31) | >50 % | p001-228 |
| 171 | WHO_global | partial | WHO 2009 dengue | Ch.2 treatment of haemorrhagic complications, PDF p.53 (in 41) | 40–60 ml/kg | p001-303 |
| 172 | WHO_global | partial | WHO/TDR 2012 handbook | §2.2.3.3 treatment of haemorrhagic complications, PDF p.45 (in 35) | 40–60 ml/kg | p001-303 |
| 173 | WHO_WPRO | partial | WHO WPRO 2013 (tập huấn) | Module 8C slide 5 emergency treatment – bleeding, PDF p.59 (in 47) | <5–7 day | p001-309 |
| 174 | OTHER | partial | WHO SEARO 2011 | Ch.6 management in hospital (correction of laboratory abnormalities… | <7.35 pH | p001-323 |
| 175 | WHO_global | partial | WHO 2009 dengue | Ch.2 §2.3.3.2 other complications of dengue, PDF p.55 (in 43) | <7.15 pH | p001-323 |
| 176 | WHO_global | partial | WHO/TDR 2012 handbook | §2.2.3.6 metabolic acidosis, PDF p.47 (in 37) | <7.1 pH | p001-323 |
| 177 | OTHER | partial | WHO SEARO 2011 | Ch.6 management in hospital (correction of laboratory abnormalities… | <15 mmol/L | p001-324 |
| 178 | WHO_global | full | WHO Pocket book 2013 | §6.10.1 severe dengue – supportive care, PDF p.216 (in 192) | <45 mg/dL | p001-327 |

(atom_id trong bảng rút gọn bỏ tiền tố `A-2760_2023-`; trong note bản ghi luôn ghi đầy đủ.)

## 3. Không tìm được giá trị tương ứng (không tạo bản ghi)

Số trang trong mục này là trang PDF. Nguồn đã xem cho mọi câu hỏi: WHO 2025 arbovirus (hiện hành), WHO/TDR 2012, WHO 2009, WHO 1997, WHO Pocket book 2013 (§6.10, Chart 9, §10.3), WHO WPRO 2013 (tập huấn), WHO SEARO 2011, CDC 2024 pocket guide. Mỗi dòng: câu hỏi · lý do (nguồn cụ thể khi có).

### 3a. Thuốc đầu tay (22)
- `A-2760_2023-p001-117` · cao phân tử thay thế khi không có Dextran 40/70, HES 6% 200 · không nguồn nào nêu tình huống thiếu các dung dịch này; SEARO tr.68 nhắc Voluven trong xử trí quá tải dịch (bối cảnh khác); WHO 2025 §5.1 khuyên dùng tinh thể hơn keo.
- `A-2760_2023-p001-253`, `-p001-256`, `-p001-258`, `-p001-260`, `-p001-262` · thuốc tăng co bóp/vận mạch theo nhánh CVP > 15 cmH2O và sức co bóp cơ tim · WHO 2009/2012, SEARO tr.65 ("inotropes", không nêu tên), Pocket book tr.216 ("inotropic agents", xem sách giáo khoa): không nêu tên thuốc cho các nhánh này; WHO 2012 coi CVP kém tin cậy.
- `A-2760_2023-p001-299`, `A-2760_2023-p036-313` · thuốc ức chế bơm proton · WHO 2012 tr.46 và SEARO tr.66, tr.69 chỉ nói kháng H2/ức chế bơm proton "đã được dùng"/"có thể cho", không nêu thuốc cụ thể, không có khuyến cáo.
- `A-2760_2023-p001-335` · dung dịch điều trị hạ natri nặng có rối loạn tri giác · WHO 2012 tr.47 chỉ nói dịch đẳng trương phòng và sửa hạ natri; SEARO tr.69 "điều chỉnh hạ/tăng natri"; không có phác đồ hạ natri nặng có triệu chứng.
- `A-2760_2023-p001-348` · vitamin K, suy gan cấp trẻ em · SEARO tr.69 có nêu vitamin K1 tĩnh mạch (3/5/10 mg theo tuổi) nhưng cổng mã không kiểm được (văn bản viết "Vitamin K1", không có chữ "phytomenadione") → **cần người kiểm** (mục 5).
- `A-2760_2023-p001-369`, `A-2760_2023-p001-397` · thuốc điều trị tăng áp lực nội sọ · SEARO tr.69: "có thể cân nhắc" corticoid (dexamethason 0,15 mg/kg mỗi 6–8 giờ) nhưng văn bản viết sai chính tả "Dexamethazone" nên cổng mã không kiểm được → **cần người kiểm**; không nguồn nào nêu mannitol hay muối ưu trương.
- `A-2760_2023-p001-404` · thuốc hạ sốt đặt hậu môn (SXHD thể não) · không nguồn nào nêu đường hậu môn.
- `A-2760_2023-p001-408`, `A-2760_2023-p001-530` · vận mạch/tăng co bóp khi viêm cơ tim, suy tim · WHO 2012 tr.58 chỉ nói kiểm tra viêm cơ tim bằng siêu âm tim; không nêu thuốc.
- `A-2760_2023-p001-416` · vận mạch khi quá tải dịch, huyết động bình thường · WHO 2009 tr.55, WHO 2012 tr.55, Pocket book tr.216: nhánh huyết động ổn chỉ ngừng dịch/lợi tiểu, không dùng vận mạch → không có giá trị thuốc.
- `A-2760_2023-p001-421` · thuốc tăng co bóp khi phù phổi · không nguồn nào nêu tên (dopamin của WHO 2012 tr.56 chỉ dành cho còn sốc kèm HA thấp, đã ghi cho `p036-271`, `p036-341`).
- `A-2760_2023-p001-469` · dịch truyền nhanh liều đầu, sốc nặng người lớn · WHO 2009 tr.49 và WHO 2012 tr.41: "tinh thể hoặc keo", keo có thể ưu tiên khi hiệu áp < 10 mmHg; WPRO tr.51 tương tự → không có một dịch được nêu tên; CDC (Ringer lactat hoặc NaCl 0,9%) không qua được cổng mã (mục 5).
- `A-2760_2023-p036-277`, `A-2760_2023-p036-279` · vận mạch phối hợp khi thất bại dopamin + dobutamin · không nguồn nào nêu.
- `A-2760_2023-p071-009` · dịch uống cho trẻ có dấu hiệu cảnh báo (hướng dẫn bà mẹ) · WHO 2012 tr.82 chỉ nói "cho uống nhiều nhất có thể trong lúc chuyển viện", không nêu loại dịch; WHO 2009/2012 nhóm B: truyền dịch.
- `A-2760_2023-p071-152` · dung dịch tráng catheter trước khi luồn (PICC) · ngoài phạm vi các hướng dẫn dengue nước ngoài.

### 3b. Ngưỡng (46)
- `A-2760_2023-p001-111` (trẻ em) và `A-2760_2023-p001-189` (13–16 tuổi) · Hct để chuyển sang cao phân tử khi không cải thiện sau giờ đầu · WHO 2012 tr.38 trẻ em: "Hct tăng hoặc còn cao → chuyển keo", không có số; số "> 50%" của WHO 2012 chỉ ghi cho người lớn (và cho phép tinh thể hoặc keo); WHO 2009 tr.48: Hct > 50% → bolus **tinh thể** thứ 2 (hành động khác) → không ghi (khác quần thể hoặc khác câu hỏi).
- `A-2760_2023-p001-116` · tổng liều HES từ đó tác dụng phụ dễ xảy ra · SEARO tr.68 chỉ nêu giới hạn trên Voluven 50 ml/kg/ngày trong xử trí quá tải dịch (câu hỏi khác, đơn vị theo ngày); WHO 2012 Textbox L: "có giới hạn trên theo kg/ngày", không nêu số.
- `A-2760_2023-p001-118`, `-p001-236`, `-p001-237`, `-p001-238`, `-p001-242`, `-p001-249`, `-p001-490`, `-p001-491`, `-p001-492` · các ngưỡng chỉ định/lặp lại albumin · không nguồn nào có tiêu chí albumin; WPRO tr.52 còn nói albumin cũng thoát ra trong giai đoạn nguy hiểm; CDC tr.2 chỉ lấy albumin làm ví dụ keo cho sốc kháng trị (không ngưỡng).
- `A-2760_2023-p001-144` · lượng dịch không đáp ứng để đo CVP · không nguồn nào; WHO 2012 tr.58 nói CVP có thể không phản ánh đúng thể tích lòng mạch.
- `A-2760_2023-p001-157`, `-p001-192`, `-p001-214`, `-p001-265`, `-p001-304`, `-p001-442`, `-p001-445`, `-p001-495` · mức giảm Hct tính bằng % so với ban đầu · WHO 2009/2012 chỉ dùng Hct tuyệt đối (< 35–40%, < 40–45%…) hoặc "giảm so với trước", không có % giảm (các bản ghi Hct tuyệt đối đã có và đã bị loại cho các mẩu này).
- `A-2760_2023-p001-165` · Hct của tình trạng cải thiện sau truyền máu · không nguồn nào.
- `A-2760_2023-p001-234`, `A-2760_2023-p001-250` · ngưỡng CVP (tiếp tục/thử keo) · không nguồn nào.
- `A-2760_2023-p001-283` · ngày bệnh thường ngưng truyền dịch · WHO/Pocket book chỉ nêu thời lượng truyền (24–48 giờ; ngừng sau 36–48 giờ), không theo ngày bệnh.
- `A-2760_2023-p001-310`, `-p001-311`, `-p001-317` · PT, INR, fibrinogen để truyền huyết tương/kết tủa lạnh · WHO 2009/2012, CDC tr.6: không khuyến cáo truyền huyết tương/kết tủa lạnh cho xuất huyết dengue (đã có F-dengue_hfmd-076, dạng nhãn) → không có ngưỡng.
- `A-2760_2023-p001-318`, `-p001-319`, `-p001-320`, `-p001-321` · số lượng tiểu cầu để truyền tiểu cầu · WHO 2025 §5.5 tr.91–92: khuyên không truyền dự phòng khi < 50.000/µL không chảy máu; ngưỡng 10.000/µL chỉ "được thảo luận", ngoại lệ thủ thuật không có ngưỡng; SEARO tr.62: < 10.000/mm3 chỉ cho người lớn có tăng huyết áp (khác quần thể trẻ em); Pocket book tr.215: tiểu cầu chỉ khi xuất huyết nặng, không ngưỡng.
- `A-2760_2023-p001-329` · calci ion hóa định nghĩa hạ calci cần điều trị · không nguồn nêu ngưỡng (SEARO tr.64: hạ calci gần như mọi ca nặng, không số).
- `A-2760_2023-p001-334` · natri máu định nghĩa hạ natri nặng · không nguồn nêu ngưỡng.
- `A-2760_2023-p001-383` · áp lực bàng quang để chọc dẫn lưu ổ bụng · WHO 2012 tr.58 chỉ nói tăng áp lực ổ bụng làm giảm nước tiểu (PEEP ≤ 10 cmH2O); không ngưỡng.
- `A-2760_2023-p001-426` · SpO2 để thở NCPAP (trẻ em) · Pocket book tr.216: trẻ sốc/suy hô hấp nên thở oxy, nếu có thì NCPAP — không có ngưỡng SpO2 cho NCPAP.
- `A-2760_2023-p001-429` · SpO2 để thở oxy (người lớn sốc) · không nguồn dengue nào nêu ngưỡng cho người lớn.
- `A-2760_2023-p001-463` · AST/ALT để ưu tiên Ringer acetat · WHO 2009 Textbox M, WHO 2012 Textbox L: "nên tránh Ringer lactat trong suy gan", không ngưỡng men gan.
- `A-2760_2023-p001-465`, `A-2760_2023-p001-466` · ngưỡng BMI dùng cân nặng thực/hiệu chỉnh · WHO 2009/2012, SEARO, CDC: dùng cân nặng lý tưởng cho người thừa cân/béo phì, không nêu ngưỡng BMI (BMI ≥ 30 của CDC là yếu tố nguy cơ khi xét nhập viện — câu hỏi khác).
- `A-2760_2023-p001-500`, `-p001-501`, `-p001-508`, `-p001-509`, `-p001-511`, `-p001-512` · ngưỡng INR/MELD/bilirubin/lactat/pH cho N-acetylcystein, thay huyết tương, lọc máu liên tục ở suy gan cấp · các nguồn dengue không nêu; WHO 2025 chỉ khuyến cáo N-acetylcystein cho suy gan do **sốt vàng** (không phải dengue) → không ghi; chưa xét hướng dẫn suy gan cấp chung (ngoài bộ nguồn dengue).

## 4. Ghi chú cho người xét cặp (về các bản ghi đã thêm)

- **Hai giá trị khác nhau trong cùng WHO 2009** cho thời gian làm đầy mao mạch (`p001-065`): §2.1.4 PDF tr.40 ghi > 3 giây (suy tuần hoàn/sốc), Textbox D PDF tr.59 ghi > 2 giây (sốc còn bù) → hai bản ghi 162, 163. WHO 2025 (bản ghi 160) chỉ nói CRT > 3 giây là bất thường (dấu giảm tưới máu), không phải tiêu chuẩn "điều trị như sốc" → partial.
- **`p001-303`** (bản ghi 171, 172): cùng giá trị 40–60 ml/kg và cùng vị trí với F-dengue_hfmd-057/058 (đề tài ghi người lớn, chưa từng được đưa xét với mẩu trẻ em); WHO không tách tuổi và không kèm điều kiện Hct ≤ 35%.
- **Bicarbonat (bản ghi 147, 148, 175, 176):** WHO 2009/2012 chỉ nói *không khuyến cáo* bicarbonat khi pH ≥ 7,15 (2009) hoặc ≥ 7,10 (2012); ngưỡng ghi là phần bù logic (pH < 7,15 / < 7,10), số giữ nguyên văn. Điều trị chính của WHO là chống sốc, bù dịch, truyền máu nếu xuất huyết.
- **HCO3- (bản ghi 177):** SEARO ghi mEq/L; đơn vị ghi mmol/L (HCO3- hóa trị 1, trị số bằng nhau; bộ đổi đơn vị không có cặp mEq/L↔mmol/L).
- **Dịch ban đầu chống sốc (134–137):** WHO 2009 Textbox M/WHO 2012 Textbox L: NaCl 0,9% "phù hợp cho hồi sức ban đầu", Ringer lactat dùng sau khi clo máu vượt bình thường → chỉ ghi NaCl 0,9%; Pocket book nêu song song Ringer lactat hoặc NaCl 0,9% → hai mục. `p001-207` (sốc nặng) chỉ ghép với Pocket book (không tách sốc nặng); WHO 2009/2012/WPRO cho sốc tụt HA nói "tinh thể hoặc keo" nên không ghép.
- **Keo (138–140):** WHO 2009/2012 chỉ *liệt kê* 3 loại keo (gelatin, dextran, tinh bột), không xếp ưu tiên → partial. Cổng mã cho mục `hydroxyethyl-starch` ở WHO 2009 và SEARO qua được chỉ nhờ một chữ không liên quan ("2-hydroxyethyl" trong tên hóa chất chống muỗi); giá trị được tôi kiểm bằng mắt ("starch-based solutions" WHO 2009 tr.62; "starch solutions" SEARO tr.61). WHO 2012 ghi rõ "hydroxyethyl starch".
- **Furosemid khi còn sốc (141 — SEARO):** trái với Pocket book PDF tr.216 (trẻ còn sốc kèm quá tải nặng: *tránh* lợi tiểu) và WHO 2009/2012 (tránh lợi tiểu khi còn thoát huyết tương). Quan điểm "tránh" không ghi được thành giá trị `drugs`; người xét cặp nên biết khi xét `p001-277`, `p001-279`, `p071-067`.
- **Dopamin (154):** WHO 2012 nêu trong kịch bản sốc kèm quá tải dịch (Hct thấp/bình thường — nghi xuất huyết ẩn; hoặc kèm toan), không phải phác đồ vận mạch chung cho sốc kéo dài → partial.
- **Thuốc chống co giật (151, 152):** Chart 9 là xử trí co giật chung ở trẻ; mục SXHD nặng của Pocket book (PDF tr.216) dẫn thẳng tới Chart 9.

## 5. Giá trị có trong trang gốc nhưng cổng mã không kiểm được → không ghi, cần người kiểm

Cổng `source_warnings` đòi tên khóa INN (mỗi phần > 3 ký tự của khóa) xuất hiện nguyên văn trong bản đệm. Các giá trị dưới đây có thật trong trang (tôi đã đọc) nhưng nguồn viết tên khác nên không ghi được; người dùng/người điều phối quyết định có ghi tay hay không:

- CDC 2024 pocket guide PDF tr.3 · `p001-019`: "acetaminophen" (= paracetamol), nhóm A — văn bản không có chữ "paracetamol".
- CDC 2024 PDF tr.6 · `p001-097`, `p001-186`, `p001-432`, `p001-469`: dịch tinh thể ban đầu "Lactated Ringers" hoặc "0.9% Normal Saline" — văn bản viết "chlorine", không có "chloride" nên mục NaCl 0,9% không qua; ghi riêng Ringer lactat sẽ làm sai tập lựa chọn → bỏ cả bản ghi.
- CDC 2024 PDF tr.2 · `p001-115`: keo "such as albumin" cho sốc kháng trị — khóa `human-albumin` cần chữ "human".
- WHO 2025 §4.1.3 PDF tr.40 · `p001-027`: nước là nguồn chính; ORS là cách thực tế để bù điện giải — văn bản không có chữ "salts" (khóa `oral-rehydration-salts`). WHO/TDR 2012 PDF tr.35: ORS, súp, nước hoa quả — cũng không có "salts".
- WHO SEARO 2011 PDF tr.69 · `p001-348`: vitamin K1 tĩnh mạch (không có chữ "phytomenadione"); `p001-369`, `p001-397`: "Dexamethazone" (sai chính tả) 0,15 mg/kg/liều, "có thể cân nhắc"; `p001-388`: phenobarbital, "dilantin" (= phenytoin), diazepam, không xếp thứ tự — không có chữ "phenytoin" nên không ghi (ghi thiếu một lựa chọn sẽ sai).
- WHO Pocket book 2013 PDF tr.214 · `p001-115`: keo "6% dextran 70 or 6% hetastarch (molecular mass 200 000)" — không có chữ "hydroxyethyl".

## 6. Nguồn bị chặn

- CDC Dengue – treatment (HCP) `https://www.cdc.gov/dengue/hcp/treatment/index.html`: HTTP 403 (2/10/2026) — đã ghi sổ nguồn. CDC clinical-signs vẫn 403 (đã có trong sổ).
- Không đổi từ vòng trước: PAHO 2022 (iris.paho.org 403), NICE CKS tay chân miệng (403), Springer (hướng dẫn tay chân miệng Trung Quốc 2018, trang chặn bot). Không có hướng dẫn dengue của Anh/EU (NICE/UKHSA/ECDC) — như sổ nguồn.
- Không gặp dòng nào trong đầu ra công cụ tự xưng là nhắc hệ thống hay chỉ thị mới.
