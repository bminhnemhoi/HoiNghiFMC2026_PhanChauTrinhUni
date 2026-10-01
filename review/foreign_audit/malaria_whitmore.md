# Kiểm độc lập kho nước ngoài — nhóm malaria_whitmore (2/10/2026)

Kiểm toán viên: agent AI integrity-auditor (Sonnet), không phải người. Loại agent này không có công cụ ghi tệp;
người điều phối chép nguyên nội dung báo cáo trả về vào tệp này và `malaria_whitmore.json`.

**Phán quyết:** PASS có điều kiện (13/141 bản ghi cần sửa, thêm 1 nguồn).

- Mẫu: 25/141 bản ghi, hạt 20261002 (`random.Random(20261002).sample(range(141), 25), sắp tăng`).
- ok 23 · fix 2 · error 0; giá trị và đơn vị đúng 25/25. Cận trên Clopper–Pearson tỷ lệ error 13,7% (hai phía).

## Kiểm toàn nhóm bằng mã

- 141/141 qua schema; url và fetched_at khớp chỉ mục bản đệm
- 7/7 page_sha256 có trong bản đệm và băm lại đúng; 7/7 URL tải lại ra đúng sha256
- foreign_store --only malaria_whitmore: 160 bản ghi, 0 bị loại
- số và tên thuốc có trên trang trích dẫn; không chép đoạn (chuỗi trùng dài nhất ở note 4 từ)
- đối chiếu giá trị và đơn vị cả 141 bản ghi: không sai

## 13 bản ghi cần sửa

- **F-malaria_whitmore-026** (first_version_date): WHO 2010 PDF tr.11–12 (Box 1): primaquine 0,75 mg/kg mỗi tuần × 8 tuần 'unchanged from the first edition (2006)' → first_version_date 2006; bỏ câu '2006 chưa mở'.
- **F-malaria_whitmore-027** (first_version_date): first_version_date = 2010 trái WHO 2010 Box 1 (đã có từ 2006).
- **F-malaria_whitmore-070** (note): Giá trị WHO 2010 bị bỏ từ 2015/2026 (WHO 2026 tr.179 §5.2.1.2: phác đồ 7 ngày artesunat/quinin + doxycyclin 'no longer generally recommended') mà không có dấu ấn bản cũ; locator §7.5.6 PDF tr.35.
- **F-malaria_whitmore-031** (note): Giá trị đổi/bỏ ở bản mới không dấu; trỏ tới bản ghi hiện hành tương ứng (F-030).
- **F-malaria_whitmore-032** (note): Không còn ngưỡng 4 tuổi ở WHO 2015/2026; thêm dấu ấn bản cũ.
- **F-malaria_whitmore-045** (note): Giá trị đổi/bỏ ở bản mới không dấu; trỏ tới F-044.
- **F-malaria_whitmore-072** (note): Giá trị đổi/bỏ ở bản mới không dấu; trỏ tới F-007.
- **F-malaria_whitmore-076** (note): Giá trị đổi/bỏ ở bản mới không dấu; trỏ tới F-075.
- **F-malaria_whitmore-035** (values.text): Lịch '0, 12, 24 giờ rồi mỗi ngày' không có trong WHO 2026 (không trang nào của bản đệm); có ở WHO 2010 tr.55, CDC Table 5, UK Box 6 → bỏ lịch hoặc dẫn đúng nguồn.
- **F-malaria_whitmore-016** (note): Note 'không với 0,5 mg/kg/ngày' sai: WHO 2026 tr.201 và 207 vẫn có 0,5 mg/kg/ngày × 7 ngày (tổng 3,5 mg/kg).
- **F-malaria_whitmore-124** (values/split): Note nhóm viêm phổi sai (nhiều thùy kèm cấy máu dương: 4 tuần, NT Table 1 tr.7); mã hóa lo=2, hi=4, cmp '>=' cho 3 nhóm là mơ hồ → tách 3 bản ghi.
- **F-malaria_whitmore-111** (key_drugs): Đổi 'sulfamethoxazole+trimethoprim' thành 'co-trimoxazole' (khóa có trong configs/grading.yaml, đúng khóa mẩu 6101/2019).
- **F-malaria_whitmore-135** (key_drugs): Như F-111.

Chỉ chỉnh locator/dấu (không tính vào 13):

