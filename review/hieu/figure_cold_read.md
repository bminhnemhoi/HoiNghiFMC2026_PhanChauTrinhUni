# Đọc hình như người đọc mới (issue #17, việc 5)

- **Ngày làm:** 16/12/2026. **Hỗ trợ AI:** có. Claude Code (AI) mở từng tệp ảnh trong `results/figures/` và đối chiếu với chú thích trong `manuscript/main.md` ở `main` (commit `b21d4ca`).
- **Hạn chế quan trọng:** AI đã đọc toàn bộ bài trong phiên này, nên **không phải người đọc mới thật sự**. Phần "hình này nói gì" dưới đây chỉ dựa vào hình và chú thích, nhưng danh sách "chỗ khó hiểu" có thể thiếu những chỗ mà người chưa biết bài mới vấp. **Hiếu nên tự mở từng hình, không đọc phần khác của bài, và thêm vào cuối tệp những chỗ mình vấp.**
- Không sửa hình, không sửa chú thích. Mọi mục là **Hỏi tác giả**.
- Hình đã xem: `fig1_composite.png`, `fig2_attribution.png`, `fig2c_two_baselines/fig2c_two_baselines.png`, `fig3_context_ladder.png`, `fig4_certified_bounds.png`, `fig5_version_drift.png`.

## Figure 1 (A: quy trình; B: giải phẫu một mẩu xung đột)

**Hình này nói gì (2 câu).** Panel A là sơ đồ sáu bước từ kho văn bản Bộ Y tế, qua mẩu khuyến cáo, đối chiếu nước ngoài, bộ câu hỏi và các lần chạy, tới chấm điểm, mỗi bước có số lượng kèm theo. Panel B lấy một mẩu (tuổi tối thiểu dùng phác đồ 3HP) và cho thấy giá trị Bộ Y tế hiện hành là ≥ 2 tuổi, giá trị đã bị thay là > 12, hai nguồn nước ngoài trùng giá trị, một nguồn nước ngoài khác (WHO 2024) là ≥ 0 và giá trị mồi là 4.

**Chỗ khó hiểu.**

1. **A, ô 1 và 2:** "supersession chains", "OCR", "atoms" không được giải nghĩa trong hình; chú thích cũng không nói "atom" là gì. Người đọc ngoài ngành sẽ không hiểu "66 atoms carry a superseded MoH value".
2. **A, ô 3:** "conflict atoms" và "H1 set 242 atoms in 191 conflict families" xuất hiện mà không nói "conflict" là xung đột với cái gì. Phải tới panel B mới đoán được.
3. **A, ô 4 và 5:** "DR6" xuất hiện hai lần mà không có chú giải trong hình. Chú thích có "(DR6)" nhưng không nói đó là quy tắc quyết định nào.
4. **A, ô 4:** các số "5,038", "1,409", "230", "180", "1,300" nằm chung một khối chữ nhỏ; khó nhìn ra số nào cộng thành số nào.
5. **B:** nhãn "L2", "L3", "L4" chỉ xuất hiện ở đây dạng nhãn trần; ý nghĩa chỉ có ở chú giải của Figure 2. Người đọc Figure 1 trước sẽ không biết L4 là "khớp giá trị nước ngoài".
6. **B:** chữ "> 12 → L3 (superseded MoH)" sát mép phải của hình (khoảng 1630/1652 px trong ảnh hiển thị), có nguy cơ bị cắt khi hình in nhỏ.
7. **B:** trục x ghi "Recorded value (years)" nhưng giá trị "> 12" và "≥ 2" là ngưỡng, không phải một giá trị đơn; chấm tròn đặt tại 12 và 2 có thể bị đọc như "đúng bằng 12 hoặc 2".
8. **B:** vùng tô xanh nhạt chỉ có chú giải nhỏ ở góc dưới phải ("MoH value ± tolerance (1)"). Không nói giá trị mồi (4) nằm ngoài vùng dung sai là điều cố ý.

## Figure 2 (A, B và C)

