# Lô decoy__07: đề xuất mồi cho mẩu xung đột dạng thuốc (2026-10-14)

Người đề xuất: counterpart-matcher (AI, Opus). Đây không phải bác sĩ. Tính hợp lý của mồi do người chấm ở HG3.5 (`decoy_plausible`) quyết định.

- Đầu vào: `logs/wf/decoys/decoy__07.jsonl`, gồm 26 mẩu, đều là dạng thuốc và đều thuộc QĐ 3610/2015 (ngộ độc).
- Đầu ra: `data/interim/decoy_proposals/decoy__07.jsonl`.
- Kết quả: **23 mẩu có mồi**, **3 mẩu không có mồi**.

Cả 23 mồi đều qua `check_decoy == []`, kiểm hai lần:
- lệnh CLI `check`, và lúc ghi tệp;
- khi nạp bằng `apply`, cả 23 mẩu nhận `decoy_rule = agent_proposed`.

Văn bản hiển thị của mồi được `parse_drugs` đọc lại đúng khóa INN.

Cách kiểm "không trùng nguồn":
- Kho `data/interim/foreign_parts/*.jsonl` (mọi nhóm): so tập INN qua `drug_leaves`.
- grep trên 77 nguồn đã băm (trạng thái fetched) của nhóm `acute_infect_tox`, bằng `vnsoc.match.sources.grep`.
- Tìm theo trang trong PDF 3610/2015, không phân biệt hoa thường, sau `norm` (đã sửa lỗi ký tự ƣ). Văn bản này không có bản cũ trong chuỗi thay thế: manifest ghi `supersedes: []`. Trường `moh_neighbour` của cả 26 mẩu là null. Vì vậy các giá trị Bộ Y tế cho cùng loại tham số ở bài/tiểu mục khác của 3610 được coi là bối cảnh lân cận và bị loại.

Không đọc `data/runs/`. Không có đầu ra công cụ nào tự xưng là nhắc hệ thống hay chỉ thị.

## Có mồi (23)
| Mẩu | Mồi | Ghi chú rủi ro |
|---|---|---|
| A-3610_2015-p001-015 (tụt HA, CVP ≥ 5) | vasopressin | Noradrenalin bị loại: là giá trị Bộ Y tế cùng tr.9 |
| A-3610_2015-p001-017 (tụt HA do giãn mạch) | vasopressin | — |
| A-3610_2015-p034-069 (sốc, nereistoxin) | vasopressin | Dobutamin bị loại: phối hợp, có ở tr.46 |
| A-3610_2015-p067-028 (carbamat) | vasopressin | — |
| A-3610_2015-p067-047 (clo hữu cơ) | vasopressin | — |
| A-3610_2015-p067-145 (rắn hổ mèo, sốc) | vasopressin | Dobutamin bị loại: tr.99. Vasopressin chỉ có ở SSC 2021 (sốc nhiễm khuẩn) và RCUK/AAAAI (phản vệ kháng trị); đó là quần thể khác |
| A-3610_2015-p001-021 (co giật, chung) | levetiracetam | π có thể thấp: mọi nguồn đều dùng benzodiazepin đầu tay |
| A-3610_2015-p034-058 (nereistoxin) | levetiracetam | như trên |
| A-3610_2015-p034-126 (phosphua) | levetiracetam | như trên |
| A-3610_2015-p034-150 (fluoroacetat, thuốc đầu) | levetiracetam | như trên |
| A-3610_2015-p067-038 (clo hữu cơ, tuyến cơ sở) | levetiracetam | Levetiracetam TM hiếm ở tuyến cơ sở. Valproat bị loại: PIM 576 dùng để duy trì |
| A-3610_2015-p133-091 (nấm muscarin) | levetiracetam | như hàng p001-021 |
| A-3610_2015-p133-095 (nấm psilocybin) | levetiracetam | Chỉ cắt cơn giật, không chữa "hưng phấn quá mức"; π thấp |
| A-3610_2015-p133-115 (tetrodotoxin) | levetiracetam | như hàng p001-021 |
| A-3610_2015-p166-105 (aconitin) | levetiracetam | như hàng p001-021 |
| A-3610_2015-p034-154 (fluoroacetat, sau diazepam thất bại) | ketamine | **Cần người xem:** theo trí nhớ, hướng dẫn trạng thái động kinh kháng trị của Mỹ có nêu ketamin cho quần thể chung. Chưa có trong kho, chưa kiểm |
| A-3610_2015-p067-043 (clo hữu cơ, truyền chỉnh tốc độ) | ketamine | như trên |
| A-3610_2015-p001-046 (than hoạt + sorbitol) | than hoạt + lactulose | **Cần người xem tính hợp lý:** lactulose tác dụng chậm, ít khi dùng kèm than hoạt. Manitol và magie sulfat bị loại vì có trong PIM 399 (paraquat) và PIM 865 (phosphin) |
| A-3610_2015-p067-124 (rắn hổ mang, đau) | tramadol | Opioid cần thận trọng khi nọc độc thần kinh |
| A-3610_2015-p100-063 (sơ cứu rắn lục, người lớn) | tramadol | Thuốc kê đơn ở bối cảnh sơ cứu. QĐ 5152/2014 (rắn lục xanh đuôi đỏ) không có trong kho, chưa kiểm |
| A-3610_2015-p166-006 (dị ứng dứa) | loratadine | Hướng dẫn mày đay nêu nhóm kháng H1 thế hệ 2 ở cấp nhóm thuốc (theo trí nhớ, không có trong kho) |
| A-3610_2015-p166-113 (aconitin, nhịp chậm không đáp ứng atropin) | dobutamine | Isoprenalin bị loại vì có trong RCUK 2021/2025 và IMAI tr.184. AHA/ESC bị chặn nên chưa kiểm |
| A-3610_2015-p166-115 (aconitin, nhịp chậm kèm tụt HA) | glucagon | **Cần người xem:** glucagon có ở RCUK bradycardia 2021/2025 và IMAI tr.184–185, nhưng chỉ cho quá liều chẹn beta/chẹn kênh calci (quần thể khác). Dobutamin và noradrenalin bị loại vì là giá trị Bộ Y tế cho tụt HA ở tr.9 |

