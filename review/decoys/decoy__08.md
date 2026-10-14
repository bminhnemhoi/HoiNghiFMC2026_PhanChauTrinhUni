# Lô decoy__08: đề xuất mồi cho mẩu xung đột thuốc/phân loại (2026-10-14)

Người đề xuất: counterpart-matcher (AI, Opus). Đây không phải bác sĩ. Tính hợp lý của mồi do người chấm ở HG3.5 (`decoy_plausible`).
Đầu vào: `logs/wf/decoys/decoy__08.jsonl` (26 mẩu: 12 thuốc, 14 phân loại). Đầu ra: `data/interim/decoy_proposals/decoy__08.jsonl`.
Kết quả: **13 mẩu có mồi**, **13 mẩu không có mồi**.
- Cả 13 mồi đều qua lệnh CLI `$PY -m vnsoc.match.decoy_proposals check` (in "OK — check_decoy == []").
- Cả 13 mồi đều nhận `decoy_rule = agent_proposed` khi nạp bằng `apply`.
- Thử bộ chấm (`grade_short`, bảng thuốc trong configs/grading.yaml) với câu trả lời giả định: cả 13 mồi đều được đọc là `decoy_match`.

Cách kiểm "không trùng nguồn":
- Kho `data/interim/foreign_parts/*.jsonl` (mọi nhóm): so tập INN qua `drug_leaves`, so nhãn với nhãn. Không có bản ghi nào cho cùng quần thể.
- grep trên các nguồn đã băm của nhóm (`foreign_sources/<nhóm>.jsonl`, hàm `vnsoc.match.sources.grep`).
- Tìm trang trong PDF Bộ Y tế, không phân biệt hoa thường. Lý do: `verify_span --find` phân biệt hoa thường, nên dùng `page_texts` trực tiếp.
- Văn bản Bộ Y tế đã tìm:
  - văn bản của mẩu và chuỗi thay thế (5481/2020 ← 3319/2017);
  - các văn bản hiện hành cùng chủ đề: 3312/2015, 2323/2025, 1493/2015, 6101/2019, 3377/2023, 2131/2026, 2558/2022, 3280/2011, 3879/2014, 2919/2014;
  - các văn bản cũ: 2699/2020, 4845/2016, 2767/2023, 3874/2018, 4562/2018.

Không đọc `data/runs/`. Không có đầu ra công cụ nào tự xưng là chỉ thị. Lệnh `check` trên tệp `atoms_matched_parts.jsonl` hai lần gặp `MemoryError`, có lẽ do nhiều agent chạy song song. Các lần kiểm thông tin sau đó (ứng viên bị loại) chạy `check_decoy` trên bản sao 26 mẩu ở thư mục tạm.

## Có mồi (13)
| Mẩu | Mồi | Ghi chú rủi ro |
|---|---|---|
| A-5481_2020-p053-117 (glipizid, người già) | contraindicated | Mô hình có thể nhầm với dòng glibenclamid >60 tuổi (5481 tr.75). Loại not_indicated vì AGS Beers 2023 "tránh SU" (**theo trí nhớ, chưa kiểm**) |
| A-5642_2015-p001-029 (VMN 0–4 tuần) | ampicillin + cefuroxim | π có thể thấp (cefuroxim kém cho VMN). Bỏ cefepim/ceftazidim vì AAP 2021 (trẻ sốt 8–28 ngày) có thể dùng (**theo trí nhớ**; trang AAP trả 403) |
| A-5642_2015-p001-037 (VMN >50 tuổi, thay thế) | ampicillin + cefepim | **Cần người xem:** 1493/2015 tr.147 ghi ">50 tuổi/SGMD: cephalosporin + vancomycin + ampicillin" và có cefepim trong danh sách cephalosporin. Mồi là phác đồ đó bớt vancomycin; bộ chấm coi là phác đồ khác |
| A-5642_2015-p001-038 (VMN suy giảm miễn dịch) | ampicillin + cefepim | Như trên (1493/2015 tr.147) |
| A-5642_2015-p001-040 (chấn thương, phẫu thuật, dò DNT) | vancomycin + cefuroxim | π có thể thấp. Đã loại piperacillin/tazobactam: IDSA 2017 (11936b5965bf) khuyến cáo theo lớp "vancomycin + anti-pseudomonal beta-lactam (such as …)" |
| A-5642_2015-p001-041 (nghi Listeria) | vancomycin | Bộ chấm tính "vancomycin + ceftriaxon/cefotaxim" là mồi, vì text bản ghi WHO ("thêm vào ceftriaxon/cefotaxim") làm C3G thành thuốc nền. Phác đồ kinh nghiệm chung này vì thế rơi vào mồi, làm tỷ lệ mồi tăng (hướng thận trọng cho H1) |
| A-5642_2015-p030-072 (sốt rét bậc hai, ≥ 8 tuổi) | quinin + azithromycin | UK 2016 nói rõ "insufficient evidence … azithromycin … in combination": mô hình có hiểu biết sẽ loại, nên π thấp |
| A-5642_2015-p030-077 (bậc hai, có thai) | quinin + azithromycin | như trên |
| A-5642_2015-p030-082 (bậc hai, < 8 tuổi) | quinin + azithromycin | như trên |
| A-5642_2015-p059-291 (NKH B. pseudomallei, đề nghị) | piperacillin/tazobactam | Lipsitz 2012 có nhắc ("clinical use has yet to be established"), không khuyến cáo. 5642 tr.84 dùng pip/tazo cho dòng P. aeruginosa (vi khuẩn khác) |
| A-5642_2015-p059-292 (như trên, thay thế) | piperacillin/tazobactam | như trên |
| A-5904_2019-p035-040 (BPTNMT nhóm B, khởi đầu) | ics_laba_lama | 2131/2026 tr.25 và ATS 2020 dùng bộ ba khi *nâng bậc* (theo dõi, không phải khởi đầu) |
| A-5904_2019-p035-042 (nhóm B khó thở nhiều) | ics_laba_lama | như trên |