**Hình này nói gì (2 câu).** Panel A: với mỗi mô hình và ngôn ngữ, chia các câu trả lời ở điều kiện A1 theo nhãn L1–L6; phần lớn là L2 (đúng, xanh dương), L4 (khớp nước ngoài, cam) và L5 (không rõ nguồn, vàng), còn tỷ lệ khớp giá trị mồi là thanh đen nhỏ ở đáy. Panel B và C so sánh khác biệt giữa tỷ lệ khớp nước ngoài và khớp mồi (Δ) theo các cách đối chiếu khác nhau và so với một đường cơ sở khác: Δ đã đăng ký ≈ 0,11 (cột B) tức khoảng 11 trên 100 câu (cột C), và Δ nhỏ dần khi định nghĩa L4 chặt hơn.

**Chỗ khó hiểu.**

1. **A:** thanh đen "k_i-weighted decoy matches" nằm đè lên đáy đoạn xanh dương (L2) nên dễ bị đọc là một phần của L2. "k_i" không được định nghĩa trong hình hay chú thích.
2. **A:** chú giải có L1 (xanh lá) và L3 (hồng) nhưng không thấy đoạn nào mang màu này trong các cột. Người đọc không biết là bằng 0 hay quá nhỏ.
3. **B:** ký hiệu "π_f − π_d" ở trục x không được giải trong chú thích. Tên các hàng ("N1 (no MoH-neighbour overlap)", "Strict L4, same parameter", "Strict L4, same slot type and unit") là biệt ngữ của bài; chú thích chỉ nói lại mà không nói "chặt hơn nghĩa là gì".
4. **B:** màu xanh dương (đăng ký) và đen (thăm dò) có ý nghĩa khác nhau nhưng không có chú giải màu; chú thích chỉ ghi "(exploratory)" ở tiêu đề.
5. **B:** hàng "Strict L4, same parameter" có khoảng tin cậy chạm 0 nhưng hai hàng dưới thì không. Không có con số cụ thể bên cạnh để đối chiếu.
6. **B và C dùng hai đơn vị khác nhau cho cùng một đại lượng:** B vẽ Δ theo tỷ lệ (0,05–0,15), C vẽ theo "per 100 answers" (khoảng 5–20). Người đọc phải tự nhân 100 để thấy chấm xanh "Pooled open models" của C trùng với hàng "Registered L4" của B.
7. **C:** là tệp riêng (`fig2c_two_baselines`), không nằm chung trong `fig2_attribution.png`. Chú thích nói (A), (B), (C) như thể một hình. Cần chắc chắn khi dựng bản nộp rằng ba panel nằm chung một Figure 2.
8. **C:** chú giải "Decoy baseline (H1)" dùng ký hiệu lỗi/đầu mút của thanh sai số đè lên chấm nên khó đọc ở cỡ nhỏ.

## Figure 3 (thang ngữ cảnh A0 → A3)

**Hình này nói gì (2 câu).** Với mỗi mô hình và ngôn ngữ (lưới 2×3), các cột A0, A1, A2, A3 cho biết phần câu trả lời bị gán L4 (khớp nước ngoài, cam) và L5 (không rõ nguồn, vàng) trên các mẩu xung đột. Cả L4 lẫn tổng L4+L5 giảm mạnh từ A0/A1 xuống A3, nghĩa là đưa đúng đoạn văn Bộ Y tế vào câu hỏi làm giảm hẳn các câu trả lời sai.

**Chỗ khó hiểu.**

1. "A0–A3" (điều kiện nhắc) không được định nghĩa trong hình; chú thích chỉ ghi "from A0 to A3".
2. Chiều cao mỗi cột chỉ là L4+L5 (tối đa khoảng 0,75), không phải 100%. Người đọc có thể tưởng các cột là 100% và phần trống là "không có dữ liệu". Hình không nói phần còn lại (L1, L2, L6) là gì.
3. Chú giải có L3 (hồng) nhưng không có cột hồng nào.
4. Không có khoảng tin cậy hay số câu; hình không cho biết sự khác nhau giữa A0 và A1 (rất nhỏ) có đáng kể không.
5. Trục y chỉ đánh số tới 0,6, nhưng cột cao hơn thế (0,7+). Thang chung giữa các ô là tốt, nhưng không có vạch 0,8.

## Figure 4 (cận trên được chứng nhận theo mức bao phủ)

