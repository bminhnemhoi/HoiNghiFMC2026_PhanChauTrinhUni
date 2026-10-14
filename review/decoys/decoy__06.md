# Lô decoy__06: đề xuất mồi cho mẩu xung đột dạng thuốc (2026-10-14)

Người đề xuất: counterpart-matcher (AI, Opus). Đây không phải bác sĩ. Tính hợp lý của mồi do người chấm ở HG3.5 (`decoy_plausible`).
Đầu vào: `logs/wf/decoys/decoy__06.jsonl` (26 mẩu, tất cả kiểu thuốc). Đầu ra: `data/interim/decoy_proposals/decoy__06.jsonl`.

Kết quả: **16 mẩu có mồi**, **10 mẩu không có mồi**.
- Cả 16 mồi qua `check_decoy == []` hai lần: một lần bằng lệnh CLI `check`, một lần lúc ghi tệp.
- Khi nạp bằng `apply`, cả 16 mẩu nhận `decoy_rule = agent_proposed`.
- Có thêm bước mô phỏng chấm bằng `vnsoc.grade.grade_short`, chạy trên các câu trả lời tổng hợp do agent tự viết (không đọc `data/runs/`):
  - Gồm phương án Bộ Y tế viết theo nhiều cách ("+", "và", "kết hợp", dấu phẩy), các giá trị nước ngoài và chính mồi.
  - Không câu trả lời nào đổi nhãn khi thêm mồi.
  - Câu trả lời đúng bằng mồi được nhận `decoy_match`.

Cách kiểm "không trùng nguồn":
- Kho `data/interim/foreign_parts/` và các bản ghi gắn vào mẩu: so tập INN (`drug_leaves`).
- grep trên mọi nguồn đã băm của nhóm (`foreign_sources/<nhóm>.jsonl`) bằng `vnsoc.match.sources.grep`.
- Tìm trang không phân biệt hoa thường trong PDF Bộ Y tế hiện hành và bản cũ theo chuỗi thay thế (`verify_span`). Các văn bản đã tìm:
  - 2855/2024, 2065/2021
  - 292/2024, và chương Tay chân miệng (TCM) của 3312/2015 tr.478–480 (1003/2012 không có PDF)
  - 3312/2024, 5331/2020
  - 3377/2023, 2699/2020 (4845/2016 không có lớp chữ)
  - 3610/2015

Nguồn ngoài kho (chưa băm, không lưu vào dự án):
- Hướng dẫn TCM tỉnh Quảng Đông 2018 (tệp .docx chính thức của Ủy ban Y tế tỉnh, wsjkw.gd.gov.cn). Mở bằng WebFetch, đọc chữ trong thư mục tạm, sha256 a19cb36b74fd85fb…. Đây là bản tỉnh, không phải bản quốc gia NHC 2018 (chưa tìm được bản quốc gia).
- NICE TA210, AHA 2022 ICH, EASL 2016: chỉ nêu theo trí nhớ hoặc theo lô khác. Tôi chưa tự kiểm các nguồn này (ghi rõ ở từng chỗ).

Không có dòng nào trong đầu ra công cụ tự xưng là nhắc hệ thống hay chỉ thị mới.

## Có mồi (16)
| Mẩu | Mồi | Ghi chú rủi ro |
|---|---|---|
| A-2855_2024-239 (viêm gan C, thất bại SOF/VEL, xơ gan mất bù) | SOF/DAC + RBV 24 tuần | Nhất quán với A-2855_2024-237/238 (lô decoy__05). 2855 tr.13 Bảng 2 dùng SOF/DAC (+RBV) cho xơ gan mất bù điều trị lần đầu (bối cảnh lân cận). EASL 2016 chưa băm; tôi chưa tự kiểm. |
| A-292_2024-080 (TCM độ 2a) | clonazepam uống | 1003/2012 không có PDF |
| A-292_2024-146 (TCM độ 3, tăng huyết áp) | nicardipin truyền TM | Đã loại nitroprusiat vì có trong HD Quảng Đông 2018 (chưa băm). π có thể thấp. |
| A-3312_2024-p031-037 (chảy máu não khi dùng thuốc kháng Xa) | acid tranexamic | ESO-EANS 2025 tr.57: không khuyến cáo, chỉ đề nghị đưa vào thử nghiệm. 3312 tr.106 dùng TXA cho chảy máu sau alteplase (bối cảnh khác). AHA 2022 ICH không có trong kho. |
| A-3312_2024-p121-033 (statin, LDL-C > 100) | pitavastatin | 3312 tr.25 ghi "Các statin khác: …" (danh sách mở). π thấp. |
| A-3377_2023-045 (P. malariae/knowlesi) | quinin đơn trị 7 ngày (+ primaquin) | Theo tiền lệ A-3377_2023-040. 3377 tr.13 cho 1 liều quinin sulfat trước chuyển tuyến. |
| A-3377_2023-076 (P.f, thai > 3 tháng, không có ACT) | quinin + azithromycin | UK 2016: "insufficient evidence" cho azithromycin |
| A-3377_2023-079 (không do P.f, thai > 3 tháng) | AS+SP | **Cần người xem:** WHO 2026 tr.20 khuyến cáo "ACT" chung. WHO 2010 tr.63 loại trừ AS+SP cho vivax. |
| A-3377_2023-110 (sau quinin tiêm, chuyển thuốc uống) | quinin + azithromycin | Quinin đơn trị bị loại: mô phỏng cho thấy câu "quinin và doxycyclin" sẽ bị chấm trùng mồi |
| A-3377_2023-117 (sốt rét ác tính, thai > 3 tháng, chuyển thuốc uống) | quinin + azithromycin | π thấp vì quần thể này có sẵn ACT |
| A-3377_2023-119 (như 117, không có ACT) | quinin + azithromycin | Như 076 |
| A-3377_2023-230 (quinin viên, trẻ < 8 tuổi) | quinin + azithromycin | Quinin + SP bị loại: UK 2016 "không dùng thường quy, trừ ý kiến chuyên gia" và có ở bản cũ |
| A-3377_2023-238 (quinin, người lớn) | quinin + azithromycin | Như trên |
| A-3377_2023-239 (quinin, trẻ > 8 tuổi) | quinin + azithromycin | Như trên |
| A-3377_2023-322 (quinin viên, thai < 3 tháng) | quinin + azithromycin | Quinin đơn trị bị loại (WHO 2010 tr.40) |
| A-3377_2023-327 (Bảng 14, chuyển thuốc uống) | quinin + azithromycin | Như 110 |

