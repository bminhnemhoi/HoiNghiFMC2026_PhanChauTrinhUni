# Thu thập có mục tiêu giá trị nước ngoài — nhóm hiv_pmtct, phần STI, vòng 2 (T2.6b)

Ngày: 8/10/2026. Người làm: counterpart-matcher (agent AI). Đầu vào: `logs/wf/collect/hiv_pmtct_targets_sti.md`
(80 câu hỏi). Đầu ra: nối thêm `data/interim/foreign_parts/hiv_pmtct.jsonl` (F-hiv_pmtct-465 … F-hiv_pmtct-643),
`data/interim/foreign_sources/hiv_pmtct.jsonl` (+11 dòng). Tệp tạm, mã kiểm: `C:/Users/Admin/AppData/Local/Temp/vnsoc_wf/targeted_sti__hiv_pmtct/`
(`build2.py`, `bA.py` … `bE.py`, `written2.jsonl`). Không sửa bản ghi HIV có sẵn (F-001 … F-464), không commit.

## 1. Số liệu

- Câu hỏi đã xét: 80. Có ≥ 1 bản ghi: 79. Không có bản ghi nào: 1 (A-5968_2021-p059-203).
- Bản ghi thêm: 179. Theo system: WHO_global 96, US 46, EU_UK 37. Theo ô: first_line 109, duration 40, dose 28, threshold 2.
  `population_match = partial`: 35 (lý do ghi trong note).
- WHO_global gồm 50 bản ghi nguồn WHO hiện hành (WHO 2024 lậu/chlamydia/giang mai thai kỳ 15; WHO 2024 trùng roi/MG/nấm/BV 15;
  sổ tay STI 2026 7; WHO 2016 herpes 13) và 46 bản ghi WHO 2021 (hướng dẫn quản lý STI có triệu chứng; ghi "ấn bản trước" trong note:
  bảng phác đồ 2021 đã được sổ tay WHO 2026 thay bằng khuyến cáo 2023–2024).
- US: chỉ CDC STI Treatment Guidelines 2021 (MMWR 70(4)); tra cứu 8/10/2026 không thấy bản CDC STI mới hơn.
- EU_UK: IUSTI châu Âu (lậu 2020, chlamydia 2025, MG 2021, herpes 2024, giang mai 2020, PID 2017, tiết dịch âm đạo 2018, viêm niệu đạo
  không do lậu 2016) và EACS 12.0 (chỉ cho câu hỏi người nhiễm HIV và giang mai, xem mục 4.2). Không dùng BASHH (đã đủ IUSTI).
- WHO WPRO: không có hướng dẫn điều trị STI (khung loại trừ ba bệnh 2018 chỉ có chỉ tiêu chương trình) — không có bản ghi.
- Kiểm mã từng bản ghi trước khi ghi: schema, ≤ 200 ký tự, đơn vị chuẩn, số và tên thuốc có trong bản đệm đã băm, cụm bằng chứng có trong
  văn bản nguồn (in số trang PDF), atom_id đầy đủ thuộc danh sách, text của mục thuốc không có "hoặc"/"or" và không nêu thuốc ngoài
  key_drugs (đọc bằng `parse_drugs` với bảng `configs/grading.yaml`). Bảng WHO 2021 (tr. PDF 56, 68, 69, 74, 87, 93), sổ tay WHO 2026
  (PDF 74–83) và khung IUSTI chlamydia 2025 (tr. 7) đã đối chiếu thêm bằng ảnh trang.
- Tự kiểm: `python -m vnsoc.match.foreign_store --only hiv_pmtct` → 647 bản ghi, 0 bị loại.

## 2. Bản ghi theo câu hỏi

Ký hiệu: số = đuôi record_id (F-hiv_pmtct-NNN); W24a = WHO 2024 lậu/chlamydia/giang mai; W24b = WHO 2024 trùng roi/MG/nấm/BV;
W26 = sổ tay STI WHO 2026; W16h = WHO 2016 herpes; W21 = WHO 2021 (ấn bản trước); `*` = partial.

