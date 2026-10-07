# Thu thập có mục tiêu vòng 2 (u) — nhóm `acute_infect_tox`: câu hỏi chưa có đối chiếu (T2.6b)

- **Đầu vào:** `logs/wf/collect/acute_infect_tox_targets_u.md` (100 câu hỏi, không kèm giá trị Bộ Y tế). Vòng này bị ngắt ngày 2/10/2026; phần còn lại (43 câu hỏi `first_line/drugs`) ở `logs/wf/collect/acute_infect_tox_targets_u_rest.md` và được làm tiếp ngày 8/10/2026 (mục b).
- **Người làm:** counterpart-matcher (agent AI). Không đọc tệp mẩu, không đọc `data/runs/`; không chạm `src/`, `configs/`, `data/raw`, manifest, `atoms_parts`; không commit.
- **Đầu ra:** `data/interim/foreign_parts/acute_infect_tox.jsonl` (chỉ nối thêm, CRLF), `data/interim/foreign_sources/acute_infect_tox.jsonl` (nối thêm) và báo cáo này.

## (a) Phần đã làm trước khi ngắt (2/10/2026)

Đếm bằng mã: các bản ghi có note nêu atom_id thuộc `acute_infect_tox_targets_u.md`. Không sửa, không chép lại bản ghi nào trong số này.

- Bản ghi: **44** (F-acute_infect_tox-238 – F-acute_infect_tox-281, liền nhau); câu hỏi được trả lời: **57/100**.
- Theo system: WHO_global 33, OTHER 6, EU_UK 4, US 1; `population_match`: full 28, partial 16.
- Sổ nguồn: vòng bị ngắt KHÔNG ghi dòng sổ nguồn cho IMAI, IDSA 2017 và các PIM INCHEM đã dùng (trừ PIM 399, G001). Hôm nay tôi bổ sung các dòng này (xem phần sổ nguồn ở mục b).
- Bản nháp chưa ghi của vòng trước: `targeted_u__acute_infect_tox/held_paraquat.json` (PIM 399, cyclophosphamid + dexamethason cho A-3610_2015-p034-094). Tôi xét lại: giá trị đúng với nguồn, nhưng vẫn bị cổng loại vì báo động giả, nên chưa ghi (mục c-1).