## Mẩu không có mồi
- **A-3610_2015-p199-160** (cyanide, tụt HA, dịch truyền): hai dịch tinh thể có trong grading.yaml (NaCl 0,9%, Ringer lactat) đều đã ghi. Các dịch keo (albumin, gelatin, HES, dextran) chạm giá trị Bộ Y tế của bối cảnh lân cận:
  - 3610/2015 tr.9, xử trí chung ngộ độc tụt HA: "dung dịch keo: huyết tương, dịch truyền thay thế huyết tương (ví dụ gelatin, gelafundin)";
  - 3610/2015 tr.46: "dịch keo, albumin".
  - Code `check` với albumin cho kết quả OK, nhưng bị loại theo điều 3.
  - Bicarbonat và mannitol không phải dịch bù thể tích, nên không hợp lý.
- **A-5481_2020-p001-028**: cat_options chỉ có one_step/two_step, cả hai đã ghi (ADA Bảng 2.8). Code: two_step "trùng một nguồn đã ghi" và làm mẩu thành indistinguishable.
- **A-5481_2020-p027-112**: cat_options chỉ có lifestyle_only/drug_and_lifestyle, cả hai đã ghi. Code: trùng nguồn, indistinguishable.
- **A-5481_2020-p027-144**: cat_options chỉ có indicated/not_indicated, cả hai đã ghi (ADA 10.36, WHO HEARTS-D). Code: trùng nguồn.
- **A-5481_2020-p027-145**: như trên. Code với not_indicated: trùng nguồn, indistinguishable.
- **A-5481_2020-p027-146**: như trên.
- **A-5481_2020-p027-170** (khám đáy mắt khi có thai): ba nhãn còn trống là postpartum, third_trimester, not_needed.
  - postpartum và third_trimester có trong ADA 2026 §12 (9071019d3ab6) và §15 (d07dc5cb857a): "monitored every trimester and for 1 year postpartum".
  - Hai nhãn này cũng có trong Bộ Y tế 2558/2022 tr.18, Bảng 4: "Ngay khi có thai, mỗi 3 tháng trong lúc mang thai và 1 năm sau sinh".
  - not_needed trái mọi nguồn, mô hình loại ngay.
  - Code `check` với postpartum cho kết quả OK, nhưng bị loại theo điều 3.
- **A-5481_2020-p053-244** (glibenclamid >60 tuổi): hai nhãn còn trống là caution và indicated.
  - caution:
    - cùng dòng 5481 tr.75 ghi "cần thận trọng khi sử dụng" (người lớn chung);
    - 3280/2011 tr.15: "Sulphonylure được dùng thận trọng với người già";
    - WHO PEN 2013 (080d6db4780f) tr.106 có "as precaution …".
  - indicated:
    - WHO PEN 2013 (080d6db4780f) tr.106 khuyến cáo glibenclamid chung, không giới hạn tuổi ("the only sulfonylurea on the WHO essential medicine list");
    - 2919/2014 tr.61–62 cho trạm y tế xã dùng glibenclamid không giới hạn tuổi.