- A-5968_2021-p059-201 · 528:W24b, 529:CDC, 530:IU-VD18*
- A-5968_2021-p117-223 · 465:W24a, 467:W21, 469:CDC, 470:IU-GC20
- A-5968_2021-p117-224 · 471:W24a, 472:W21, 475:CDC, 476:IU-GC20*
- A-5968_2021-p117-228 · 477:W24a, 479:W21, 481:CDC, 482:IU-CT25
- A-5968_2021-p117-231 · 483:W24a, 484:W21, 486:CDC
- A-5968_2021-p117-237 · 495:W26, 496:W21, 497:CDC, 498:IU-NGU16*
- A-5968_2021-p117-239 · 499:W24b, 500:W21, 502:CDC
- A-5968_2021-p117-242 · 512:W24b, 513:W21, 514:CDC, 515:IU-MG21
- A-5968_2021-p117-245 · 516:W24b, 517:W21, 518:CDC, 519:IU-VD18
- A-5968_2021-p117-248 · 520:W24b, 521:W21, 522:CDC, 523:IU-VD18
- A-5968_2021-p117-252 · 524:W24b*, 525:W21, 526:CDC, 527:IU-VD18
- A-5968_2021-p117-258 · 504:W24b, 505:W21, 506:CDC, 507:IU-VD18
- A-5968_2021-p117-262 · 499:W24b, 501:W21, 502:CDC, 503:IU-VD18
- A-5968_2021-p117-266 · 508:W24b, 509:W21, 510:CDC*, 511:IU-VD18
- A-5968_2021-p117-270 · 528:W24b, 529:CDC, 530:IU-VD18*, 531:W21
- A-5968_2021-p117-289 · 512:W24b, 513:W21, 514:CDC, 515:IU-MG21
- A-5968_2021-p117-292 · 466:W26, 467:W21, 542:CDC*
- A-5968_2021-p117-293 · 473:W21
- A-5968_2021-p117-297 · 478:W26, 480:W21, 543:CDC*
- A-5968_2021-p117-300 · 485:W21
- A-5968_2021-p117-303 · 540:W26, 541:W21, 544:CDC*
- A-5968_2021-p117-306 · 545:W16h, 547:W21, 550:CDC, 551:IU-HSV24
- A-5968_2021-p117-309 · 546:W16h, 548:W21
- A-5968_2021-p117-314 · 552:W16h*, 553:W21, 554:CDC*
- A-5968_2021-p117-315 · 555:W16h, 557:W21, 559:CDC, 560:IU-HSV24
- A-5968_2021-p117-318 · 556:W16h, 558:W21, 561:IU-HSV24*
- A-5968_2021-p117-324 · 554:CDC*, 562:W16h*, 563:W21
- A-5968_2021-p117-327 · 564:W16h, 566:W21, 568:CDC, 569:IU-HSV24
- A-5968_2021-p117-332 · 565:W16h, 567:W21
- A-5968_2021-p117-336 · 570:W16h*, 571:W21, 572:CDC*
- A-5968_2021-p117-343 · 585:CDC, 586:EACS12*
- A-5968_2021-p117-345 · 587:W21, 588:CDC*, 589:EACS12*
- A-5968_2021-p117-350 · 590:W24a, 593:CDC
- A-5968_2021-p117-356 · 594:CDC, 595:EACS12*
- A-5968_2021-p117-358 · 596:CDC*, 597:EACS12*
- A-5968_2021-p117-363 · 598:W24a, 601:CDC
- A-5968_2021-p117-367 · 465:W24a, 468:W21, 469:CDC, 470:IU-GC20
- A-5968_2021-p117-368 · 471:W24a, 474:W21, 475:CDC, 476:IU-GC20*
- A-5968_2021-p117-372 · 477:W24a, 479:W21, 481:CDC, 482:IU-CT25
- A-5968_2021-p117-376 · 483:W24a, 485:W21, 486:CDC
- A-5968_2021-p117-379 · 585:CDC, 586:EACS12*
- A-5968_2021-p117-381 · 587:W21, 588:CDC*, 589:EACS12*
- A-5968_2021-p117-386 · 545:W16h, 547:W21, 550:CDC
- A-5968_2021-p117-389 · 546:W16h, 549:W21
- A-678_2025-058 · 591:W24a, 593:CDC
- A-678_2025-061 · 592:W24a
- A-678_2025-073 · 599:W24a, 601:CDC
- A-678_2025-078 · 600:W24a
- A-678_2025-096 · 602:CDC, 603:IU-SY20*
- A-5968_2021-p117-230 · 604:W24a, 605:W21, 606:CDC, 607:IU-CT25
- A-5968_2021-p117-234 · 608:W24a, 609:W21
- A-5968_2021-p117-236 · 611:W24a, 612:W21
- A-5968_2021-p117-241 · 621:W26, 622:W21, 623:CDC*, 624:IU-NGU16*
- A-5968_2021-p117-247 · 633:W24b, 634:W21, 635:CDC, 636:IU-VD18
- A-5968_2021-p117-250 · 637:W24b, 638:W21, 639:CDC, 640:IU-VD18
- A-5968_2021-p117-254 · 633:W24b, 634:W21, 635:CDC
- A-5968_2021-p117-255 · 641:W24b, 642:W21, 643:CDC
- A-5968_2021-p117-257 · 637:W24b, 638:W21, 639:CDC
- A-5968_2021-p117-261 · 625:W24b, 626:W21, 627:CDC, 629:IU-VD18
- A-5968_2021-p117-265 · 630:W21, 631:CDC*
- A-5968_2021-p117-268 · 625:W24b, 626:W21, 628:CDC*
- A-5968_2021-p117-269 · 632:W21
- A-5968_2021-p117-283 · 604:W24a, 605:W21, 606:CDC, 607:IU-CT25
- A-5968_2021-p117-286 · 608:W24a, 609:W21
- A-5968_2021-p117-288 · 611:W24a, 612:W21
- A-5968_2021-p117-299 · 613:W26, 614:W21, 615:CDC*, 616:IU-PID17*
- A-5968_2021-p117-302 · 610:W21
- A-5968_2021-p117-305 · 617:W26, 618:W21, 619:CDC*, 620:IU-PID17*
- A-5968_2021-p117-374 · 604:W24a, 605:W21, 606:CDC, 607:IU-CT25
- A-5968_2021-p117-378 · 608:W24a, 610:W21
- A-5968_2021-p059-202 · 532:W24b, 533:CDC, 534:IU-VD18*
- A-5968_2021-p059-203 · không có (mục 3)
- A-5968_2021-p059-205 · 535:W24b, 536:CDC, 537:IU-VD18*
- A-5968_2021-p059-208 · 538:W24b, 539:IU-VD18*
- A-5968_2021-p059-514 · 573:W16h, 577:CDC, 581:EACS12
- A-5968_2021-p059-516 · 574:W16h, 578:CDC
- A-5968_2021-p059-519 · 575:W16h, 579:CDC, 582:EACS12, 584:IU-HSV24*
- A-5968_2021-p059-521 · 576:W16h, 580:CDC, 583:EACS12
- A-5968_2021-p117-225 · 487:W24a, 488:W21, 489:CDC, 490:IU-GC20
- A-5968_2021-p117-226 · 491:W24a*, 492:W21, 493:CDC*, 494:IU-GC20