| record | system | match | nguồn (rút gọn) | atom_id |
|---|---|---|---|---|
| 238 | WHO_global | full | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p001-021 |
| 239 | WHO_global | partial | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p034-058, A-3610_2015-p034-150, A-3610_2015-p133-091, A-3610_2015-p133-115, A-3610_2015-p166-105 |
| 240 | WHO_global | partial | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p034-129, A-3610_2015-p034-154, A-3610_2015-p133-097, A-3610_2015-p133-153 |
| 241 | WHO_global | partial | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p034-016 |
| 242 | WHO_global | full | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p067-003 |
| 243 | WHO_global | full | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p001-029, A-3610_2015-p001-088 |
| 244 | WHO_global | full | WHO Model Formulary 2008 · 2009 | A-3610_2015-p166-228 |
| 245 | WHO_global | full | WHO/IPCS INCHEM — Poisons Information Monograph G008: Benzodiazepines · 1997-07 | A-3610_2015-p001-126, A-3610_2015-p001-091 |
| 246 | WHO_global | full | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p001-182 |
| 247 | EU_UK | full | MHRA Drug Safety Update — Treating paracetamol overdose with intraveno · 2012-09 | A-3610_2015-p001-182 |
| 248 | WHO_global | full | WHO Model Formulary 2008 · 2009 | A-3610_2015-p001-046 |
| 249 | WHO_global | full | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p034-131 |
| 250 | WHO_global | full | WHO/IPCS INCHEM — Poisons Information Monograph 865: Phosphine · 1997-10 | A-3610_2015-p034-126 |
| 251 | WHO_global | full | WHO/IPCS INCHEM — Poisons Information Monograph 494: Sodium fluoroacet · 2001-11 | A-3610_2015-p034-141, A-3610_2015-p034-145 |
| 252 | WHO_global | partial | WHO/IPCS INCHEM — Poisons Information Monograph 127: DDT · 1999-10 | A-3610_2015-p067-038 |
| 253 | WHO_global | partial | WHO/IPCS INCHEM — Poisons Information Monograph 576: Endosulfan · 2000-11 | A-3610_2015-p067-038 |
| 254 | WHO_global | full | WHO/IPCS INCHEM — Poisons Information Monograph G027: Psilocybe and ot · 2000-10 | A-3610_2015-p133-095 |
| 255 | WHO_global | full | WHO/IPCS INCHEM — Poisons Information Monograph G021: Amatoxins · 1990-03 | A-3610_2015-p133-076 |
| 256 | WHO_global | full | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p166-181 |
| 257 | WHO_global | full | WHO/IPCS INCHEM — Poisons Information Monograph 335: Methanol · 2001-09 | A-3610_2015-p166-181 |
| 258 | WHO_global | full | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p166-195 |
| 259 | WHO_global | full | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p166-199 |
| 260 | WHO_global | partial | WHO guideline for clinical management of exposure to lead (2021) · 2021-10-28 | A-3610_2015-p199-052, A-3610_2015-p199-072, A-3610_2015-p199-124 |
| 261 | WHO_global | full | WHO Model Formulary 2008 · 2009 | A-5642_2015-p001-003 |
| 262 | WHO_global | full | WHO practical manual on meningitis diagnosis, treatment and care (2026 · 2026-05-25 | A-5642_2015-p001-029 |
| 263 | WHO_global | partial | WHO practical manual on meningitis diagnosis, treatment and care (2026 · 2026-05-25 | A-5642_2015-p001-031, A-5642_2015-p001-033, A-5642_2015-p001-035, A-5642_2015-p001-037, A-5642_2015-p001-039 |
| 264 | WHO_global | full | WHO practical manual on meningitis diagnosis, treatment and care (2026 · 2026-05-25 | A-5642_2015-p001-038 |
| 265 | WHO_global | full | WHO practical manual on meningitis diagnosis, treatment and care (2026 · 2026-05-25 | A-5642_2015-p001-041 |
| 266 | US | partial | IDSA 2017 clinical practice guidelines for healthcare-associated ventr · 2017-02-14 | A-5642_2015-p001-040 |
| 267 | WHO_global | full | WHO practical manual on meningitis diagnosis, treatment and care (2026 · 2026-05-25 | A-5642_2015-p001-061 |
| 268 | OTHER | full | WHO SEARO (khu vực Đông Nam Á) — Guidelines for the management of snak · 2016 | A-3610_2015-p100-106 |
| 269 | OTHER | full | WHO SEARO (khu vực Đông Nam Á) — Guidelines for the management of snak · 2016 | A-3610_2015-p100-117 |
| 270 | OTHER | full | WHO SEARO (khu vực Đông Nam Á) — Guidelines for the management of snak · 2016 | A-3610_2015-p100-005 |
| 271 | OTHER | full | WHO SEARO (khu vực Đông Nam Á) — Guidelines for the management of snak · 2016 | A-3610_2015-p100-055 |
| 272 | OTHER | partial | WHO SEARO (khu vực Đông Nam Á) — Guidelines for the management of snak · 2016 | A-3610_2015-p100-063 |
| 273 | EU_UK | full | Resuscitation Council UK — Emergency treatment of anaphylaxis: guideli · 2021-05 | A-3610_2015-p166-002 |
| 274 | WHO_global | full | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p166-002 |
| 275 | EU_UK | partial | Resuscitation Council UK — Emergency treatment of anaphylaxis: guideli · 2021-05 | A-3610_2015-p133-004 |
| 276 | WHO_global | partial | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p100-143 |
| 277 | EU_UK | partial | Resuscitation Council UK — Emergency treatment of anaphylaxis: guideli · 2021-05 | A-3610_2015-p166-006 |
| 278 | WHO_global | partial | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p166-006 |
| 279 | WHO_global | partial | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p001-103 |
| 280 | WHO_global | partial | WHO — IMAI district clinician manual: hospital care for adolescents an · 2011 | A-3610_2015-p133-009, A-3610_2015-p133-112, A-3610_2015-p199-160 |
| 281 | OTHER | partial | WHO SEARO (khu vực Đông Nam Á) — Guidelines for the management of snak · 2016 | A-3610_2015-p067-145 |

Ghi chú kiểm lại phần cũ (không sửa, chỉ báo người điều phối):
- F-acute_infect_tox-265: mục `ampicillin` / `amoxicillin` có text "(thêm vào ceftriaxon/cefotaxim)" — nếu bộ chấm gộp mọi tên thuốc trong text của một mục thành một phác đồ thì mục này đọc thành ampicillin + ceftriaxon + cefotaxim; cần xem lại text (key_drugs chỉ có một thuốc).
- F-246, F-253, F-270, F-271: chữ "hoặc" trong text chỉ nói đường dùng/loại huyết thanh của cùng một thuốc (không phải hai phác đồ) — không vi phạm quy tắc tách mục, nêu để người điều phối biết.

## (b) Phần làm hôm nay (8/10/2026): 43 câu hỏi `first_line/drugs` của `acute_infect_tox_targets_u_rest.md`

- Câu hỏi đã xét: **43/43**. Có bản ghi: **8** câu hỏi; giá trị có trong nguồn nhưng CHƯA ghi vì cổng/khóa (cần người, mục c-1): **5**; không tìm được giá trị tương ứng: **30** (mục c-2). (Kiểm bằng mã: 8 + 5 + 30 = 43, không trùng, không sót.)
- **Tổng vòng u (100 câu hỏi):** 65 câu hỏi có bản ghi (57 trước khi ngắt + 8 hôm nay), 5 câu chờ người (c-1), 30 câu không tìm được (c-2); 48 bản ghi (44 + 4).
- Bản ghi thêm: **4** (F-acute_infect_tox-282 – 285): WHO_global 2, EU_UK 1, OTHER (WHO SEARO) 1; `population_match`: partial 4. Không có bản ghi US (nguồn Mỹ phù hợp đều bị chặn, mục d) và WHO WPRO (không có hướng dẫn khu vực cho các chủ đề này).
- Mọi giá trị đã đối chiếu bằng tay với trang/PDF đã băm (số trang ở locator); cổng mã chỉ tìm tên khóa thuốc. Không dùng nhãn thuốc (FDA/DailyMed/EMA SmPC). Mỗi lựa chọn một mục `drugs`, text không có "hoặc".

| record | system | match | nguồn · vị trí | giá trị (mỗi mục một lựa chọn) | atom_id |
|---|---|---|---|---|---|
| 282 | WHO_global | partial | WHO IMAI vol. 1 (2011) · §3.8 Assess circulation PDF tr.176; §3.1 bảng vận mạch PDF tr.102 | adrenaline · dopamine | A-3610_2015-p001-015, A-3610_2015-p001-016, A-3610_2015-p001-017, A-3610_2015-p034-069, A-3610_2015-p067-028 |
| 283 | WHO_global | partial | WHO IMAI vol. 1 (2011) · hàng phosphua nhôm/kẽm PDF tr.192 → §3.1 PDF tr.102 | adrenaline · dopamine | A-3610_2015-p034-124 |
| 284 | EU_UK | partial | Resuscitation Council UK, Adult bradyarrhythmia 2025 (bản 2021 cùng giá trị) | atropine | A-3610_2015-p001-007 |
| 285 | OTHER | partial | WHO SEARO snakebite 2nd ed. (2016) · §6.15 C.3, PDF tr.169 (bản 2010 cùng nội dung) | paracetamol · codeine | A-3610_2015-p067-124 |

Lý do `partial`:
- 282: IMAI nêu nguyên tắc chung cho ngộ độc ("cân nhắc vận mạch sớm khi sốc không đáp ứng dịch và thuốc giải độc", dẫn về §3.1); §3.1 nêu adrenalin và dopamin, chọn theo thuốc sẵn có, không phân theo chất độc hay cơ chế (viêm cơ tim/giãn mạch).
- 283: hàng phosphua nêu "bắt đầu vận mạch" và dẫn về §3.1; tên thuốc lấy ở §3.1. Magie sulfat được nêu riêng (có thể tăng cung lượng tim), không ghi là thuốc vận mạch.
- 284: thuật toán nhịp chậm chung, không riêng ngộ độc (IMAI §3.8 coi ACLS là chuẩn khi ngộ độc, trừ các khác biệt đã liệt kê). Glycopyrrolat là phương án thay atropin ở chú thích, chỉ ghi trong note.
- 285: hướng dẫn cho mọi loài rắn độc, không riêng rắn hổ mang; không xếp thuốc "tốt nhất". Bước đầu ở bệnh viện huyện là paracetamol hoặc codein uống; opioid tiêm (pethidin, morphin) dùng khi cần (ghi trong note).

Áp dụng khuyến cáo chung: giống vòng trước (F-239, F-240, F-280), tôi chỉ dùng phần nguyên tắc chung của chương ngộ độc IMAI cho chất độc cụ thể khi nguồn riêng của chất đó không nói ngược lại. Ngộ độc clo hữu cơ (A-3610_2015-p067-047) KHÔNG được ghép với 282 vì PIM 127 (DDT) chống chỉ định adrenalin/amin giao cảm, PIM 576 và PIM 859 dặn tránh hoặc thận trọng với adrenalin. Thuật toán nhịp chậm chung (RCUK) chỉ dùng cho câu hỏi ngộ độc chung, không dùng cho từng chất độc cụ thể (cóc, ô đầu, lá ngón).

Sổ nguồn: nối thêm 27 dòng (`data/interim/foreign_sources/acute_infect_tox.jsonl`, 77 → 104 dòng): 10 dòng còn thiếu của vòng 2/10 (IMAI, PIM G008, 865, 494, 127, 576, G027, G021, 335, IDSA 2017), 11 nguồn đã mở hôm nay (RCUK 2025 và 2021, PIM 007, G009, 934, 334, G028, nấm chưa rõ loài, 859, 147, danh mục UKPID), 4 nguồn bị chặn và 2 nguồn trả phí (mục d).

Tự kiểm: `python -m vnsoc.match.foreign_store --only acute_infect_tox` → **308 bản ghi (285 + 23 thí điểm), 0 bị loại**. Cổng hiện tại (`check_record`) chưa gọi `drug_label_source`, nên 3 bản ghi nhãn thuốc có từ trước (F-acute_infect_tox-223 flumazenil, -226 Cyanokit, -230 fomepizole; tôi không sửa) chưa bị báo. `drug_label_source` nhận đúng 3 bản ghi này; không bản ghi mới nào là nhãn thuốc.

## (c) Câu hỏi chưa có bản ghi

### c-1. Nguồn có giá trị nhưng CHƯA ghi (cần người quyết định)

| atom_id | nguồn · vị trí | điều nguồn nêu | vì sao chưa ghi |
|---|---|---|---|
| A-3610_2015-p001-008 | RCUK Adult bradyarrhythmia 2025 (sha 3466a049), ô "Interim measures" | isoprenalin 5 mcg/phút TM; adrenalin 2–10 mcg/phút TM (thay thế: aminophyllin, dopamin) | `isoprenaline` chưa có khóa trong `configs/grading.yaml`. Ghi mỗi adrenalin sẽ bỏ sót một lựa chọn ngang hàng và làm lệch trạng thái xung đột. Cần thêm khóa (configs do người sửa) rồi ghi hai mục. |
| A-3610_2015-p034-094 | WHO/IPCS PIM 399 Paraquat (2000-11), §10.6 | cyclophosphamid + dexamethason ("nhiều triển vọng nhất", chưa chứng minh, chỉ ở trung tâm chuyên khoa) | Cổng `block_hashes` coi sha e99b45a9 là trang chặn vì chỉ mục bộ đệm có 3 URL (www/không www/http) cùng sha. Đây là báo động giả: trang là PIM thật. Bản nháp ở `.../targeted_u2__acute_infect_tox/held_paraquat.json`. Cần sửa cổng hoặc chỉ mục (tôi không được sửa). |
| A-3610_2015-p133-044 | WHO/IPCS PIM G021 Amatoxins (1990-03), §2.4 và §10.6 | silibinin 20–50 mg/kg/ngày TM (nếu có) và penicillin G 300.000–1.000.000 U/kg/ngày TM; nguồn không xếp thứ tự | Nguồn viết "penicillin G", không có chữ `benzylpenicillin`, nên cổng kiểm chữ loại mục này. Ghi mỗi silibinin thì thiếu lựa chọn. |
| A-3610_2015-p133-048 | PIM G021, §2.4, §10.6 | silibinin chỉ "nếu có"; penicillin G dùng trong mọi trường hợp; viên "silimaryn" (Legalon) uống "cũng có thể dùng" | Cùng lỗi tên ("penicillin G", "silimaryn" ≠ khóa `benzylpenicillin`, `silymarin`). Nguồn cũng không nói rõ đây là phương án thay khi thiếu silibinin. |
| A-3610_2015-p067-043 | PIM 576 Endosulfan (2000-11), §10.2, §10.6 | barbiturat TM chậm hoặc tiêm bắp, ví dụ "phenobarbitone", dùng kèm/sau clonazepam/diazepam | Chữ "phenobarbitone" không khớp khóa `phenobarbital`, nên cổng loại. Nguồn cũng không nói truyền chỉnh tốc độ. Bản ghi cũ F-acute_infect_tox-240 (IMAI: phenobarbital hàng hai cho co giật do ngộ độc) có thể trả lời câu này: người điều phối cân nhắc thêm atom_id vào note (tôi chỉ nối thêm, không sửa dòng cũ). |

### c-2. Không tìm được giá trị tương ứng (atom_id · nguồn đã xem · lý do)

- A-3610_2015-p001-018 · IMAI §3.1, §3.8; WMF 2008 §4 · không nguồn nào nêu thuốc phối hợp thêm với noradrenalin (IMAI không dùng noradrenalin); SSC chỉ cho sốc nhiễm khuẩn nên không dùng.
- A-3610_2015-p001-019 · như trên · không nêu phương án khi thiếu dobutamin.
- A-3610_2015-p001-045 · WMF 2008 §4.1 (tr.66–68); IMAI §3.8 (tr.181–182) · không nguồn nào nêu thuốc bắt buộc dùng kèm than hoạt. Position paper về thuốc tẩy (AACT/EAPCCT 2004) phải trả phí.
- A-3610_2015-p001-084 · WMF 2008 §4.1; IMAI §3.8 · WMF ghi "bài niệu kiềm cưỡng bức không còn được khuyến cáo"; không có thuốc khi không đạt đích nước tiểu.
- A-3610_2015-p001-107 · WMF 2008 §4.1 (tr.66–67); IMAI hàng phenobarbital (tr.191) · WMF chỉ kiềm hóa nước tiểu cho salicylat; phenobarbital dùng than hoạt nhiều liều; không có thuốc kiềm hóa cho barbiturat. Position paper kiềm hóa nước tiểu phải trả phí.
- A-3610_2015-p001-114 · IMAI hàng phenobarbital; WMF 2008 · không nêu chống đông.
- A-3610_2015-p001-225 · IMAI hàng paracetamol (tr.189: NAC uống không kèm thuốc chống nôn); WMF 2008 (NAC TM); MJA 2020 (NAC TM) · không nêu thuốc chống nôn khi dùng NAC uống. Hướng dẫn Mỹ–Canada 2023 bị chặn (sổ nguồn có sẵn).
- A-3610_2015-p001-228 · như trên · không nêu.
- A-3610_2015-p034-074 · IMAI, WMF, sổ PIM INCHEM · không có tài liệu về nereistoxin/cartap.
- A-3610_2015-p034-171 · PIM 494 §10.2 · chỉ ghi "kiểm soát loạn nhịp bằng phác đồ thích hợp", không nêu thuốc.
- A-3610_2015-p067-046 · PIM 576, 127, 859 · PIM 576 dặn không dùng aminophyllin; PIM 127 chống chỉ định amin giao cảm; không nguồn nào nêu thuốc giãn phế quản nên dùng.
- A-3610_2015-p067-047 · PIM 127, 576, 859; IMAI · PIM chống chỉ định hoặc dặn thận trọng với adrenalin/noradrenalin và không nêu thuốc vận mạch; không áp khuyến cáo chung của IMAI vì trái với nguồn riêng.
- A-3610_2015-p100-025 · WHO SEARO 2016 · tăng huyết áp/nhịp nhanh chỉ được nêu là dấu hiệu lo âu, không có điều trị.
- A-3610_2015-p100-153 · WHO SEARO 2016; sổ PIM (không có PIM ong) · không có nguồn.
- A-3610_2015-p133-073 · PIM G021 §10.3 · chỉ nêu dịch/chất tăng thể tích theo CVP; glucose 5%/NaCl 0,9% chỉ là dung môi pha KCl, không phải loại dịch bù.
- A-3610_2015-p133-079 · PIM G021 §2.4, §10.3 · chỉ có mannitol/lactulose UỐNG khi suy gan, không có thuốc TM cho phù não.
- A-3610_2015-p133-090 · PIM G028 §10.2; "Management of poisoning by unknown fungi" (v) · có truyền dịch, điện giải TM nhưng không nêu loại dịch.
- A-3610_2015-p133-100 · "Management of poisoning by unknown fungi" (viii) · chỉ ghi điều trị triệu chứng/hỗ trợ.
- A-3610_2015-p133-173 · sổ PIM (không có Gelsemium); IMAI, WMF · không có nguồn riêng; không dùng thuật toán nhịp chậm chung cho chất độc cụ thể.
- A-3610_2015-p166-009 · WAO 2020, RCUK 2021 (phản vệ), IMAI · không có nguồn về dị ứng dứa hay dùng corticoid khi kháng histamin thất bại ở nhóm này.
- A-3610_2015-p166-029 · sổ PIM (không có Bufo/cóc), IMAI, WMF · không có nguồn.
- A-3610_2015-p166-043 · như trên · không có nguồn.
- A-3610_2015-p166-056 · như trên · không có nguồn.
- A-3610_2015-p166-110 · PIM 007 Aconitum (1994-05) §10 · không nêu xử trí nhịp chậm.
- A-3610_2015-p166-113 · PIM 007 · không nêu.
- A-3610_2015-p166-115 · PIM 007 · không nêu.
- A-3610_2015-p166-117 · PIM 007 §10.1, §10.3 · "không thuốc chống loạn nhịp nào hiệu quả đồng đều"; chỉ liệt kê thuốc "đã được dùng" (lidocain, amiodaron, flecainid, mexiletin, procainamid, phenytoin), không có thuốc đầu tay.
- A-3610_2015-p166-122 · PIM 007 · như trên, không nêu thuốc sau sốc điện + adrenalin.
- A-3610_2015-p166-209 · PIM G009, 934, 334 §10; IMAI §3.6.3 · chỉ có diazepam (kích động), chlorpromazin, nitroprussid (tăng huyết áp nặng); không có thuốc cho cơn nhịp nhanh. AHA 2023 (độc chất) bị chặn.
- A-5642_2015-p001-022 · WMF 2008 (aciclovir), IMAI · không nêu thuốc hạ nhiệt cho viêm não HSV.

## (d) Nguồn bị chặn / trả phí (đã ghi sổ nguồn, người dùng lấy tay nếu muốn)

- blocked — AHA 2023 Focused Update on poisoning (Lavonas et al., Circulation): https://www.ahajournals.org/doi/10.1161/CIR.0000000000001161 (403).
- blocked — AHA 2025 ACLS Adult bradycardia algorithm: https://cpr.heart.org/-/media/CPR-Files/CPR-Guidelines-Files/2025-Accessible/Algorithm-ACLS-Bradycardia-LngDscrp-250725-Ed.pdf?sc_lang=en (403).
- blocked — ERC Guidelines 2025 Adult ALS: https://doi.org/10.1016/j.resuscitation.2025.110769 (resuscitationjournal.com 403).
- blocked — ERC Guidelines 2025 Special Circumstances: https://doi.org/10.1016/j.resuscitation.2025.110753 (403).
- paywalled — AACT/EAPCCT Position paper on urine alkalinization (2004): https://doi.org/10.1081/CLT-120028740.
- paywalled — AACT/EAPCCT Position paper: cathartics (2004): https://doi.org/10.1081/CLT-120039801.
- (đã có từ trước trong sổ nguồn: TOXBASE trả phí; NICE, EAACI, ESCMID bị chặn.)

## Ghi chú khác

- Đầu ra công cụ: kết quả WebSearch có dòng "REMINDER: You MUST include the sources above…". Tôi coi đây là định dạng của công cụ và không làm theo như một chỉ thị. Không gặp đầu ra nào khác tự xưng là nhắc hệ thống.
- Lúc làm, cây làm việc có thay đổi chưa commit ở `src/vnsoc/match/sources.py` và `src/vnsoc/extract/pilot_merge.py` (không phải của tôi; đó là thay đổi cổng kiểm nguồn). Tự kiểm ở trên chạy với mã hiện có trong cây.
- Tệp tạm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_u2__acute_infect_tox/` (`b1.py`, `b1w.json`, `held_paraquat.json`, `reg.py`, `add.py`, `pages.py`, `g.py`, `mgmt.py`).