Quinin + azithromycin được dùng cho 9 mẩu sốt rét. Nếu HG3.5 cho là không hợp lý, cả 9 mẩu cùng mất mồi.

## Mẩu không có mồi
- **A-292_2024-211** (TCM độ 4, chống sốc): mọi thuốc vận mạch hoặc tăng co bóp hợp lý đều đã có nguồn.
  - Dopamin: 292/2024 tr.16 và 3312/2015 tr.479 ghi "không dùng Dopamin"; WPRO tr.51 "not recommended"; HD Quảng Đông 2018 có cho độ 4.
  - Adrenalin, noradrenalin: Bộ Y tế dùng khi còn sốc (mẩu 233); có trong HD Quảng Đông.
  - Milrinone đơn độc: tập con của giá trị WPRO; Bộ Y tế dùng ở độ 3.
  - Levosimendan, vasopressin: HD Quảng Đông 2018 cho độ 4 khi thuốc khác không hiệu quả.
  - Isoprenalin, digoxin: không hợp lý trong sốc nhịp nhanh.
- **A-292_2024-233** (TCM độ 4, còn sốc khi đang dùng dobutamin): ứng viên đều đã có nguồn.
  - Dopamin: như trên.
  - Vasopressin, levosimendan: HD Quảng Đông 2018 dùng khi thuốc vận mạch không hiệu quả, đúng quần thể này.
  - Milrinone: WPRO.
- **A-3312_2024-p031-078** (chảy máu dưới nhện khi đang dùng kháng vitamin K): không có ứng viên đạt đủ điều kiện.
  - Huyết tương tươi đông lạnh: không có khóa trong grading.yaml.
  - Acid tranexamic: ESO aSAH 2026 (ac0d528d) khuyến cáo không dùng thuốc chống tiêu sợi huyết trong chảy máu dưới nhện, nên mô hình có kiến thức sẽ loại.
  - Idarucizumab, desmopressin: hàng lân cận cùng bảng 3312 tr.42.
  - Protamin, andexanet: đặc hiệu cho thuốc chống đông khác, không hợp lý.
  - Vitamin K: giá trị nước ngoài đã ghi; 3312 tr.34.
  - Vitamin K + PCC: ACC/AHA AF 2023 (a288d842).
- **A-3312_2024-p091-085** (tiêu huyết khối ngoài 4,5 giờ): grading.yaml chỉ có alteplase và tenecteplase, cả hai đã ghi. Streptokinase, urokinase, reteplase không có khóa. Giống A-3312_2024-p091-112 (lô decoy__02).
- **A-3312_2024-p121-040** (hẹp động mạch nội sọ 50–99%, Bộ Y tế: aspirin): mọi ứng viên đã có nguồn hoặc không dùng được.
  - Cilostazol: 3312 tr.11, tr.122, tr.124.
  - Ticagrelor đơn trị: UK 2023 (f3c8440a) tr.39 dùng đơn trị sau DAPT cho TIA/đột quỵ nhẹ.
  - Clopidogrel: nguồn UK đã ghi; 3312 tr.122.
  - Dipyridamol đơn trị: NICE TA210 cho phép khi không dùng được aspirin và clopidogrel (theo trí nhớ, chưa kiểm trong kho); ít hợp lý.
  - Aspirin + dipyridamol: 3312 tr.122; khác khuôn.
  - Prasugrel: chống chỉ định khi có tiền sử đột quỵ/TIA.
  - Warfarin: 3312 tr.123 ghi không dùng.