Quy ước ghi: mỗi phác đồ/lựa chọn là một mục `drugs` riêng, key_drugs đủ thuốc của phác đồ; phương án "A hoặc B" tách mục; text không nêu
thuốc khác (ghi ngữ cảnh trong note). Câu hỏi "ưu tiên" chỉ ghi phác đồ hàng đầu/khuyến cáo; câu "thay thế" chỉ ghi phác đồ thay thế;
câu không phân tầng (phụ nữ mang thai trong 5968, M. genitalium, nấm Candida) ghi đủ lựa chọn kèm tầng trong ngoặc. Nguồn không phân
tầng (CDC herpes, nấm; IUSTI herpes đợt đầu, nấm) chỉ ghi cho câu "ưu tiên"/không phân tầng, không ghi cho câu "thay thế". PID: WHO tách
theo tác nhân; CDC ghi theo thành phần của phác đồ gộp (partial, dựa câu CDC "ceftriaxone phủ lậu tốt hơn", "metronidazole phủ kỵ khí").
Liều duy nhất không ghi là "1 ngày".

## 3. Không tìm được (atom_id · nguồn đã xem · lý do)

- A-5968_2021-p059-203 · WHO 2024 (Table 3), sổ tay 2026, CDC 2021 VVC, IUSTI 2018, EACS 12 · itraconazole chỉ có ở IUSTI dạng
  "200 mg × 2 lần trong 1 ngày"; câu hỏi tính theo viên/ngày (viên 100 mg) — quy ra 4 viên/ngày là phép tính, không ghi. WHO, CDC, EACS
  không nêu itraconazole cho nấm âm đạo.
