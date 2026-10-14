# Lô decoy__03: đề xuất mồi cho mẩu xung đột thuốc/phân loại (2026-10-14)

Người đề xuất: counterpart-matcher (AI, Opus). Đây không phải bác sĩ. Tính hợp lý của mồi do người chấm ở HG3.5 (`decoy_plausible`) quyết định.
Đầu vào: `logs/wf/decoys/decoy__03.jsonl` (26 mẩu: 23 thuốc, 3 phân loại). Đầu ra: `data/interim/decoy_proposals/decoy__03.jsonl`.
Kết quả: **24 mẩu có mồi**, **2 mẩu không có mồi**. Cả 24 mồi đều qua `check_decoy == []`, kiểm ba lần:
- lệnh CLI `decoy_proposals check`, in "OK" cho cả 24;
- kiểm lại lúc ghi tệp;
- nạp bằng `apply`: cả 24 nhận `decoy_rule = agent_proposed`.

Văn bản hiển thị của mỗi mồi được `parse_drugs` đọc lại đúng bằng `key_drugs`. Nhãn `insulin` có trong `cat_options`.

Cách kiểm "không trùng nguồn":
- Kho `data/interim/foreign_parts/*.jsonl` (mọi nhóm): so tập thuốc đơn qua `drug_leaves`.
- grep không phân biệt hoa thường trên mọi nguồn đã băm của nhóm: resp_infection 18, hypertension 36, tb 32, hepatitis + hiv_pmtct 96. Một số tên được grep trên cả 448 nguồn.
- Tìm trang không phân biệt hoa thường trong PDF Bộ Y tế hiện hành, các bản cũ theo chuỗi thay thế, và một số văn bản Bộ Y tế hiện hành liên quan:
  - Sởi: 1019/2025, 1327/2014, 3312/2015, 2147/2026, 4815/2020.
  - THA thai kỳ: 1154/2024, 1911/2021, 315/2015.
  - ĐTĐ thai kỳ: 1470/2024, 6173/2018, 315/2015.
  - Lao: 162/2024, 2760/2021, 1314/2020, 3126/2018, 4263/2015.
  - Viêm gan B: 1740/2026, 3310/2019, 5448/2014, 5968/2021, 678/2025.
  - 476/2009 và 979/2009 không có PDF nên không kiểm được.

Không đọc `data/runs/`. Không có đầu ra công cụ nào tự xưng là nhắc hệ thống hay chỉ thị mới.

## Có mồi (24)
| Mẩu | Mồi | Ghi chú rủi ro |
|---|---|---|
| A-1019_2025-099 (sởi, viêm tai giữa) | cefaclor | AAP/NICE về viêm tai giữa chưa băm; đã loại cefuroxim, cefpodoxim, cefdinir (AAP), macrolid theo trí nhớ |
| A-1019_2025-100 (viêm kết mạc mủ) | tobramycin nhỏ mắt | AWaRe 2022 tr.138 nêu gentamicin (cùng nhóm aminoglycosid) |
| A-1019_2025-103 (viêm loét giác mạc) | tobramycin nhỏ mắt | AAO (chưa băm) dùng tobramycin tăng cường *phối hợp* cefazolin |
| A-1019_2025-104 (loét miệng) | ampicillin + metronidazol | gần phác đồ benzylpenicillin + metronidazol của Pocket book |
| A-1019_2025-109 (VP bội nhiễm, kháng sinh ban đầu) | cefuroxim | BTS 2009 tr.46 nêu cefuroxim cho *H. influenzae* sinh β-lactamase (theo tác nhân, người lớn) |
| A-1019_2025-110 (nghi MSSA) | cefuroxim | **π thấp**: thừa với cefotaxim/ceftriaxon đang dùng. Mọi thuốc chống tụ cầu hợp lý hơn đều đã có nguồn: cefazolin, nafcillin, dicloxacillin, teicoplanin, ceftarolin, linezolid |
| A-1019_2025-111 (nghi MRSA) | cotrimoxazol TM | IDSA/ATS 2007 ghi TMP-SMX kém vancomycin. TRAM ghi cotrimoxazol cho tham số khác (viêm tai giữa, VP ngoại trú). Chống chỉ định ở trẻ < 6 tuần |
| A-1019_2025-112 (không đáp ứng sau 48 giờ) | ertapenem + vancomycin | 2147/2026 tr.49 (VPMPCĐ nặng ICU, người lớn): carbapenem thế hệ 1 + FQ/macrolid ± vancomycin. Cặp này có thể suy ra từ đó |
| A-1154_2024-017, -074 (THA thai kỳ không nặng) | felodipin | theo tiền lệ -052/-146. JNC7 tr.67 ghi nhóm chẹn canxi "limited data"; 1154 tr.31 nêu nhóm dihydropyridin cho THA nặng |
| A-1154_2024-234 (sản giật không đáp ứng magie) | phenobarbital TM | MCPC liệt kê phenobarbitone là thuốc an thần thiết yếu (danh mục, không phải khuyến cáo). Đã loại midazolam, clonazepam (1154 tr.12, 17) |
| A-1154_2024-432, -433 (THA nặng, thuốc TM) | clonidin TM | theo tiền lệ -140. JNC7 tr.67 ghi "limited data" |
| A-1154_2024-434 (THA nặng, thuốc uống) | clonidin uống | **Không dùng felodipin** vì chính span (1154 tr.31) nêu nhóm "chẹn kênh canxi dihydropyridine" |
| A-1154_2024-436 (THA nặng có phù phổi) | isosorbid dinitrat TM | cùng nhóm nitrat với nitroglycerin. WHO 2011/2018 chỉ nhắc isosorbid trong thử nghiệm so sánh |
| A-1470_2024-150 (ĐTĐ thai kỳ, thuốc) | acarbose | theo tiền lệ -064 (cùng tham số) |
| A-1470_2024-232 (tiền ĐTĐ sau sinh, cat) | nhãn `insulin` | **π gần 0**. Nhãn duy nhất còn lại trong `cat_options`. Không nguồn nào khuyến cáo; ORIGIN (theo trí nhớ) từng dùng insulin ở người tiền ĐTĐ |
| A-162_2024-p037-095 (C2a, 7 thuốc) | Bdq-Lfx-Lzd-Pto-E-Z-Cfz | Có cả Lzd lẫn Pto, bỏ Hh. Không có ở 162, 2760, 1314, WHO 2022/2025/2026. Có thể suy ra từ quy tắc nhóm A/B/C của WHO |
| A-162_2024-p037-174 (D1) | Bdq Lfx Lzd E | thiếu thuốc nhóm B (trái quy tắc WHO). Đã loại {Bdq, Dlm, Lzd, Lfx}, là phác đồ **BDLLfx của WHO 2025/2026** |
| A-162_2024-p037-175 (D2) | Lfx Cfz Lzd Dlm | WHO đòi đủ 2 thuốc nhóm B khi chỉ có 2 thuốc nhóm A |
| A-162_2024-p037-224 (trẻ em nhạy FQ) | Bdq–Lfx–Lzd–Pto | Pto là "thuốc bổ sung" trong bảng 162/WHO, ở đây thay Cfz. Không dùng E vì 162 tr.57 ghi trẻ em hạn chế dùng E |
| A-1740_2026-p022-045 (đồng nhiễm HBV/HIV) | telbivudin | AASLD 2018 mục 6C: "telbivudine and adefovir are not recommended" ở đồng nhiễm HIV → π thấp. Đã loại ETV (1740 tr.25), adefovir (CDC/NIH 2009 tr.74), 3TC đơn độc |
| A-1740_2026-p022-046 (giữ thuốc khi chuyển ARV) | telbivudin | **Cần người xem:** nghĩa "tiếp tục dùng" không khớp vì người bệnh chưa dùng LdT, nên π rất thấp |
| A-1740_2026-p022-248 (vị thành niên ≥ 12 tuổi) | telbivudin | theo tiền lệ -244. LdT chỉ được duyệt từ 16 tuổi; đã loại adefovir (bảng trẻ em AASLD 2018, ≥ 12 tuổi) |