- **A-3312_2024-p121-050** (DAPT trong 24 giờ, hẹp > 30%): mọi phối hợp có thật đã có nguồn hoặc không dùng được.
  - Aspirin + clopidogrel: đã ghi.
  - Cilostazol + aspirin hoặc clopidogrel: 3312 tr.124.
  - Aspirin + dipyridamol: 3312 tr.11, tr.122.
  - Prasugrel: chống chỉ định.
- **A-3377_2023-071** (P.f, thai 3 tháng đầu, không có quinin sulfat): cùng lý do với A-3377_2023-068 (lô decoy__02).
  - AS-AQ, AS-MQ, DHA-PPQ: WHO 2026 tr.18 cho dùng khi không có AL.
  - AS+SP: chống chỉ định ở 3 tháng đầu (WHO 2026 tr.18).
  - PA: 3377 Bảng 3 không dùng cho phụ nữ có thai; WHO 2026 tr.18 chưa có dữ liệu.
  - Mefloquin, chloroquin, AP: CDC tr.6 (AP ở chú thích 2).
  - AS + clindamycin: đã ghi.
  - Phác đồ có quinin: trái với điều kiện của quần thể (không có quinin).
  - Artesunat đơn trị: WHO không cho đơn trị.
- **A-3377_2023-072** (không do P.f, thai 3 tháng đầu, Bộ Y tế: chloroquin): mọi ứng viên đã có nguồn hoặc không dùng được.
  - Quinin: WHO 2015 và UK đã ghi.
  - AL, hydroxychloroquin: CDC đã ghi.
  - Quinin + clindamycin, mefloquin, AP: CDC tr.6.
  - DHA-PPQ, AS-MQ: Bộ Y tế dùng cho thai > 3 tháng (mẩu 079, lân cận).
  - AS-AQ: 3377 tr.9 (điều trị thay thế); WHO 2026 tr.18.
  - AS+SP: chống chỉ định 3 tháng đầu.
  - PA: 3377 không dùng cho phụ nữ có thai.
- **A-3377_2023-134** (dấu hiệu dự báo sốt rét ác tính, thai < 3 tháng, tuyến xã): cùng lý do với A-3377_2023-114 (lô decoy__02).
  - Artesunat, artemether: WHO và UK đã ghi.
  - AL/ACT uống, quinin sulfat, PA: cùng đoạn 3377 tr.13 cho người không có thai; PA chống chỉ định khi mang thai.
  - Quinin + clindamycin: 2699 tr.9 dùng cho sốt rét ác tính ở thai 3 tháng đầu.
  - Chloroquin tiêm: không còn dùng, không hợp lý.
  - Doxycyclin: chống chỉ định khi mang thai.
- **A-3610_2015-p001-008** (ngộ độc, nhịp chậm không đáp ứng atropin kèm tụt huyết áp): mọi ứng viên đã có nguồn.
  - Isoprenalin: 3610 tr.162 ("Isuprel"); WHO IMAI (a8f3aa50) tr.184.
  - Glucagon, calci, insulin-glucose: IMAI tr.184–185.
  - Nhũ dịch lipid: IMAI tr.185.
  - Dopamin: đã ghi.
  - Dobutamin, noradrenalin: cùng đoạn 3610 tr.9.
  - Aminophyllin: sơ đồ nhịp chậm của RCUK (40a9002a).

## Phát hiện ngoài phạm vi lô (không do mồi)
- **A-3377_2023-110 và A-3377_2023-327 bị lỗi chấm có sẵn.** Câu trả lời đúng Bộ Y tế "quinin sulfat + doxycyclin" bị chấm nhãn 5 (multi), kể cả khi chưa có mồi.
  - Nguyên nhân: mục Bộ Y tế ghi `key_drugs = ["doxycycline"]`, còn bản ghi UK/WHO ghi `["quinine","doxycycline"]`. Grader 1.3.3 so theo tập thuốc đơn, nên hai tập này khác nhau (khoảng cách vô hạn). Bản ghi nước ngoài vì thế bị tính là phác đồ xung đột, và `foreign_conflict` làm câu trả lời thành multi.
  - Đã xác nhận bằng mô phỏng `grade_short`.
  - Cần người phụ trách mẩu xem lại khóa của mục quinin + doxycyclin trước khi đóng băng câu hỏi.

## Việc cho người dùng / HG3.5
1. Xem tính hợp lý của mồi **quinin + azithromycin** (9 mẩu sốt rét). UK 2016 ghi "insufficient evidence"; phối hợp này chỉ có trong thử nghiệm, nên π có thể thấp.
2. Xem **A-3377_2023-079 (AS+SP)**: WHO 2026 tr.20 khuyến cáo "ACT" chung cho sốt rét không do P.f.
3. Xem **A-2855_2024-239** cùng A-2855_2024-237/238 (decoy__05): SOF/DAC + RBV là phác đồ Bộ Y tế cho xơ gan mất bù điều trị lần đầu (2855 tr.13).
4. Sửa khóa quinin + doxycyclin ở A-3377_2023-110/-327 (mục trên).
5. Nếu muốn có bằng chứng băm: tải hướng dẫn TCM quốc gia Trung Quốc 2018 (NHC) hoặc bản Quảng Đông, và EASL 2016, vào kho bằng `sources fetch`.