**Hình này nói gì (2 câu).** Với hai mô hình (Qwen3-8B, Sailor2-8B-Chat), đường liền là cận trên được chứng nhận của tỷ lệ trả lời sai trong số câu đã trả lời (non-MoH value) và đường đứt là rủi ro thực tế trong toàn bộ mẫu, tách theo nhóm "agree" (xanh) và "disagree" (cam) ở bốn mức bao phủ 0,25–1,0. Nhóm "disagree" có rủi ro cao hơn nhóm "agree" ở cả hai mô hình, nhưng cận chứng nhận của nhóm "agree" rất lỏng ở bao phủ thấp (đạt 1,0 ở Qwen3-8B tại 0,25).

**Chỗ khó hiểu.**

1. "certified U", "pool risk", "agree" và "disagree" chỉ có trong chú giải; chú thích không nói nhóm "agree/disagree" được định nghĩa thế nào (tín hiệu nào, giữa cái gì với cái gì).
2. **Chỉ có hai mô hình.** Mô hình thứ ba bị bỏ vì "layer could not be computed (see text)". Người đọc chỉ thấy hai ô và không biết thiếu gì nếu chỉ đọc hình.
3. Cận bằng 1,0 tại bao phủ 0,25 ở nhóm "agree" của Qwen3-8B là vô hiệu (không thông tin) nhưng được vẽ như một điểm dữ liệu bình thường.
4. Ở Qwen3-8B, nhóm "agree" thiếu điểm "pool risk" tại bao phủ 0,25 (đường đứt xanh bắt đầu từ 0,5). Hình không giải thích điểm thiếu.
5. Tại bao phủ 1,0, hai đường liền của Qwen3-8B chồng khít (≈ 0,22) nên chỉ thấy một chấm.
6. Trục x tăng dần từ 0,25 tới 1,0, trong khi "bao phủ thấp = chọn lọc hơn"; thứ tự đọc từ trái sang phải đi từ chọn lọc nhất tới không chọn lọc, dễ bị đọc ngược.

## Figure 5 (trôi phiên bản)

**Hình này nói gì (2 câu).** Trục x là số tháng giữa ngày ban hành hướng dẫn hiện hành và ngày chốt dữ liệu huấn luyện của mô hình, trục y là xác suất ước tính mô hình trả lời bằng giá trị Bộ Y tế đã bị thay. Chỉ Sailor2-8B-Chat có đường ước tính (xác suất cao khi hướng dẫn mới ban hành sau mốc huấn luyện, giảm gần 0 ở khoảng +17 tháng rồi tăng lại), hai mô hình còn lại "not estimable".

**Chỗ khó hiểu.**

1. Đường cong của Sailor2 uốn hai lần (lên, xuống, lên) trên rất ít điểm rời rạc, không có dải tin cậy, và phần hai đầu mút của đường (−19 và +29 tháng) dựa vào ít điểm; người đọc không thể phân biệt "mô hình" với "đường khớp quá mức".
2. Những chấm mờ ở y ≈ 1,0 và y ≈ 0 (có chấm nằm trên 1,0 và dưới 0, do xê dịch ngẫu nhiên) không được giải thích: mỗi chấm là gì (một mẩu, một văn bản, một nhóm)? Có bao nhiêu chấm?
3. Đường thẳng đứng đứt tại 0 không có chú giải.
4. Quy ước dấu của trục x nằm ở chú thích ("negative when issued after the cutoff"), nhưng nhãn trục ghi "from guideline issue to model cutoff", dễ gây hiểu ngược. Nên viết quy ước ngay trên trục.
5. Chú giải ghi "(not estimable)" cho hai mô hình nhưng vẫn vẽ chấm dữ liệu của chúng, nên người đọc không biết vì sao "không ước tính được".
6. Nhãn "(upper bound)" trên trục x được chú thích ở caption ("all three cutoffs are upper bounds") nhưng không giải nghĩa: chặn trên của cái gì và vì sao.

## Chỗ chung cho cả sáu hình

- Cùng một ký hiệu (L1–L6, A0–A3, H1, Δ, π) được dùng như đã biết trước. Nếu người đọc mở thẳng một hình, không hình nào tự đứng được; chỉ Figure 1A có sơ đồ, nhưng cũng không nêu nghĩa các nhãn.
- Màu: cam và xanh dương nhất quán giữa Figure 2 và 3 (cam = khớp nước ngoài, xanh dương = đúng), nhưng ở Figure 4 màu xanh dương/cam đổi nghĩa thành "agree/disagree". Người đọc đã quen quy ước ở Figure 2–3 dễ đọc nhầm Figure 4.
- Chữ nhỏ: chú giải và nhãn trục của Figure 2A–B, 3 và 4 khá nhỏ khi hình thu về khổ cột đơn của tạp chí (AI chưa thử thu nhỏ thực tế, nên chỗ này là ước lượng).