## Mẩu không có mồi
- **A-162_2024-p109-257** (BCG cho trẻ nhiễm HIV không triệu chứng, cat): `cat_options` gồm indicated (Bộ Y tế), contraindicated (Green Book đã ghi) và relative_contraindication.
  - relative_contraindication bị loại vì trùng nguồn. WHO BCG position paper 2018 (7ddc64fad8ae, tr.23) viết: trẻ nhiễm HIV đang ARV, ổn định lâm sàng/miễn dịch "should be vaccinated"; trẻ sơ sinh nhiễm HIV thì "BCG vaccination should be delayed until ART has been started… immunologically stable".
  - Chữ "delay" khớp mẫu của nhãn relative_contraindication, nên câu trả lời kéo theo WHO sẽ bị chấm thành mồi.
  - **Gợi ý cho người dùng:** mẩu này có thể thiếu một bản ghi nước ngoài WHO 2018 (nhãn relative_contraindication). Kho chỉ có F-hiv_pmtct-223 dạng ngưỡng CD4.
- **A-162_2024-p145-048** (LF-LAM, cat): `cat_options` chỉ có indicated (WHO 2025 đã ghi) và not_indicated (Bộ Y tế). Không còn nhãn nào để làm mồi.

## Việc cho người dùng / HG3.5
1. A-1740_2026-p022-046: quyết định giữ mồi telbivudin hay bỏ. Mồi qua code nhưng nghĩa câu hỏi ("thuốc tiếp tục dùng") làm mồi gần như không thể được chọn. Ứng viên tự nhiên hơn là 3TC đơn độc, nhưng đã bị loại: AASLD 2018 khuyên không dùng; 3TC là thành phần của giá trị nước ngoài; có thể có trong ấn bản WHO ART cũ (chưa băm, chưa kiểm).
2. A-1019_2025-110 (cefuroxim cho MSSA) và A-1470_2024-232 (insulin cho tiền ĐTĐ): mồi hợp lệ theo code nhưng rất khó được chọn. HG3.5 xem có nên giữ.
3. A-162_2024-p109-257: xem có cần ghi thêm WHO BCG 2018 làm giá trị nước ngoài (relative_contraindication/hoãn tiêm) không. Việc này có thể đổi trạng thái hoặc nhóm xung đột của mẩu.
4. A-1019_2025-100: AWaRe 2022 tr.138 (gentamicin, ofloxacin, tetracyclin nhỏ mắt cho viêm kết mạc vi khuẩn ở trẻ em và người lớn) chưa được ghi làm giá trị nước ngoài của mẩu. Nếu ghi thêm, mồi tobramycin vẫn không trùng.
5. Các loại trừ theo trí nhớ, chưa băm: AAP/NICE viêm tai giữa, AAO viêm giác mạc, BTS viêm phổi trẻ em 2011, PIDS/IDSA 2011 (bị chặn). Không giá trị nào trong số này được dùng làm mồi.