- F-malaria_whitmore-040, F-malaria_whitmore-066, F-malaria_whitmore-074: thêm 'Box 8' vào locator
- F-malaria_whitmore-008, F-malaria_whitmore-019, F-malaria_whitmore-031, F-malaria_whitmore-072: dùng PDF gốc WHO 2015 (bitstream ca4597bf-647a-4cde-b150-9a4e1e5b991c, sha256 5a15cff8…cf3b) để ghi trang 13, 69, 12, 53
- F-malaria_whitmore-017, F-malaria_whitmore-018, F-malaria_whitmore-019: ghi 'giữ nguyên ở 2026'

## Lỗi hệ thống

- first_version_date = năm sớm nhất đã mở (không phải ấn bản đầu tiên chứa giá trị); quy tắc đề xuất: dùng năm mà ấn bản đã mở tự ghi là 'không đổi'; không xác minh được thì để None và ghi 'sớm nhất đã xác minh'
- 6 bản ghi WHO cũ có giá trị đã đổi/bỏ ở bản mới mà không có dấu ấn bản cũ
- khóa thuốc 'sulfamethoxazole+trimethoprim' (F-111, F-135) không có trong configs/grading.yaml
- cổng mã foreign_store chỉ kiểm số có trong cả tài liệu, không kiểm đúng trang của locator

## Nguồn chủ chốt còn thiếu

- **M1** WHO SEARO IMAI District Clinician Manual (16/12/2021), ISBN 9789290228905, IRIS 10665/350624 — §11.23 Melioidosis, PDF tr.322–323; bitstream cd5e5fb1-1094-44ec-a76a-7db488f81581 (sha256 b69df485…47e250, chưa vào bản đệm). Giá trị đã đọc: ceftazidim 2 g mỗi 6–8 giờ hoặc meropenem 1 g mỗi 8 giờ TM ≥ 10 ngày; uống tiếp ≥ 3 tháng (6 tháng nếu thể thần kinh hoặc viêm tủy xương); TMP-SMX 160/800 × 2 viên mỗi 12 giờ (> 60 kg) hoặc 80/400 × 3 viên (40–60 kg); co-amoxiclav 500/125 × 3 viên mỗi 8 giờ (> 60 kg), × 2 viên (< 60 kg); doxycyclin 100 mg mỗi 12 giờ. sổ nguồn ghi sai 'WHO/WPRO Whitmore not_found'; schema chưa có nhãn SEARO (System: US|EU_UK|WHO_global|WHO_WPRO|OTHER)
- **M2** UKHSA 'Management of treatment failure (recrudescence) in falciparum malaria' (gov.uk, 14/11/2024, sửa 6/2/2025)
- **M3** WHO 'Malaria case management: P. vivax: a field guide' (IRIS 10665/384936, 25/2/2026); WHO 'Management of severe malaria: a practical handbook' (IRIS 10665/79317, 2012)

Khoảng trống slot (nguồn đã có trong bản đệm):

- bảng liều theo cân nặng của AL, AS-AQ, ASMQ, DHA-PPQ (WHO 2026 tr.175–178; CDC Table 1; UK Box 8) chưa có bản ghi
- thất bại/tái phát điều trị (WHO 2026 §5.2.1.2 tr.179; UKHSA) chưa có bản ghi

## Ấn bản

- WHO 2026 (10/9/2026, IRIS 10665/387504) mới nhất
- CDC HTML cập nhật 17/8/2026 khớp các giá trị đã kiểm
- UK 2016 vẫn là bản BIA liệt kê
- NT 10/2/2024 vẫn mới nhất
- WHO 2010 và 2015 đã bị thay

Ghi chú: 5 mẩu nêu B. pseudomallei (A-2147_2026-p032-396/402/407; A-5642_2015-p059-291/292) có disease không chứa melioidosis/whitmore nên groups_for không lấy ứng viên từ nhóm này (đã xử lý: D35b + từ khóa 'pseudomallei').

Tái hiện: C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/verify__malaria_whitmore/ (g.py, mech.py, pagecheck.py, textcheck.py, ngram.py, sample.json); đối tượng: data/interim/foreign_parts/malaria_whitmore.jsonl sha256 db47539e…18c86d (không đổi trong lúc kiểm).