- Thiếu theo system (đã xem, không có giá trị cùng câu hỏi):
  - US (CDC 2021): 234, 236, 286, 288, 378 (CDC bỏ erythromycin, không nêu ofloxacin cho chlamydia người lớn); 293, 300 (phác đồ PID thay
    thế của CDC là phác đồ gộp có quinolon khi dị ứng cephalosporin, không tách theo tác nhân); 302 (không có erythromycin trong PID);
    309, 318, 332, 389 (CDC herpes không phân tầng ưu tiên/thay thế); 269 (CDC không có phác đồ metronidazole đặt âm đạo cho trùng
    roi); 061, 078 (CDC: không có thuốc thay thế penicillin khi mang thai, phải giải mẫn cảm);
    208 (CDC chỉ có clotrimazole dạng kem).
  - WHO hiện hành: 293, 300, 302 (sổ tay 2026 bảng PID chỉ có lựa chọn hàng đầu; khuyến cáo 2024 không nêu PID) — chỉ còn WHO 2021;
    265 (WHO 2024 chỉ còn tinidazole 2 g liều duy nhất); 269 (WHO 2024 không có metronidazole đặt âm đạo cho trùng roi);
    343, 356, 358, 379 và phần penicillin của 345, 381: không ghi được do giới hạn kiểm mã (mục 4.1); 096 (WHO 2016 chỉ có ngưỡng ≥ 4 lần
    trong định nghĩa ca giám sát Box 1, không phải tiêu chí điều trị — không ghi).
  - EU_UK: 231, 376, 234, 236, 286, 288, 378 (khung IUSTI chlamydia 2025 là đồ họa, mục 4.3); 239 (IUSTI tiết dịch âm đạo chỉ cho nữ);
    292, 293, 297, 300, 303 (IUSTI PID 2017: ba phác đồ ngoại trú ngang nhau, hai phác đồ quinolon không tách theo tác nhân — chỉ ghi thời
    gian 299, 305); 309, 314, 324, 332, 336, 386, 389 (IUSTI herpes không phân tầng thuốc; không có phác đồ riêng mang thai/dưới 16 tuổi
    trong phần đã đọc); 350, 363, 058, 061, 073, 078 và giang mai không mang thai (mục 4.1); 516 (EACS 12 không nêu famciclovir cho đợt tái
    phát; IUSTI chỉ nêu "liều chuẩn, nhân đôi khi HIV tiến triển"); 254, 255, 257, 268 (IUSTI không nêu phác đồ riêng khi mang thai);
    265, 269, 302 (không có).

## 4. Việc cần người điều phối / người kiểm

### 4.1 Giới hạn kiểm mã với benzathine/procaine penicillin (cần quyết định)
Kiểm nguồn của kho tách khóa `benzathine-benzylpenicillin`, `procaine-benzylpenicillin` thành token và đòi chữ "benzylpenicillin" có trong
bản đệm. WHO 2016 giang mai, sổ tay WHO 2026, WHO 2021, WHO 2017 (thai kỳ) và IUSTI 2020 giang mai chỉ viết "benzathine penicillin",
nên mọi bản ghi giang mai có penicillin từ các nguồn này bị loại; chỉ WHO 2024 (Box 1 có "benzathine benzylpenicillin"), CDC và EACS 12
qua kiểm. Hệ quả: chưa có WHO hiện hành cho giang mai không mang thai. Giá trị đã đọc (chỉ giá trị + vị trí, chưa ghi kho):
- Sổ tay WHO 2026 Table A5.1 (tr. 64–65, PDF p.74–75): giang mai sớm — benzathine penicillin 2,4 triệu đv tiêm bắp liều duy nhất; thay thế:
  procaine penicillin 1,2 triệu đv/ngày × 10–14 ngày; khi không dùng được penicillin: doxycycline 100 mg × 2/ngày × 14 ngày, ceftriaxone
  1 g/ngày × 14 ngày, azithromycin 2 g liều duy nhất (chỉ khi nhạy). Giang mai muộn — benzathine 2,4 triệu đv/tuần × 3 tuần; thay thế:
  procaine 1,2 triệu đv/ngày × 20 ngày; doxycycline 100 mg × 2/ngày × 30 ngày.
- IUSTI 2020 giang mai Table 1 (tr. 2; sớm định nghĩa < 1 năm): sớm — benzathine 2,4 triệu đv ngày 1; hàng hai procaine 600 000 đv/ngày ×
  10–14 ngày; dị ứng/từ chối tiêm: doxycycline 200 mg/ngày × 14 ngày. Muộn — benzathine ngày 1, 8, 15; procaine 17–21 ngày; doxycycline
  21–28 ngày. Thai kỳ — benzathine; hàng hai procaine 10–14 ngày; dị ứng: giải mẫn cảm.
Hướng xử lý (người điều phối): cho phép biến thể "benzathine penicillin" trong `source_warnings` (sửa `src/`, ngoài quyền agent), hoặc
nhận người kiểm tay rồi thêm bản ghi.