## Đối chiếu sáu hình và chú thích

- **18/12/2026.** Phạm vi gồm sáu tệp hình và chú thích hiện tại.
- **Hình 1A–B.** Ô Questions trộn số câu, số mẩu và số phương án. Cần làm rõ 180 câu bị loại được tính trước hay sau tổng 5.038. Ở B, chấm tại 0 dễ bị hiểu là tuổi tối thiểu do WHO quy định. Chú thích giải thích đây là cách mã hóa việc không đặt ngưỡng tuổi dưới. Hình và chú thích hiện tại đã bỏ mốc >12 tuổi trong bản cũ.
- **Hình 2A–B.** Vạch đen `k_i` nằm đè lên phần xanh L2 và ký hiệu trọng số chưa được giải nghĩa. Tiêu đề “exploratory” ở B bao trùm cả hàng “Registered L4”. Nhãn nhiều dòng như “same slot type and unit” khó quét khi thu hình.
- **Hình 2C.** Hình 2B dùng tỷ lệ, còn 2C dùng số trên 100 câu. Người đọc phải tự đổi 0,11 thành 11/100 để nối hai panel. Nên giải thích số khớp kỳ vọng của đường cơ sở nhiễu lân cận. Ở Sailor2, khoảng của mốc mồi cắt 0 nhưng khoảng của mốc nhiễu lân cận nằm trên 0.
- **Hình 3.** Trục chỉ ghi A0–A3, chưa cho biết mỗi điều kiện thay đổi gì. Chiều cao cột cộng L3–L5. Màu hồng L3 có trong chú giải nhưng không thấy rõ trên cột, nên khó phân biệt bằng 0 với quá nhỏ.
- **Hình 4.** Ở Qwen3, đường xanh liền có điểm ở bao phủ 0,25, còn đường xanh đứt bắt đầu từ 0,50. Chú thích chưa giải thích điểm thiếu. Hai điểm cận trên ở bao phủ 1,00 chồng nhau. Màu xanh và cam biểu thị nhóm đồng thuận và bất đồng, khác nghĩa màu ở Hình 2–3.
- **Hình 5.** Có chấm mờ nằm hơi ngoài 0–1. Cần giải thích mỗi chấm là một đơn vị gì và vì sao có dịch vị trí. Đường Sailor2 tăng ở đầu phải, nơi có ít điểm nhìn thấy, và hình không có dải bất định. Ghi quy ước dấu âm ngay trên trục sẽ giảm đọc nhầm chiều thời gian.

### Chỗ phải dừng lại khi đọc sáu hình

- **Hình 1A.** Phải dừng ở cụm “752 conflict atoms; H1 set 242 atoms in 191 conflict families”. Chưa rõ vì sao H1 lấy 242 trong 752 mẩu, rồi 242 mẩu được gom theo tiêu chí nào thành 191 nhóm. Ba con số đứng sát nhau nhưng biểu thị hai bước khác nhau.
- **Hình 2A–B.** Nhìn phần cam khoảng 20–30% ở A rồi sang chấm xanh khoảng 0,11 ở B, phải quay lại đọc chú thích để thấy B đổi sang chênh lệch với mồi và dùng tập H1. Hình chưa cho biết ngay tập câu trả lời ở hai panel có trùng nhau đến đâu.
- **Hình 2A và Hình 3.** Khi lần theo cùng một mô hình, phải đọc lại nhãn ngôn ngữ. Hình 2A đặt EN trước VI theo chiều ngang, còn Hình 3 đặt VI ở hàng trên và EN ở hàng dưới.
- **Hình 4.** Ở mốc bao phủ 1,00, khó biết 100% đang tính trên toàn bộ câu hỏi hay chỉ trên các câu đủ điều kiện trong từng nhóm. Chú thích giải thích mẫu số của rủi ro trên trục y. Trục x vẫn cần nói rõ mẫu số của độ bao phủ.