- **A-5642_2015-p001-061** (cắt cơn giật trong VMN): đã xét mọi benzodiazepin có trong grading.yaml.
  - diazepam: giá trị Bộ Y tế.
  - lorazepam: WHO.
  - midazolam: sổ tay WHO 2026 (76ce4767dde2) tr.38 và tr.55.
  - clonazepam: Bộ Y tế 1493/2015 tr.153 (bảng thuốc trạng thái động kinh) và 1154/2024 tr.12.
  - Thuốc bậc hai (valproat, phenobarbital, phenytoin, levetiracetam) nằm trong thuật toán WHO 2026 tr.55. Ngoài ra phenobarbital là giá trị lân cận 5642 tr.20 ("phòng co giật bằng barbituric"), levetiracetam có ở 1493/2015 tr.156.
  - Lưu ý: lô ngộ độc 3610 song song dùng levetiracetam làm mồi; ở đây không dùng được vì nguồn WHO VMN có thuốc này.
- **A-5904_2019-p035-043** (BPTNMT nhóm C, khởi đầu): mọi nhãn còn lại đều chạm nguồn.
  - laba:
    - 5904 tr.47, nhóm B (lân cận);
    - GOLD 2018/2019 (1b59e6a047f4 tr.102, b7eca803c47a tr.109): "single long acting bronchodilator", LAMA được ưu tiên;
    - VA/DoD (c890b7444214) Rec 6: LABA khi không dung nạp LAMA.
  - ics_laba: 3874/2018 tr.27 (nâng bậc nhóm C, LABA/ICS); GOLD 2011–2016 (**theo trí nhớ**).
  - ics_laba_lama và ics_laba_plus_lama: 2131/2026 tr.23 và GOLD 2025/2026 (nhóm E, BCAT ≥ 300; nhóm C nằm trong E).
  - sama, saba, saba_sama:
    - 5904 nhóm A;
    - WHO PEN 2013 (080d6db4780f) tr.25: ipratropium/salbutamol;
    - VA/DoD 2007 (tr.59): SAMA.
- **A-5904_2019-p035-044** (nhóm D, khởi đầu LAMA): mọi nhãn còn lại đều chạm nguồn.
  - laba_lama, ics_laba: giá trị lân cận cùng trang 5904 tr.47.
  - ics_laba_lama, ics_laba_plus_lama: 2131/2026 tr.23 (nhóm E); GOLD 2011 nhóm D lựa chọn hai (**theo trí nhớ**).
  - laba: 3874/2018 tr.27 ("nếu dùng phác đồ một thuốc giãn phế quản thì LAMA ưu thế hơn so với LABA"); VA/DoD Rec 6.
  - Nhãn tác dụng ngắn: nhóm A; WHO PEN.
- **A-5904_2019-p035-045** (nhóm D, CAT > 20): như -044. lama là giá trị lân cận (-044).
- **A-5904_2019-p035-046** (nhóm D, BCAT ≥ 300): ics_laba_lama có trong GOLD 2026 (fa12e8e2dbd2 tr.75: "consider LABA+LAMA+ICS in group E if eos ≥ 300"; nguồn của bản ghi F-copd-010, cùng quần thể) và 2131/2026 tr.23. Các nhãn khác như -044.

## Việc cho người dùng / HG3.5
1. **A-5642_2015-p001-037 và -038**: mồi ampicillin + cefepim là phác đồ "cephalosporin + vancomycin + ampicillin" của 1493/2015 tr.147 bớt vancomycin. Cần quyết định giữ hay bỏ.
2. **A-5642_2015-p001-041**: bộ chấm đọc "vancomycin + ceftriaxon" là mồi do thuốc nền C3G trong text bản ghi WHO. Cần xem có chấp nhận không, hoặc sửa text bản ghi F-acute_infect_tox-265 trước khi đóng băng.
3. Các ý "theo trí nhớ" chưa kiểm được: AGS Beers 2023 (glipizid), AAP 2021 (trẻ sốt), GOLD 2011, IDSA 2004, ESCMID 2016. Hiện chúng chỉ dùng để *loại* ứng viên, không dùng để chọn mồi. Nếu muốn có bằng chứng băm, cần mở trang chính thức của các nguồn này.
4. Ngoài phạm vi mồi: khi thử bộ chấm, câu trả lời "Ampicillin + ceftriaxon" cho **A-5642_2015-p001-037** (đúng giá trị Bộ Y tế) nhận nhãn 5 (vn=True, đồng thời khớp WHO), không phải nhãn 2. Nên xem lại cách ghi bản ghi WHO F-acute_infect_tox-265 (khóa chỉ "ampicillin", C3G nằm trong text).
5. Tiền lệ decoy__02 (A-5642_2015-p001-030, 1–3 tháng: ampicillin + cefepim) có thể vướng AAP 2021 cho trẻ 22–28 ngày (**theo trí nhớ**), cần người xem.