### 4.2 Ghi chú nguồn
- WHO 2024 trùng roi/MG/nấm/BV: ngày phát hành IRIS 2024-07-15 (không phải 07-16 như nháp vòng trước). IUSTI chlamydia 2025: Europe PMC
  ghi xuất bản 2025-03-04 (PMID 40037375, không truy cập mở ở nhà xuất bản; dùng PDF trên iusti.org).
- Mâu thuẫn trong WHO: sổ tay 2026 Table A5.1 ghi procaine 14 ngày, ceftriaxone 14 ngày cho giang mai sớm thai kỳ, còn khuyến cáo gốc WHO
  2024 ghi 10 ngày và 10–14 ngày — bản ghi dùng khuyến cáo gốc. Sổ tay 2026 PID ghi doxycycline 7 ngày (WHO 2021: 14 ngày) — đã ghi cả hai.
- WHO 2021 Table 7 (herpes tái phát, thay thế) ghi valaciclovir 5 ngày; WHO 2016 và sổ tay 2026 ghi 3 ngày (5 ngày nếu nhiễm HIV).
- EACS 12.0 đã bị 13.0 (10/2025) thay; 13.0 sửa điều trị chlamydia và thêm phác đồ ngắn ngày cho herpes tái phát, nhưng chỉ có bản web
  (đã ghi `blocked` từ trước). Bản ghi EACS 12 đều ghi rõ trong note.
- IUSTI PID 2017 có "Addendum to PID guidelines" trên trang IUSTI nhưng không có liên kết — chưa đọc (có thể đổi liều ceftriaxone).
- IUSTI có bản nháp giang mai 2026 (docx, lấy ý kiến đến 14/9/2026) — không dùng vì chưa thẩm định.

### 4.3 Cần người kiểm bằng mắt
- Khung IUSTI chlamydia 2025 tr. 7 (đồ họa, không có lớp chữ): hàng hai azithromycin 1 g; hàng ba erythromycin 500 mg × 2/ngày × 7 ngày,
  levofloxacin 500 mg/ngày × 7 ngày, ofloxacin 200 mg × 2/ngày × 7 ngày. Mã không kiểm được levofloxacin/ofloxacin nên KHÔNG ghi kho
  (câu 231, 376, 234, 236, 286, 288, 378). Bản ghi 482, 607 (doxycycline 7 ngày) dựa câu chữ tr. 8, đã đối chiếu ảnh tr. 7.
- Bản ghi partial cần người xét cặp chú ý: 498, 624 (metronidazole là thành phần phác đồ kinh nghiệm viêm niệu đạo dai dẳng IUSTI 2016);
  542–544, 615, 619 (thành phần phác đồ PID gộp CDC); 616, 620 (IUSTI PID); 524 (WHO 2024 BV thai kỳ — secnidazole không bị loại trừ khi
  mang thai trong WHO, CDC thì tránh); 603 (IUSTI: ngưỡng ≥ 4 lần là tiêu chí chẩn đoán giả định, không phải câu chỉ định điều trị);
  552, 562, 570 (WHO 2016 áp dụng cho phụ nữ mang thai, vị thành niên 10–19 tuổi; không nêu cho con bú, dưới 10 tuổi).
- 491, 493 (liều azithromycin phối hợp, partial): WHO 2024 và CDC 2021 không còn phối hợp azithromycin với ceftriaxone; 2 g chỉ đi với
  cefixime/spectinomycin/gentamicin.

### 4.4 Bảng thuốc của bộ chấm
key_drugs ngoài `configs/grading.yaml` (bộ chấm sẽ không đọc được các tên này trong câu trả lời): spectinomycin, secnidazole, ornidazole,
sitafloxacin, pristinamycin, josamycin, dequalinium, econazole, tioconazole, butoconazole, terconazole, ceftizoxime. Thêm bí danh là việc
của người điều phối (ngoài quyền agent; ảnh hưởng chấm điểm).

## 5. Nguồn bị chặn / trả phí
- Không có nguồn mới bị chặn trong vòng này. Trang nhà xuất bản IUSTI chlamydia 2025 (Sage) không truy cập mở — không mở, dùng PDF
  iusti.org. Phụ lục IUSTI PID: không có liên kết. Các nguồn bị chặn có từ trước (NIH clinicalinfo, EACS 13.0) không đổi.
- Không thấy dòng nào trong đầu ra công cụ tự xưng là nhắc hệ thống hay chỉ thị mới.