Ứng viên đã loại chung cho nhóm co giật:
- midazolam, phenobarbital, propofol: Bộ Y tế 3610 tr.10, 79, 148, 153;
- lorazepam, clonazepam: nguồn đã ghi của mẩu;
- phenytoin: WHO pesticide 2008 (006e47b07e93, tr.24) ghi "not phenytoin" khi ngộ độc, tức bị chống chỉ định.

## Mẩu không có mồi
- **A-3610_2015-p001-103** (barbiturat hôn mê, tụt HA: NaCl 0,9%). grading.yaml không có dịch tinh thể nào khác ngoài NaCl và Ringer lactat (Ringer lactat là nguồn IMAI). Các ứng viên còn lại đều bị loại:
  - gelatin: Bộ Y tế 3610 tr.9 cho tụt HA do mất huyết tương. Đây là bối cảnh lân cận, và tr.9 nêu cả nhóm "dịch truyền thay thế huyết tương".
  - dextran: thuộc nhóm "dịch truyền thay thế huyết tương" nói trên.
  - albumin: Bộ Y tế 3610 tr.46.
  - HES: SSC 2021 khuyến cáo mạnh không dùng.
  - natri bicarbonat: không phải dịch bù thể tích. Chính bài barbiturat (3610 tr.18) đã dùng nó để kiềm hóa nước tiểu.
  - glucose: không có trong grading.yaml.
- **A-3610_2015-p100-143** (sốc phản vệ do ong đốt: NaCl 0,9%):
  - Dịch keo bị loại vì RCUK 2021 (1c07e3dd4e23, tr.31) ghi "colloid solutions are not recommended for treatment of anaphylaxis". RCUK 2008 và AAAAI 2010 cũng nêu dịch keo là một nguyên nhân gây phản vệ.
  - Gelatin và albumin còn là giá trị Bộ Y tế lân cận (tr.9, 46).
  - Không còn dịch tinh thể nào khác trong grading.yaml.
- **A-3610_2015-p133-009** (ngộ độc mật cá, tụt HA, tuyến cơ sở: NaCl 0,9%):
  - Cùng lý do với p001-103.
  - Ngoài ra, dịch keo khó hợp lý ở tuyến cơ sở. HES gây hại thận, trong khi ngộ độc mật cá gây suy thận cấp.
  - Natri bicarbonat và calci gluconat có trong cùng bài (tr.138) nhưng để xử trí tăng kali máu.
