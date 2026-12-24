# BÀN GIAO — trạng thái dự án và cách làm tiếp

Cập nhật gần nhất: 16/12/2026 — ĐỌC MỤC 24 (cuối tài liệu) TRƯỚC. Bản đầu: 2/10/2026 (+07). Phiên trước dừng theo yêu cầu người dùng ("đang có việc; lưu đầy đủ để phiên sau
triển khai tiếp"). Autopilot đang **tạm dừng** (`state/PAUSE`). Tài liệu này là điểm vào của phiên sau; số liệu đo
bằng mã lúc bàn giao, không ước lượng.

## Kho mã trên GitHub

Repo công khai: https://github.com/bminhnemhoi/HoiNghiFMC2026_PhanChauTrinhUni (nhánh `main`). README tiếng Anh + `README.vi.md`; CI (`.github/workflows/tests.yml`, Windows): ruff, `pytest -m "not raw_data"` (PDF gốc không phát hành lại), kiểm kho số liệu của abstract. Sau mỗi task: commit rồi `git push` (chỉ khi người dùng muốn cập nhật GitHub). Không đẩy `data/raw`, `data/runs`, `data/cache`, `.env` (đã trong .gitignore).

## 0. Phiên sau bắt đầu thế nào

1. Đọc `CLAUDE.md` và tài liệu này. `scripts/vs list` và `/status` để xem task.
2. Chỉ chạy tiếp khi người dùng bảo (ví dụ "bắt đầu triển khai tiếp") → `scripts/vs resume` (hoặc `/resume`).
3. Hỏi/nhắc người dùng hai cổng đang chờ (mục 2) trước khi làm việc dài.
4. Làm theo thứ tự ở mục 5. Hai workflow agent chạy tiếp theo mục 4 (không dùng `resumeFromRunId` — chỉ có hiệu
   lực trong phiên đã chạy).

## 1. Đã xong (có bằng chứng trong repo)

| Hạng mục | Kết quả | Ở đâu |
|---|---|---|
| Thí điểm (T1.x) | 65 mẩu chọn tay, 61 phân tích, Qwen3-8B cục bộ; bộ chấm 1.2.0 khóa; hội đồng M1 + sửa R1.1–R1.7 | `results/pilot/`, `results/numbers.json` (pilot.*), `review/M1/` |
| Abstract FMC 2026 | Bản đầy đủ theo mẫu hội nghị trong giới hạn 500 từ (VI 493 / EN 479 từ), bản dự phòng 250 từ; dựng từ chính file mẫu; ô web ≤ 500 ký tự; kiểm toán độc lập | `Nop_Final_PhanChauTrinh_HT2026/` (thư mục nộp duy nhất; dựng lại: `$PY scripts/build_fmc_package.py`), nguồn `manuscript/fmc/abstract_fmc.md` và `abstract_fmc_250.md`, `src/vnsoc/fmc.py` |
| Kho hướng dẫn (T2.1–T2.5) | 25 văn bản in_corpus (D28), chuỗi thay thế, OCR 9/10 | `data/interim/manifest.jsonl`, `review/supersession_check.md`, `results/tables/supersession.csv` |
| Đăng ký trước (bản nháp) | Đồng bộ 1.2.0/1.3.x, D1–D30 (D13–D30 mặc định chờ tác giả xác nhận), addendum 1 | `prereg/osf_preregistration.md`, `prereg/addenda/`, `review/prereg/response.md` |
| Bộ đọc/chấm 1.3.1 | 418 INN, 970 bí danh, 412 cách viết đơn vị; CHƯA đóng băng (cần R1.2b) | `configs/grading.yaml`, `src/vnsoc/grade.py`, `src/vnsoc/normalize_vi.py` |
| Mô hình cục bộ | Máy chủ Ollama riêng cổng 11435, `D:\ollama\models`: qwen3:8b (500a1f06…), llama3.1:8b, sailor2:8b, Vistral-7B Q4_0, bge-m3 | `scripts/ollama_d.ps1`, `configs/models.yaml`, DECISIONS 27/9 18:10 |
| R | R 4.6.1 + lme4, glmmTMB, sandwich, boot, jsonlite, arrow (T6.0) | `analysis_R/setup.R` |
| Bản thảo | Khung JMIR/TRIPOD-LLM ~11.600 từ: Methods + Limitations viết xong; Results/Discussion chờ số nghiên cứu chính | `manuscript/main.md`, `manuscript/TODO_manuscript.md`, `manuscript/references.yaml` (100 mục: 86 ok, 14 cần người kiểm) |

## 2. Việc CHỈ người dùng làm (cổng đang chờ)

- **HG1.9 — nộp abstract FMC, hạn hết 30/9/2026.** Hướng dẫn: `Nop_Final_PhanChauTrinh_HT2026/00_HUONG_DAN_NOP.pdf`.
  Khi người dùng gõ `XONG HG1.9 …`: ghi bằng chứng vào `state/gates/`, `scripts/vs human-done HG1.9 --note "…"`.
  Thư mục cũ `NOP_FMC/` là bản lỗi thời — hook chặn Claude xóa; người dùng tự xóa nếu muốn.
- **HG2.9 — nộp đăng ký trước trên OSF, hạn 7/10/2026.** Trước đó người dùng nên xác nhận (hoặc để mặc định) D13–D30
  trong `review/prereg/response.md`. Sau khi nộp: T2.11 lưu bản bất biến + mã băm.
- Không có bác sĩ thật (HG3.9 chưa có) và người dùng không muốn gửi gói kiểm cho đồng tác giả → mọi kiểm tra là kiểm
  toán AI; bài báo ghi rõ là hạn chế. Không bao giờ viết "bác sĩ đã duyệt".

## 3. Đang dở — số đo lúc bàn giao

### 3.1 Trích mẩu nghiên cứu chính (T3.1–T3.2)
- `data/interim/atoms_parts/`: **10.903 mẩu** thô (chưa gộp, chưa kiểm toán) trên 16/25 văn bản; **45/62 phần trang xong**
  (có file mẩu + `_coverage.md` đủ tới trang cuối).
- Xong trọn: 3610/2015, 162/2024, 2388/2024, 3312/2024, 5968/2021, 2131/2026, 2760/2023, và 4 văn bản trích thử đã
  làm lại theo giao thức 1.1 (2892/2022, 1857/2022, 1019/2025, 1840/2025).
- Dở: 2147/2026 (thiếu tr. 32–62), 5642/2015 (thiếu tr. 59–86), 5481/2020 (thiếu tr. 27–77).
- Chưa trích: 5904/2019, 1740/2026, 1154/2024, 2855/2024, 1470/2024, 678/2025, 292/2024, 3377/2023, TT51/2017, 3192/2010, 6101/2019.
- **Chưa văn bản nào được kiểm toán độc lập** (mọi agent kiểm toán của lượt trước hỏng vì hết giới hạn phiên tài khoản).
- Tỉ lệ tìm lại mẩu thí điểm (tiêu chí ≥ 90%): **30/61 = 49,2%** — cả 31 mẩu thiếu nằm trên trang CHƯA trích
  (1740/2026 ×10, 3377/2023 ×8, TT51/2017 ×7, 5904/2019 ×2, 3192/2010, 5642 tr.63/84, 5481 tr.34); trên trang đã trích: 30/30.
  Đo lại bằng `$PY -m vnsoc.extract.atomize refind` (ghi `review/extraction_audit/pilot_refind.json`).
- Số mẩu nhiều hơn dự kiến (2.000–3.500) → chạy mô hình theo quy tắc lấy mẫu D30 (prereg §2.5).

### 3.2 Kho giá trị nước ngoài (T2.6, trạng thái in_progress)
- `data/interim/foreign_parts/`: 10/12 nhóm, **1.464 bản ghi**; sổ nguồn `data/interim/foreign_sources/` (chỉ URL, phiên
  bản, sha256, vị trí — không đoạn văn).
- Thiếu 2 nhóm: **ckd** (2388/2024) và **acute_infect_tox** (TT51/2017, 5642/2015, 3610/2015).
- Chưa nhóm nào được kiểm độc lập. `foreign_values.jsonl` (1.347 giữ / 117 loại) gộp lúc 12:55 — gộp lại sau khi đủ nhóm:
  `$PY -m vnsoc.match.foreign_store`.

## 4. Chạy tiếp hai workflow agent (đã lưu trong repo)

```bash
$PY scripts/workflows/resume_args.py      # tính việc còn lại từ đĩa -> logs/wf/extract_args.json, logs/wf/foreign_args.json
```
- Trích mẩu: Workflow với `scriptPath: scripts/workflows/main_atom_extraction.js` (chép sang scratchpad nếu công cụ báo
  không đọc được đường dẫn) và `args` = NỘI DUNG JSON của `logs/wf/extract_args.json` (mảng thật, không phải đường dẫn).
  Mỗi văn bản: trích các phần `todo` → kiểm toán độc lập (mẫu 40 mẩu, hạt giống 20260927, độ phủ trên trang ngẫu nhiên)
  → sửa nếu `needs_repair`. Kết quả kiểm toán: `review/extraction_audit/<doc>.md|.json`.
- Kho nước ngoài: `scriptPath: scripts/workflows/foreign_store.js`, `args` = nội dung `logs/wf/foreign_args.json`
  (nhóm đã thu thập chỉ qua bước kiểm; kết quả `review/foreign_audit/<nhóm>.md|.json`).
- **Giới hạn phiên tài khoản** đã làm hỏng 42/87 agent lượt trước: chạy theo lô nhỏ (ví dụ 6–8 văn bản mỗi lần), chạy lại
  `resume_args.py` giữa các lô; văn bản lớn (≥ 100 trang) trước.
- Sau mỗi lô: `$PY -m vnsoc.extract.atoms_merge` (gộp + kiểm bằng mã → `data/interim/atoms.jsonl`, `atoms_rejects.jsonl`,
  `review/atoms/audit_sheet.csv`), `refind`, commit.
- Các script workflow đã chạy xong (hiệu chỉnh trích mẩu, viết abstract FMC) lưu ở `scripts/workflows/archive/` để tái lập.

## 5. Thứ tự việc tiếp theo (theo kế hoạch `docs/02_KE_HOACH_TRIEN_KHAI.md`)

1. Trích nốt 17 phần + kiểm toán/sửa 25 văn bản (mục 4) → gộp → refind ≥ 90% → đóng T3.1/T3.2 bằng `scripts/vs done`.
2. Kho nước ngoài: thu thập ckd + acute_infect_tox, kiểm 12 nhóm, gộp → `scripts/vs done T2.6`.
3. T3.3 ghép: `$PY -m vnsoc.match.candidates` (ứng viên bằng mã, `configs/foreign_groups.yaml`) → agent counterpart-matcher
   xác nhận từng cặp; giá trị bản cũ theo chuỗi thay thế; mồi theo quy tắc; conflict_status.
4. Kiểm toán AI mẩu xung đột (thay HG3.5–HG3.7 theo quyết định người dùng; cần `scripts/vs waive` với xác nhận của
   chính người dùng — không tự tạo xác nhận) → T3.10–T3.12 đóng băng mẩu v1 (`/freeze atoms`).
5. T2.7 đóng băng kho hướng dẫn ngày **15/10/2026**.
6. R1.2b: kiểm bộ chấm 1.3.x trên tập giữ riêng (ngưỡng `gv_*` trong `configs/project.yaml`) rồi đóng băng bộ chấm.
7. T4.1 bộ câu hỏi (lấy mẫu D30) → T4.3 đóng băng câu hỏi + quy tắc chấm + addendum → hội đồng M2 (T4.6–T4.7).
8. P5 chạy 4 mô hình cục bộ (không API trả phí, không Kaggle — HG0.3/HG2.3/HG5.0) → P6 chấm + GLMM trong R → P7 bản thảo.
9. Mốc: slide + trình bày FMC 12/12/2026 (nếu được nhận); nộp tạp chí 11–24/1/2027.

## 6. Ghi nhớ quan trọng

- Máy chủ Ollama của đề tài: chạy `powershell -File scripts/ollama_d.ps1` trước mọi lần chạy mô hình (cổng 11435;
  `vnsoc.run.ollama_local` dùng `VNSOC_OLLAMA_URL`). Không đụng Ollama mặc định (cổng 11434, ổ C). Ổ D còn ~11 GB.
- Windows: `PYTHONUTF8=1`; giữ kiểu xuống dòng khi vá file (nhiều file LF, `docs/DECISIONS.md` CRLF); heredoc Bash làm hỏng
  dấu `\` → vá bằng script Python; hook chặn lệnh nhắc `state/.human_ack` và lệnh xóa trong state/dữ liệu.
- `results/numbers.json` chỉ ghi qua `vnsoc.numbers.put()` từ mã phân tích; văn bản dùng `{{khóa}}`; `make verify` trước khi
  báo xong bản thảo (hiện `main.md` còn thiếu khóa nghiên cứu chính — dự kiến).
- Ghi cho bài báo (từ kiểm toán abstract, `manuscript/TODO_manuscript.md` §6): mồi P-tbhiv-05 không hợp lệ (tập H1 còn 14
  mồi); mẫu số nhóm lệch phiên bản gồm ≥ 5 mẩu có giá trị cũ = mới; nêu cả kết quả trắc nghiệm và cấu hình mô hình.
- Văn bản dại 1622/2014 không lấy được từ nguồn chính thức (lỗi TLS; không tắt kiểm TLS) → kho không có họ bệnh dại.
- Ngân sách API: 0 USD đã dùng (không dùng API trả phí theo quyết định người dùng).

## 7. Cập nhật phiên 1–2/10/2026

**Chạy agent khi không dùng công cụ Workflow** (chế độ ultracode tắt): `node scripts/workflows/render_prompts.cjs`
dựng đúng prompt của workflow thành file `logs/wf/prompts/<nhãn>.md` (ext__/audit__/collect__/verify__); gọi subagent
(atom-extractor / integrity-auditor / counterpart-matcher) với lời gọi ngắn "thực hiện đúng nhiệm vụ trong file …".
Hướng dẫn chuẩn cho hai loại agent mới: `scripts/workflows/prompts/superseded_review.md`, `foreign_pair_review.md`.

**Giới hạn tuần của Opus** (1/10, 'resets 5am'): agent Opus dừng giữa chừng, agent Sonnet vẫn chạy. D32: kiểm toán,
kiểm kho nước ngoài, xét bản cũ và xét cặp chạy bằng Sonnet (`model: sonnet`); trích mẩu và sửa theo kiểm toán chờ Opus.

**Số đo mới**
- Trích mẩu: thêm 1740/2026 (91 + 282), 5904/2019 (359 + 171), TT51/2017 (154) — 0 mẩu bị loại. Còn 12 phần trang:
  2147/2026 tr.32–62, 5642/2015 tr.59–86, 5481/2020 tr.27–77 (2 phần), 1154/2024, 2855/2024, 1470/2024, 678/2025,
  292/2024, 3377/2023, 3192/2010, 6101/2019 (`$PY scripts/workflows/resume_args.py`).
- Kho nước ngoài 12/12 nhóm: 2.083 bản ghi hợp lệ (thêm ckd 413, acute_infect_tox 202, 121 bản ghi nhập từ thí điểm
  — `vnsoc.match.pilot_import`); 12 nhóm CHƯA kiểm độc lập (prompt verify__*).
- Kiểm toán trích: lô Sonnet 6 văn bản (3610, 162, 2388, 5968, 2131, 2760) — xem `review/extraction_audit/`.

**Công cụ mới (đều có test)**
- `vnsoc.match.superseded`: định vị giá trị bản cũ bằng mã (unchanged/absent/changed/not_found; sửa nhầm lẫn OCR khi
  phân loại; quy tắc 'giá trị ở gần' ngưỡng 80). Lô chạy thử 2760 (agent): 60 mẩu → 50 same, 3 different, 7 absent.
- `vnsoc.match.candidates` (K = 8, ngưỡng 0,25, cùng thuốc khi cả hai nêu thuốc) → `vnsoc.match.review`
  (`batches foreign --docs …` gom theo mẩu; `batches superseded --status changed --tag r2`; `check <file>`; `attach`).
- `vnsoc.match.sensitivity`: độ nhạy trên cặp đối chiếu của thí điểm (bước ứng viên 34/67).
- `vnsoc.match.runset`: tập chạy D30. `vnsoc.run.rag` + `vnsoc.analysis.retrieval_eval`: chỉ mục A2 (2.873 đoạn,
  ≤ 500 token; recall@5 thử 85,0%; văn bản đoạn KHÔNG commit). `vnsoc.run.benchmark`: tốc độ laptop theo điều kiện.
- `analysis_R/glmm_descriptive.R` + `vnsoc.analysis.glmm_prep`: GLMM mô tả đúng §5.1.8 (chạy thử trên thí điểm).
- Bộ chấm 1.3.2: liều/ngày chia N lần; khoảng mở đầu bằng số dạng năm; mIU/mL = IU/L; viên nang; 'ngày N viên'.
  Danh sách lỗi bộ đọc: `review/extraction_calibration/reader_issues_main.md`.
- Bản đăng ký: §3.1 mục 3 mô tả quy trình ghép (D31); ảnh chụp băm 35 file, khớp (`scripts/prereg_snapshot.py --check`).

**Thứ tự tiếp** (sau khi kiểm toán xong từng văn bản): sửa theo kiểm toán (Opus) → xét bản cũ (lô `superseded`,
Sonnet) → xét cặp nước ngoài (lô `foreign`, Sonnet) → `vnsoc.match.review attach` → conflict_status, DR2 (≥ 400 xung
đột, ≥ 25 nhóm) → mồi + độ hợp lý mồi → đóng băng kho 15/10, mẩu v1 → R1.2b → bộ câu hỏi → tập chạy D30 + dự báo giờ.

## 8. Cập nhật 2/10/2026 (rạng sáng, đến 01:40)

**Trạng thái tổng** luôn xem bằng `$PY scripts/pipeline_status.py` → `review/pipeline_status.md`.

**Ghép nước ngoài — ứng viên (D34, D35; prereg §3.1 mục 3 đã sửa):** trong các bản ghi qua bộ lọc cứng và trùng từ
≥ 0,25: hợp 6 bản ghi trùng từ cao nhất + 6 bản ghi cosine bge-m3 cao nhất (`vnsoc.match.semantic`, bộ đệm
`data/cache/match_embeddings.npz`), bỏ cặp yếu cả hai mặt (trùng từ < 0,4 và cosine < 0,6); thêm nhóm phụ theo bệnh của
từng mẩu (`configs/foreign_groups.yaml` `disease_keywords`, chọn riêng từng nhóm). 23.803 cặp / 5.187 mẩu; độ nhạy
thí điểm 75/76 giá trị với tới được (`vnsoc.match.sensitivity`: 35 khác kiểu, 13 kho thiếu). Tìm lại mẩu thí điểm
48/61 (thiếu gần hết ở văn bản chưa trích xong).

**Xét cặp nước ngoài (Sonnet, prompt `scripts/workflows/prompts/foreign_pair_review.md` + dòng `LÔ:`):**
lô thử `foreign__r1_copd__01` xong (196 cặp: 28 match, 7 partial; 233 nghìn token, 14 phút). Lô đã dựng:
r2 = 99 lô / 18.731 cặp (10 văn bản), r3 = 21 lô / 3.246 cặp (4 văn bản kiểm sau + nhóm phụ D35). Bộ sinh lô bỏ
qua cặp đã xét hoặc đã nằm trong tệp lô bất kỳ (`batched_pairs`) → vòng sau dùng nhãn mới (r4…). Đã gọi: r2
dengue_hfmd 01–02, hiv_pmtct 01, tb 01. Thử lọc bằng Haiku: vô ích (`review/matching/haiku_screen_test.md`).
Gắn thử (attach) trên lô thử: 59 mẩu → 27 concordant, 3 conflict → DR2 (≥ 400 xung đột) cần theo dõi sát.

**Xét bản cũ (Sonnet, `superseded_review.md`):** r2 có 11 lô × 60 (611 mẩu changed); xong 001 (43/5/12), 003 (45/1/14);
đang chạy 002, 004, 005, 006, 007. Mẫu not_found: n = 150 (đăng ký), rút SAU khi trích xong mọi văn bản.

**Kiểm toán trích (Sonnet) — xong 14/14 văn bản đã trích đủ:** không cần sửa: 3610/2015, 1857/2022, 1840/2025;
cần sửa (Opus, lúc 5:00): 5968, 2131, 162, 2388, 2760, 5904, TT51, 1740, 3312, 2892, 1019 — prompt sẵn ở
`logs/wf/prompts/repair__<văn bản>.md` (đã kèm quyết định người điều phối cho TT51 S3 và 1740 HBeAg, DECISIONS 01:27).
Agent integrity-auditor KHÔNG có công cụ Write: phải dặn ghi báo cáo bằng Bash, nếu không người điều phối ghi lại.

**Kiểm kho nước ngoài (Sonnet):** ckd KHÔNG ĐẠT (96/413 bản ghi thuộc ấn bản đã bị thay; F-ckd-228 sai ấn bản;
thiếu NICE NG203 — bị chặn, cần người dùng lấy tay); acute_infect_tox ĐẠT (25/25; thiếu nguồn US/EU vài bệnh);
đang chạy dengue_hfmd, tb; còn 8 nhóm. Sau kiểm: cập nhật kho (thêm bản ghi ấn bản hiện hành, giữ record_id cũ để
quyết định ghép còn hiệu lực; bản ghi mới → vòng xét cặp sau).

**Opus (sau 5:00):** 12 phần trích còn lại (`logs/wf/prompts/ext__*.md`, danh sách trong §7) + 11 lô sửa ở trên.
Sau mỗi lô sửa: `atoms_merge --only` 0 loại → chạy lại candidates/superseded → vòng xét mới cho cặp mới.

**Cập nhật 02:10 — máy trạng thái và việc đang chạy.** T2.6 xong (kho 2.200 bản ghi, loại 0), T3.1 xong
(`configs/prompts_extract.yaml`), T2.6b mới (cập nhật kho theo kiểm độc lập + thu thập có mục tiêu D37; chặn T3.3),
T3.2 đang làm. Đóng T3.2 khi trích xong mọi phần: `$PY -m vnsoc.extract.atoms_merge --out data/interim/atoms_raw.jsonl`
rồi `scripts/vs done T3.2` (lệnh kiểm đọc atoms_raw.jsonl). Đang chạy (02:10): trích Opus 3377/2023, 678/2025,
2855/2024, 292/2024, 2147/2026 tr.32–62, 5642/2015 tr.59–86, 5481/2020 tr.27–52 và 53–77; còn 1154/2024, 1470/2024,
3192/2010, 6101/2019. Cập nhật kho ckd (Opus); thu thập có mục tiêu hiv_pmtct, acute_infect_tox (Sonnet,
`logs/wf/collect/<nhóm>_targets.md`). Hàng đợi lô xét: `$PY scripts/workflows/review_queue.py`.
Sửa quy trình 2/10: chỉ mục bộ đệm nguồn ghi có khóa + `sources repair-index`; ghép chỉ dùng bản ghi đã qua kiểm kho;
D36 (văn bản sửa một phần là bản liền trước); ghi `population_match` cho cặp partial; lô bản cũ/cặp không trùng lô
đang chạy. DR2: gắn thử ≈ 4% mẩu xung đột → theo dõi; dự phòng DR2 theo thứ tự đăng ký: 2989/2026, 1768/2026,
493/2026, 3510/2025, 2323/2025 (670 tr.), 3651/2024, … (`$PY -m vnsoc.extract.corpus_priority results/tables/corpus_triage.csv`).

**Cập nhật 04:53 2/10 — sau giới hạn phiên.** Trích XONG 25/25 văn bản (T3.2 đóng): 15.486 mẩu
(`$PY -m vnsoc.extract.atoms_merge --out data/interim/atoms_raw.jsonl`, 35 MB, không commit). Kiểm toán: 15/25 xong;
10 đang chạy lại (292, 1154, 3377, 2147, 5642, 3192, 6101, 2855, 1470, 5481). Sửa theo kiểm toán (Opus): 5904, 162, 2388,
2760 đang chạy; còn 2131, 5968, TT51, 1740, 3312, 2892, 1019, 678 + các văn bản mới sau kiểm toán (prompt:
`node scripts/workflows/render_prompts.cjs repair <văn bản> review/extraction_audit/<tệp>.json`). Kho nước ngoài 2.538 bản
ghi (ckd, tb cập nhật; acute, hiv thu thập có mục tiêu); còn kiểm độc lập: hiv_pmtct (chạy lại), malaria_whitmore,
hepatitis, copd, diabetes_obesity, hypertension, cardio_stroke. Ứng viên toàn kho 33.229 cặp; hàng đợi
`$PY scripts/workflows/review_queue.py` (r2/r3/r5 cặp; r4 + nf bản cũ). Đề xuất cặp bỏ sót: `data/interim/match_suggest/`
(vào vòng sau). DR2: gắn thử 6,7% xung đột trên 612 mẩu đã xét.

**Cập nhật 06:50 2/10 — bộ chấm 1.3.3 (D39) và sửa theo kiểm toán.** Bộ chấm 1.3.3: tháng/năm ↔ ngày/tuần quy đổi theo
KHOẢNG (1 tháng = 28–31 ngày; `normalize_vi.convert_range`, không tạo xung đột giả), 'N tuần M ngày' = N + M/7 tuần,
'gấp đôi'/'2-fold' = 2 times, U+F0A7 → '▪'; toàn bộ test xanh, atoms_merge toàn kho loại 0, thí điểm không đổi (vẫn chấm
1.2.0). Sửa theo kiểm toán XONG 17/19 văn bản cần sửa (thêm 2892, 1019, 1154 — 6 mẩu tuần+ngày khôi phục, 678, 292, 3192);
đang chạy 5642, 5481, 2147, 6101 và trích bổ sung 3192 tr.6/11 (OCR văn bản thứ 10, DECISIONS 06:43) + Bảng 3. Kiểm kho:
hiv_pmtct KHÔNG ĐẠT → đang cập nhật (Opus); đang kiểm malaria_whitmore, hepatitis, copd, diabetes_obesity, hypertension,
cardio_stroke. Xét cặp r2: 62/184 lô xong (hàng đợi `$PY scripts/workflows/review_queue.py`). VIỆC KẾ TIẾP khi các lô sửa
xong: (1) `$PY -m vnsoc.match.candidates` (D39 thêm cặp đơn vị lịch; embeddings có bộ đệm) và `$PY -m vnsoc.match.superseded`;
(2) `$PY -m vnsoc.match.review batches --tag r6 ...` (gồm match_suggest và cặp bị vô hiệu hóa); (3) kiểm mẩu đã đổi quần thể
có quyết định cũ: `scratchpad changed_decided.py` (logic: so atoms_parts với HEAD trước khi commit lô sửa) → `review invalidate`;
(4) xét hết hàng đợi → attach → đếm DR2 trước 15/10. Prereg: gói băm đổi do 1.3.3 — chạy lại
`$PY scripts/prereg_snapshot.py --pdf` NGAY TRƯỚC khi người dùng nộp HG2.9 (hạn 7/10).

## 9. Cập nhật 2/10/2026 chiều (13:40)

**Cổng người dùng thêm:** HG2.6c — quyết định pháp lý về giá trị ESC/ESH (A/B/C; thư nháp `state/gates/HG2.6c_email_draft.md`;
khuyến nghị B). Chưa có quyết định thì không thêm bản ghi ESC mới. HG1.9 (FMC, hạn 30/9 đã qua) và HG2.9 (OSF, hạn 7/10) vẫn chờ.

**Số đo (attach tạm 13:12, `vnsoc.match.review attach` + `vnsoc.match.summary`):** 15.673 mẩu; xung đột 363 (đủ điều kiện
xác nhận 333), 261 nhóm; concordant 1.287; DR2 (≥ 400) CHƯA ĐẠT. Hàng đợi xét cặp: 213 lô, xong ~135
(`$PY scripts/workflows/review_queue.py`). Kho nước ngoài: cardio_stroke cập nhật xong (166 bản ghi); diabetes_obesity
đang xong (321 bản ghi; báo cáo `review/foreign_audit/diabetes_obesity_update.md`).

**Quyết định mới:** D42 (DECISIONS): quy ước `version_date`; `first_version_date` dùng trong phân tích 'biết được'
(`atom_flags.value_date_end`, §4.3 — đã làm trước đóng băng mẩu); SIGN 147 cho suy tim EU_UK; ACEP 2024 cho đột quỵ US;
vòng thu thập có đích thứ hai (`collect_targets.py --unmatched`, thứ tự slot theo tỷ lệ xung đột); cặp có đích vào lô xét
(`review.targeted_pairs`, đọc atom_id trong note). D43 (sắp ghi): nhãn thuốc EMA SmPC/EPAR, DailyMed cũng KHÔNG phải giá trị
đối chiếu (như nhãn FDA, D41(1)) — script sẵn `scratchpad/patch_labels.py` (cổng kho + chuyển bản ghi sang
`data/interim/foreign_excluded/<nhóm>_drug_labels.jsonl`); chạy khi không agent nào ghi kho diabetes/acute.

**Đang chạy (13:40):** thu thập có đích vòng 2 (Opus): STI nhóm hiv (`logs/wf/collect/hiv_pmtct_targets_sti.md`),
acute, dengue, cardio, ckd, hypertension (`<nhóm>_targets_u.md`; báo cáo `<nhóm>_targeted_u.md`); đề xuất mồi 54 mẩu
xung đột thuốc/phân loại/lịch (`logs/wf/decoys/decoy__01|02.jsonl` → `data/interim/decoy_proposals/`); xét cặp r2 dengue 15,
tb 15–16, hypertension 04 + r6 copd 01, r5 hepatitis 03, resp 03, malaria 03, tb 03.

**Việc kế tiếp theo thứ tự:**
1. Khi agent thu thập/cập nhật xong: áp D43 (`patch_labels.py`), sửa mã hóa phương án trong phác đồ (hiv F-001/002/003/012/089,
   pilot F-tbhiv-05, F-hypertension-122, F-dengue-123: mỗi phác đồ cụ thể một mục, xem `review/foreign_audit/hiv_pmtct_followup.md`
   mục 6); `$PY -m vnsoc.match.foreign_store` (0 loại) → `scripts/vs done T2.6b`.
2. `$PY -m vnsoc.match.candidates` → `$PY -m vnsoc.match.review batches foreign --pairs 200 --tag r7` (gồm match_suggest
   và cặp có đích) → xét cặp r7 song song với phần còn lại của r2/r5/r6.
3. Thu thập có đích vòng 2 cho các nhóm còn lại (resp_infection, copd, tb, hepatitis, malaria, diabetes, hiv tổng quát) bằng
   `collect_targets.py --unmatched --group <g> --max 100 --suffix _u`.
4. Attach + summary → DR2; nếu vẫn < 400 trước đóng băng kho (15/10): thêm văn bản giàu xung đột theo thứ tự đăng ký
   (`results/tables/corpus_triage.csv`) — báo người dùng.
5. Mồi: `vnsoc.match.decoy_proposals status/batches` cho mẩu xung đột mới; T3.4 kiểm kép AI (`scripts/workflows/adjudication.py`,
   `review/adjudication_rubric.md`); mẫu QC (`$PY -m vnsoc.review_ui qc`) sau khi ghép xong.
6. Việc tiếp theo kho (đầu vào cho lần cập nhật sau): `review/foreign_audit/*_followup.md` (ckd, acute, hiv, tb, hypertension).
7. Prereg: ảnh chụp băm mới nhất 34b2f19; chạy lại `$PY scripts/prereg_snapshot.py --pdf` ngay trước khi người dùng nộp HG2.9.

## 10. TẠM DỪNG 2/10/2026 ~14:10 theo yêu cầu người dùng — cách làm tiếp hôm sau

- `state/PAUSE` đã đặt (`scripts/vs pause`); chỉ chạy tiếp khi người dùng bảo → `scripts/vs resume` (`/resume`).
- Mọi agent đã dừng. Mọi đầu ra đã kiểm bằng mã đều đã commit (commit cuối của phiên: xem `git log -1`); ngoài git chỉ
  còn `logs/` (bị .gitignore): danh sách đích `logs/wf/collect/*_targets_u.md`, `hiv_pmtct_targets_sti.md`, lô mồi
  `logs/wf/decoys/decoy__01|02.jsonl`, lô xét `logs/wf/review/`.
- **Số đo:** attach tạm 13:12 — 363 mẩu xung đột (333 đủ điều kiện), 261 nhóm, DR2 (≥ 400) chưa đạt. Xét cặp: 139/213 lô
  xong, còn 74 lô (12.900 cặp) — `$PY scripts/workflows/review_queue.py`. Task: 35/100 xong, 6 bỏ qua, T2.6b đang làm.
- **Bị ngắt, làm lại/làm tiếp (prompt giữ nguyên như §9 và lời gọi trong DECISIONS D42):**
  1. Thu thập có đích vòng 2 (Opus, `scripts/workflows/prompts/foreign_targeted_collect.md` + đầu vào `<nhóm>_targets_u.md`):
     acute_infect_tox (đã +44 bản ghi, chưa có báo cáo), ckd (+21, báo cáo dở `ckd_targeted_u.md`), hypertension (+45, báo
     cáo `hypertension_targeted_u.md`) → gọi lại với lời dặn "làm tiếp các câu hỏi chưa có trong báo cáo, không chép lại bản
     ghi đã thêm (note có atom_id)"; STI (`hiv_pmtct_targets_sti.md`), cardio_stroke, resp_infection, copd, tb → chưa có đầu
     ra, gọi lại từ đầu. Báo cáo hypertension ghi: `match_candidates.jsonl` (07:00) cũ hơn các lần cập nhật kho → cần vòng r7.
  2. Đề xuất mồi `decoy__01`, `decoy__02` (prompt `decoy_proposal.md`, Opus) — chưa có đầu ra, gọi lại.
  3. Lô xét cặp bị ngắt, chưa có đầu ra: r2 dengue 16, r2 tb 18, r5 diabetes 02, r5 hepatitis 04, r5 resp 04, r5 malaria
     04+05 → gọi lại (Sonnet, `foreign_pair_review.md`; dặn bỏ dòng của mẩu đã gỡ / bản ghi đã loại).
- **Thứ tự việc hôm sau:**
  a. Gọi lại các việc trên (≤ 16 agent; ưu tiên thu thập có đích và lô r2/r5).
  b. Agent acute xong → `$PY scripts/workflows/exclude_drug_labels.py acute_infect_tox` (3 bản ghi nhãn thuốc), nối
     `drug_label_source` vào `foreign_store.check_record` (D43 mục 2) + test.
  c. Agent STI xong → mã hóa lại phương án trong phác đồ (`review/foreign_audit/hiv_pmtct_followup.md` mục 6; cả
     F-hypertension-122, F-dengue_hfmd-123).
  d. Sửa cổng kiểm giá trị (D43 mục 4): đọc chữ pptx/docx, bỏ dấu `[[page N]]` trước khi tìm số, cờ PDF quét (có Tesseract:
     `vnsoc.extract.ocr`); đo trước khi sửa bằng `scratchpad/gate2_measure.py` (lần quét đầu: chỉ 9 bản ghi thí điểm bị ảnh
     hưởng — 1 PDF quét WPRO 2000, 2 tệp pptx).
  e. `$PY -m vnsoc.match.foreign_store` (0 loại) → `scripts/vs done T2.6b`.
  f. `$PY -m vnsoc.match.candidates` → `$PY -m vnsoc.match.review batches foreign --pairs 200 --tag r7` (gồm match_suggest
     và cặp có đích) → xét r7 cùng phần còn lại.
  g. attach + summary → DR2; nếu vẫn < 400 trước đóng băng kho 15/10: áp DR2 (thêm văn bản giàu xung đột theo
     `results/tables/corpus_triage.csv`) và báo người dùng.
  h. Mồi cho mẩu xung đột mới; T3.4 kiểm kép AI (`review/adjudication_rubric.md`, có mục 4b/4c); mẫu QC.
  i. Trước khi người dùng nộp HG2.9: `$PY scripts/prereg_snapshot.py --pdf`.

## 11. Phiên 8/10/2026 (từ 02:57)

- Bỏ tạm dừng theo yêu cầu người dùng. Xét cặp r2/r5/r6: XONG toàn bộ 213 lô (mọi lô kiểm `scripts/workflows/batch_pairs_match.py`: đầu
  ra phủ đúng cặp của lô). Thu thập có đích vòng 2 XONG: acute, ckd, hypertension, cardio, resp, copd, tb, STI (hiv), malaria;
  hepatitis đang chạy. Mồi: decoy__01 (22/27), decoy__02 (11/27) — 5 + 16 mẩu không có mồi hợp lệ (cần dấu "không có mồi").
- D44: cổng kiểm giá trị chặt hơn (pptx/docx, bỏ dấu số trang, PDF quét cần `sources ocr`, chống bot), thuốc được chứng minh
  bằng khóa hoặc bí danh; nhãn thuốc acute ra kho loại trừ; F-pilot-htn-04-1 (ESC, chỉ có hình EMF) ra kho loại trừ.
- D45 (quan trọng): (1) 3310/2019 dùng nhầm tệp có nội dung 5448/2014 → `data/interim/pdf_choice.json` trỏ bản quét chính thức,
  OCR 18 trang, xếp lại bản cũ của 1740/2026 (changed 12 → 72); 17 quyết định cũ vô hiệu; lô xét lại
  `logs/wf/review/superseded__d45_1740_2026__001|002.jsonl` + `superseded__d45nf_1740_2026__001.jsonl` (prompt
  `scripts/workflows/prompts/superseded_review.md`) — CHƯA giao agent. (2) Kho gộp `foreign_values.jsonl` phải dựng lại
  (`$PY -m vnsoc.match.foreign_store`) sau mỗi lần thêm bản ghi, TRƯỚC bước ứng viên — trước đó ~1.500 bản ghi mới chưa từng
  được ghép. (3) Phác đồ ghi đủ thuốc hai phía (`split_regimen_options.py`, `complete_atom_regimens.py`). (4) Từ điển +13 thuốc.
- Vòng r7: 70 lô (`logs/wf/review/foreign__r7_*`), đang xét (tb 02–04 chưa giao). Sau r7 + hepatitis: dựng lại kho gộp →
  ứng viên → r8 (bản ghi malaria +86, hepatitis) → attach + summary → DR2.
- HG2.9: hướng dẫn `state/gates/HG2.9_submit.md` + `scripts/prereg_finalize.py` (chờ người dùng quyết 17 mục D13–D30).

## 12. TẠM DỪNG 8/10/2026 ~10:30 theo yêu cầu người dùng — trạng thái và cách làm tiếp

**Lý do dừng phụ:** agent con chạm giới hạn sử dụng theo TUẦN của tài khoản ("weekly limit · resets 5am", GMT+7) lúc
~10:15 — 12 agent xét cặp r7 dừng giữa chừng; phần đã ghi được kiểm và commit (mọi lô commit đều phủ đúng cặp).

**Số đo (attach + summary lúc 10:25, tạm thời):** kho gộp 3.912 bản ghi (EU_UK 717, OTHER 694, US 872, WHO_global 1.600,
WHO_WPRO 29; loại 0). Mẩu: xung đột **934 (đủ điều kiện xác nhận 857), 625 nhóm — DR2 ĐẠT** (≥ 400, ≥ 25); concordant 2.565;
indistinguishable 12; không đối chiếu 12.162. Attach loại 44 cặp (không tương thích kiểu/đơn vị — gồm 9 dòng r7 agent
cố ý giữ match/partial: cardio 04, ckd 01/03, hypertension 03). Đây là số TẠM: còn 11 lô r7, vòng r8 và kiểm kép AI.
Task: T2.6b ĐÓNG (8/10). `results/tables/conflict_summary.csv` cập nhật.

**Việc còn lại theo thứ tự (phiên sau):**
1. Bật máy chủ Ollama của đề tài nếu cần ứng viên: `powershell -ExecutionPolicy Bypass -File scripts\ollama_d.ps1`.
2. Xét nốt 11 lô r7 (prompt `scripts/workflows/prompts/foreign_pair_review.md`, Sonnet, ≤ 4 lô/agent, thư mục tạm riêng):
   hiv_pmtct 04, 08, 15, 18; hypertension 06, 07; dengue_hfmd 04; tb 01–04. Kiểm: `review check` + `batch_pairs_match.py`.
3. Vòng r8: `$PY -m vnsoc.match.foreign_store` (đã dựng 10:25) → `$PY -m vnsoc.match.candidates` (~6 phút) →
   `$PY -m vnsoc.match.review batches foreign --pairs 200 --tag r8` (bản ghi malaria +86, hepatitis +101, match_suggest mới).
4. Xét lại bản cũ 1740/2026 với 3310/2019 đúng (D45): 3 lô `logs/wf/review/superseded__d45_1740_2026__001|002.jsonl`,
   `superseded__d45nf_1740_2026__001.jsonl` (prompt `scripts/workflows/prompts/superseded_review.md`).
5. attach + summary → số xung đột mới; mồi cho mẩu xung đột mới (`$PY -m vnsoc.match.decoy_proposals status|batches`,
   prompt `decoy_proposal.md`); thêm cơ chế "không có mồi" cho 21 mẩu không có mồi hợp lệ (decoy__01: 5, decoy__02: 16).
6. T3.4 kiểm kép AI toàn bộ mẩu xung đột (`review/adjudication_rubric.md` gồm 4b/4c; `scripts/workflows/adjudication.py`;
   prompt `conflict_adjudication.md`); mẫu QC (`$PY -m vnsoc.review_ui qc`) → T3.10 → đóng băng mẩu v1 (T3.12).
7. T2.7 đóng băng kho hướng dẫn: KHÔNG trước 15/10/2026 (`/freeze corpus`; DR2 đã đạt → không cần thêm văn bản).
8. Việc tiếp theo kho (không chặn): `review/foreign_audit/*_followup.md`, các mục "cần người kiểm" trong báo cáo
   `*_targeted_u.md` (ví dụ ACT không tên, giá trị suy luận, "vitamin K" không INN, cặp num↔bp/cat không so được).

**Người dùng (gấp):** HG2.9 OSF — hạn nội bộ 7/10 đã qua, phải trước đóng băng 15/10: `state/gates/HG2.9_submit.md` (17 mục
D13–D30 chờ quyết; khuyến nghị chấp nhận mặc định; Claude chạy `scripts/prereg_finalize.py` + `scripts/prereg_snapshot.py
--pdf` sau khi người dùng quyết). HG1.9 (FMC), HG2.6c (ESC A/B/C, khuyến nghị B).

**Cập nhật 8/10 tối:** HG1.9, HG2.6c (A), HG2.9 ĐÃ ĐÓNG. OSF: https://osf.io/jcwkd (DOI 10.17605/OSF.IO/JCWKD), bản bất
biến `prereg/submitted/` (T2.11 xong). Từ nay mọi thay đổi so với bản đăng ký → `prereg/addenda/` + DECISIONS. Không còn
việc chờ người dùng; phiên sau bắt đầu từ bước 1 của §12.

## 13. Phiên 14/10/2026 (từ 19:42) — trạng thái ~23:05

**Xong (đã commit):** T5.0 (D47), T3.3 (D48), T3.4, T3.8 bỏ qua (DR12). Kiểm kép AI 100% mẩu xung đột (thay HG3.5; giao
thức §3.1 A/B/R; lượt B đầu sai giao thức → chạy lại, D49): `review/adjudication/conflicts_final.csv` 683 pass / 359 fail.
Áp kết quả (D51): phủ quyết 448 cặp, gỡ 48 mẩu → **752 xung đột (699 đủ điều kiện), 524 nhóm, DR2 sau kiểm AI ĐẠT**;
mọi mẩu xung đột context_checked = pass. QC trích xuất 200 mẩu (D52): 188/200, CP 0,8975–0,9686 → **DR1 xảy ra** (lần
sửa 1 theo DR1 đang làm, mẫu QC 2 seed 20261004 sau bổ sung ngữ cảnh). QC ghép 100 cặp: 90/100 (CP 0,824–0,951).
valid_from 162/2024 = cận trên (D50). Ollama 0.35.1 (D47).

**Đang chạy (23:00):** bổ sung ngữ cảnh A/B (`scripts/workflows/prompts/context_enrichment.md`, lô `logs/wf/context/ctx__02–19`;
ctx__01 xong) → `review/context/A|B/`.

**Làm tiếp, theo thứ tự:**
1. `$PY scripts/workflows/context_batches.py merge` → `data/interim/context_parts/merged.jsonl` + lô trọng tài
   `referee_ctx__NN` (moh_scope/acuity bất đồng) → trọng tài → merge lại đến khi 752/752.
2. `$PY -m vnsoc.match.review attach` (áp ngữ cảnh trước luật mồi) → `$PY -m vnsoc.match.summary`.
3. `$PY -m vnsoc.match.decoy_regen run` (mồi không hợp lý → sinh lại, D53) → attach → summary.
4. Chấm lại mồi chưa có điểm (mồi tạo lại + mồi đổi sau phủ quyết/giá trị lân cận) theo A/B/R → `review/adjudication/
   decoy_ratings.jsonl` {atom_id, decoy, plausible, reason} → summary; lần 2 không hợp lý → decoy_regen run (→ không có mồi).
5. Sửa bằng mã trường text lệch dấu so sánh (D52 b); mẫu QC 2 (seed 20261004) → `qc_audit.py` A/B/R → DR1 lần 2 nếu cần
   (tác giả quyết).
6. `atom_flags.freeze_problems` = 0 → cổng HG3.5/3.6/3.7/3.9 (một dòng xác nhận của người dùng) → T3.10–T3.12.
7. T2.7 đóng băng kho hướng dẫn (từ 15/10). Addendum đóng băng: D47–D53, tệp băm đã sửa (schemas, review, sensitivity).

## 14. TẠM DỪNG 15/10/2026 00:30 theo yêu cầu người dùng — điểm vào của phiên sau

**Tiến độ so với kế hoạch** (`docs/02_KE_HOACH_TRIEN_KHAI.md` §2): P2 xong đúng hạn (OSF 8/10 — trễ 1 ngày so với mốc nội
bộ 7/10; kho đóng băng 15/10). P3 (kế hoạch 10/10–6/11) đã làm xong phần lớn sớm hơn lịch: kiểm 100% mẩu xung đột (kế
hoạch 18/10–1/11, nay do AI) đã xong và áp vào dữ liệu. Còn ~1–2 ngày việc trước đóng băng mẩu (T3.12). P4 (6–13/11), P5
chạy mô hình trên laptop (12/11–2/12), FMC 12/12, nộp tạp chí 11–24/1/2027 — chưa tới.

**Số đo lúc dừng (đã commit):** 25 văn bản trong kho đóng băng v1 (`data/frozen/manifest_v1.jsonl`, T2.7); 15.625 mẩu;
**752 mẩu xung đột (699 đủ điều kiện xác nhận), 524 nhóm — DR2 ĐẠT sau kiểm AI**; 448 cặp bị phủ quyết, 48 mẩu bị gỡ (D51);
ngữ cảnh đủ 752/752 (544 có giá trị lân cận; acuity high 75; moh_scope đủ); mồi: 237 hợp lý (điểm cũ), 251 chờ chấm lại,
263 mẩu không có mồi. QC trích xuất mẫu 1: 188/200, CP 0,8975 → DR1 xảy ra (D52); QC ghép 90/100.

**Việc dở (đúng thứ tự):**
1. Chấm lại 251 mồi (D53): A xong 7/7 lô; **B còn lô decoy__04, 06, 07** (lô 01, 02, 03, 05 xong; B_nonprotocol_decoy/ không
   dùng). Prompt `scripts/workflows/prompts/decoy_rerate.md`; B BẮT BUỘC mở trang trước (`qc_audit.py blind` → `verify_span
   --page` → `qc_audit.py full`). Rồi `$PY scripts/workflows/qc_audit.py agreement decoy` → trọng tài lô `referee_decoy__NN`
   (Opus, vai R) → `final decoy` → `decoy-ratings decoy` (→ review/adjudication/decoy_ratings.jsonl) → `$PY -m vnsoc.match.summary`
   → `$PY -m vnsoc.match.decoy_regen run` (mồi bị chấm không hợp lý lần 2 → không có mồi) → attach → summary.
2. QC trích xuất mẫu 2 (DR1 lần sửa 1, seed 20261004, `review/qc/extraction_sample_2.csv`, lô `logs/wf/qc/extraction2__01–05`):
   A và B CHƯA bắt đầu. Prompt `qc_audit.md` (cùng 4 ô; số chính theo cách đọc CHẶT như mẫu 1). `agreement extraction2` →
   trọng tài → `final extraction2`. Cận dưới CP vẫn < 0,90 → DR1 lần 2: TÁC GIẢ quyết (giữ slot đạt ngưỡng, nêu hạn chế).
   Hai việc 1–2 độc lập, chạy song song được (một workflow: 3 agent B mồi + 4 agent QC2).
3. `$PY -m vnsoc.match.atom_flags check data/interim/atoms_matched.jsonl` (qua `freeze_problems`) = 0 vấn đề.
4. Cổng người dùng HG3.5/3.6/3.7/3.9: AI đã làm thay theo giao thức đăng ký → cần MỘT dòng xác nhận của người dùng cho mỗi
   cổng (không tự tạo). Gợi ý cho người dùng gõ (đã có trong mục "Việc của bạn" của tin nhắn cuối phiên 15/10).
5. T3.10 (số chính xác trích/ghép + CP vào registry qua mã phân tích; DR1/DR2) → T3.11 (bỏ qua: không bác sĩ) → T3.12
   đóng băng mẩu: kiểm `vnsoc.freeze atoms` đang đọc `data/interim/atoms.jsonl`, còn tập cuối là `atoms_matched.jsonl` —
   sửa nguồn trước khi đóng băng. Addendum đóng băng mẩu: D47–D53, tệp băm đã sửa (schemas.py, match/review.py,
   match/sensitivity.py), lượt B lệch giao thức (D49 + lô mồi 05–07), số gỡ/không mồi/phủ quyết.
6. Sau đóng băng: R1.2a (mẫu kiểm bộ chấm 60 mẩu, chạy qwen3 A1/A3 VI/EN) → T4.1 câu hỏi → R1.2b → T4.3.

**Ghi nhớ kỹ thuật của phiên 14–15/10:** heredoc Bash làm hỏng chuỗi `"\n"` (dấu gạch ngược) trong mã Python (đã 4 lần) → vá bằng công cụ Write/Edit;
agent hay đặt script ở thư mục tạm gốc `vnsoc_wf/` và ghi đè nhau → prompt đã ghi rõ thư mục riêng; Windows `glob` trả đường
dẫn lẫn `/` và `\` (đừng thay chuỗi đường dẫn); Ollama đã tự nâng 0.35.1 — tắt tự cập nhật trước P5. Workflow bị ngắt khi
phiên đóng: phiên sau gọi lại từ đầu (resumeFromRunId chỉ dùng trong cùng phiên).

## 15. Phiên 25/10/2026 — T3.12 xong, T4.1 đang làm

- **T3.12 xong:** `data/frozen/atoms_v1.jsonl` (15.625 mẩu, sha 1d9fff27…; bản 23:05 rút theo ý tác giả, D55); 752 xung đột (699 đủ điều kiện), 524 nhóm, H1 278/217; Addendum 2 ở `prereg/addenda/2026-10-25_addendum_2_atom_freeze.md` (tác giả tải lên OSF ở HG4.5).
- **T4.1 (đang làm, D56):** tập câu hỏi = tập chạy D30 (`data/interim/runset_v1.json`, 1.446 mẩu) → 49 lô `review/qgen/batches/q__NN.jsonl`; agent question-writer theo `scripts/workflows/prompts/question_drafts.md`; bản nháp `data/interim/question_drafts/q__NN.jsonl`, cờ `review/qgen/flags/q__NN.md`.
  - Trạng thái lô: `$PY scripts/workflows/question_batches.py status`; lô thiếu → giao agent lại với cùng prompt.
  - Đủ 49 lô → `$PY scripts/workflows/question_batches.py finalize` (gộp → `vnsoc.qgen.build --vignettes --chunks` → `vnsoc.qgen.splits` → `review/qc/vignettes_sample.csv`).
  - Sau đó kiểm AI A/B/R: `$PY scripts/workflows/qc_audit.py question-samples questions` (ambiguity_sample.csv, passages_sample.csv) → `batches ambiguity|vignette|passage` → A, B (blind/full), agreement, trọng tài, final; áp kết quả ambiguity vào Question.ambiguity_check (chưa viết bước áp).
  - Rồi `scripts/vs done T4.1`; HG4.2 (100 tình huống A6) — người dùng xác nhận kiểm AI thay người; R1.2a (mẫu kiểm bộ chấm đã rút trong `data/interim/grader_validation_atoms.json`).
- Ollama tự nâng lên 0.40.8 (D56 mục 7) — cần tắt tự cập nhật trước P5. Chỉ mục RAG dựng lại 25/10.

## 16. Phiên 26/10/2026 — T4.1–T4.4 xong, T4.6 (hội đồng M2) đang làm

- **Đóng băng (T4.3):** `questions_v1.jsonl` (5.038 câu), `grading_v1.yaml` (bộ chấm 1.3.4), `conditions_v1.yaml`; Addendum 3 `prereg/addenda/2026-10-26_addendum_3_question_freeze.md` (mã băm ở §1). Kiểm bộ chấm trên mẫu 2 không đạt sát nút (acc 0,905, cận dưới 0,848). Theo §3.1 mục 7, đi tiếp với 1.3.4 và báo nổi bật (D59).
- **DR6 + Modal (D60, tác giả duyệt 26/10):** bỏ A5/A6/A4 và bỏ llama31_8b. Còn 3 mô hình: qwen3_8b, sailor2_8b, vistral_7b.
  - Ô vistral_7b × A2 lấy mẫu chạy Modal L4 (`scripts/modal_ollama.py`, profile `vnsoc`, trần 10 USD ở `configs/budget.yaml`); phần còn lại ~76 giờ chạy laptop.
  - Kế hoạch ô: `results/run_plan.json`; dự báo: `results/run_forecast.json` (`$PY -m vnsoc.run.forecast`).
  - vistral trên Modal: dựng từ Modelfile D33, kiểm digest a754ec11de43, chạy thử nhỏ có tính giá trước.
- **Gói Zenodo (T4.4):** `release/zenodo_v1/` + `release/zenodo_v1.zip`; dựng lại bằng `$PY scripts/build_release.py`. Người dùng công bố ở HG4.5 (hướng dẫn `state/gates/HG4.5_zenodo.md`, hạn 13/11). Addendum 2–3 phải lên OSF trước khi chạy chính.
- **T4.6:** 5 báo cáo ở `review/M2/` → `$PY -m vnsoc.review M2` → task R2.* (`--blocks T4.7`). Sau đó làm T4.7, T4.8.
- **Trước P5 (người dùng):** tắt tự cập nhật Ollama (giữ 0.40.8); HG4.5.

## 17. Phiên 18/11/2026 — chuẩn bị chạy chính sau hội đồng M2 (ĐỌC MỤC NÀY TRƯỚC)

**Quyết định của tác giả (D61):** nhánh KHÁM PHÁ Claude Sonnet 5.5 + Haiku 5.5 qua Message Batches (không gộp vào
H1–H4/RQ3); hai đồng tác giả kiểm mẫu bằng người; dùng thêm Modal (chờ duyệt trần — workspace thong2206hiuu đã dùng
28,59 USD credit tháng 11 cho app khác); làm bản toàn văn FMC (hạn 10/11 đã qua, gửi muộn kèm thư).

**Đã xong (có test):** R2.1 runner (`src/vnsoc/run/engine.py`, `ollama_local.py`, `scripts/modal_ollama.py`,
`tests/test_runners.py`) — ghim Ollama **0.40.16** + SHA-256 manifest/trọng số (`configs/models.yaml local_engine`), seed
mẫu A2 theo yêu cầu, resume an toàn, chặn `stage: main` tới khi cổng addendum xong, Modal chia khúc + sổ chi
`state/modal_ledger.csv`; bộ dựng chính `$PY -m vnsoc.run.plan main --models qwen3_8b sailor2_8b vistral_7b --out
data/runs/main/requests` (78.360 = run_plan.json; trắc nghiệm 384 token; num_ctx 4.096, A2 8.192 — D63); T5.1
(`data/processed/rag/retrieved_v1.jsonl`; recall@5 VI 82,8%, EN 41,9%); nhánh Claude (`vnsoc.run.api_batch
build|submit|poll|fetch|ping`; batch đủ `data/runs/claude/batches/`, chạy thử `data/runs/claude/smoke/batches/`; cận trên
21,15 + 1,06 USD); R2.4 gói đồng tác giả (`review/coauthor_check/`); R2.9 tài liệu (13 mục mới); quét MCQ (30 mục bị cờ,
`review/qc/mcq_errata/`); cờ nguồn nước ngoài (`data/interim/foreign_record_flags_v1.csv`,
`results/tables/conflict_by_foreign_currency.csv`) + gói cặp partial (`review/qc/partial_pairs/`, 62 mục).

**Đang chạy lúc viết (agent nền):** T1.13 toàn văn FMC, T7.2P poster, mã phân tích M2 (`src/vnsoc/analysis/` các tệp
mới + `scripts/analysis/addendum4_numbers.py`), R2.5 errata mẩu (`scripts/workflows/errata_atoms.py`), kiểm A/B MCQ,
T4.8/R2.8 bản thảo (`manuscript/main.md`, `manuscript/tripod_llm_checklist.md`). Phiên bị ngắt: xem tệp đầu ra nào đã có,
agent dở thì giao lại với cùng phạm vi.

**Việc tiếp theo:** (1) kiểm A/B/trọng tài cho `review/qc/{mcq_errata,errata_atoms,partial_pairs}/` (prompt
`scripts/workflows/prompts/*_audit.md`; A và B là hai agent riêng, B đọc trang trước; `agreement` → trọng tài → `final`)
→ `data/interim/errata_*_v1.csv` → đóng R2.5, R2.6; (2) điền các mục [PENDING] của
`prereg/addenda/2026-11-18_addendum_4_pre_run.md`; (3) khi máy rảnh (sau HG4.12 + khởi động lại): `scripts/bench_r22.py
--n 30` → `$PY -m vnsoc.run.forecast v2 --throughput review/runs/throughput_<ngày>.json [--modal <mô hình>]` → D-entry →
Addendum 4 §5; chạy lại 234 yêu cầu mẫu 1 (mốc lặp lại); (4) có khóa API (HG4.11): `api_batch ping` rồi batch chạy thử
(T5.6C); (5) cập nhật `review/M2/response.md` → T4.7 hội đồng M2 vòng 2; (6) tạo cổng riêng cho việc tải Addendum 2–4 lên
OSF (MAIN_GATE trong engine.py đang là HG4.5) + cập nhật `state/gates/HG4.5_zenodo.md`; (7) chạy chính.

**Cảnh báo máy (18/11):** RAM trống có lúc 0,5/15,7 GB; pagefile C: tự phình tới 25,7 GB làm C: còn 0 GB (pytest lỗi
ENOSPC — dùng `--basetemp=logs/pytest_tmp`); D: < 1 GB. Không chạy GPU khi nhiều agent đang chạy. Greedy qua Ollama trên
laptop không lặp lại bit-by-bit giữa các lần nạp (26/30, D63).

**Cuối phiên 18/11 (commit 50c72d1):** mọi agent đã xong. XONG: R2.1, R2.4–R2.9, T1.13 (toàn văn FMC 5 trang), T4.8,
T5.1, T7.2P (poster). Errata: 49 mẩu (`data/interim/errata_atoms_v1.csv`), 72 câu trắc nghiệm (18 mục,
`errata_questions_v1.csv`); cặp partial 8/60 khác khái niệm; khóa `errata.*`, `h1.*`, `power.*`, `size.*`, `b20.*`,
`strict4.*` (phạm vi 'param' 78/242), `lowstakes.*` (35/622). Addendum 4 chỉ còn §5 (dự báo + phân phần cứng + phương án
vượt) chờ đo thông lượng. CÒN CHẶN: R2.2 (máy: HG4.12 + khởi động lại), R2.3 (§5), R2.10 (tác giả duyệt Modal), R2.11 (vài
dòng CHỜ người dùng), T4.7 (sau các R2). Thứ tự khi máy sẵn sàng: `scripts/bench_r22.py --n 30` → `vnsoc.run.forecast v2`
→ D64 + Addendum 4 §5 → rerun 234 yêu cầu mẫu 1 (mốc lặp lại) → dựng lại `release/zenodo_v1.zip` + cập nhật
`state/gates/HG4.5_zenodo.md` (SHA mới) → `/review-panel M2` vòng 2 (T4.7) → người dùng HG4.14 → chạy chính. Khóa bản thảo
cần khớp tên khi có dữ liệu: `coauthor.*` (manuscript dùng a_all_ok_p…; kiểm scripts/analysis/coauthor_agreement.py),
`api.*` (src/vnsoc/analysis/api_explore.py), `label_audit.*`, `runs.repeat_*`.

## 18. Phiên 18/11/2026 tối — sau hội đồng M2 vòng 2 (ĐỌC MỤC NÀY TRƯỚC)

**Trạng thái:** mọi R2.x xong; hội đồng M2 vòng 2 CẦN SỬA (6,44/7,0; không lỗi chết người) → Claude đã sửa mọi mục major
(`review/M2_r2/response.md`), cổng **HGM2** chờ tác giả quyết (A = chấp nhận & đi tiếp, tên bài 1/2, phần D có/không).
Kiểm toán độc lập `review/audit_2026-11-18.md` (7 sai lệch nhỏ đã sửa). Commit aaf63b0 (chưa push).

**Thiết kế chạy chính (D65, D66; Addendum 4 §1–§6, §16):** Modal **A10G tuần tự**, 1 container/mô hình, từ **01/12**
(`configs/budget.yaml modal.not_before`), trần con `--max-usd` (qwen 9,7, sailor2 16,4, vistral 7,7), trần tổng ≥ 36 USD
(HG4.16); runner từ chối GPU khác/song song/`--accept-manifest`/tệp yêu cầu chưa đăng ký (`configs/registered_inputs.yaml`);
bật `logprobs`; hàng đợi gom cửa sổ + thứ tự mẩu ngẫu nhiên có seed. Dự báo 19,3 giờ, 28,66 USD (P90 29,93). Tái lập: chỉ
qwen tuyệt đối; sailor2/vistral trùng nhãn 97–98% giữa container (runner ghi GPU/driver/thư viện CUDA/container).
Claude: `vnsoc.run.claude_arm` (khúc nguyên mẩu, mẩu kiểm bộ chấm cuối, quy tắc dừng), dự báo 32,63 USD
(`scripts/analysis/claude_cost_forecast.py`), Console ≥ 36 USD (HG4.17).

**Errata:** v2 `data/interim/errata_atoms_v2.csv` (51 mẩu; A/B κ 0,69; `scripts/workflows/errata_r2.py`). **Vòng 2b đang
chạy** (21 mục `moh_bound` — giá trị nước ngoài nằm trong giới hạn một phía của Bộ Y tế ở liều/thời gian/lịch;
`review/qc/errata_r2/packet_b.jsonl`, `pass_A_b.jsonl`, `pass_B_b.jsonl`): khi xong → `errata_r2.py agreement_b` → trọng
tài (`referee_b.jsonl`, đọc theo `_read`) → `errata_r2.py final` → cập nhật SHA ở `configs/registered_inputs.yaml` và
Addendum §4/§11.1, `scripts/analysis/errata_counts.py`.

**Thứ tự tiếp theo:** (1) xong 2b; (2) tác giả: HGM2, HG4.16 (36), HG4.17 (36), HGR2.4, HG4.15; (3) Claude R2.12 (điền
trần/tên bài vào Addendum, hết '[__]') → `/verify` → commit; (4) tác giả HG4.14 (tải Addendum 2–4 + Phụ lục A lên OSF,
`scripts/osf_upload_addenda.py`); (5) `$PY scripts/launch_main.py check` → `claude --go` ngay sau HG4.14 + HG4.11/HG4.17; `modal --go` từ 01/12; `monitor` sau 10% mẫu A2 và mỗi khúc (chỉ đọc thời gian); ngắt thử–chạy tiếp ở khúc 1 (rev-feasibility#9); (6) HG4.13 (đồng tác
giả, hạn 04/12) → mở khóa `$PY -m vnsoc.analysis.unlock unlock` (muộn nhất 11/12) → chấm điểm T6.1.

## 19. Phiên 27/11/2026 — đường ống sau chạy (T6) diễn tập xong, bộ chấm 1.3.5 (ĐỌC MỤC NÀY TRƯỚC)

**Errata 2b xong** (D67; v2 = 65 mẩu, SHA fa8a6b47…). **Đường ống sau chạy** (agent statistician, chưa commit trước phiên
này): `scripts/analysis/results_main.py` (collect → frame → audit-draw → registered → sensitivity → label_audit → describe →
keys; `--until grade|audit`, `--extracted`, `--audit-reference`, `--extractor-check`, `--jobs`), thư viện
`src/vnsoc/analysis/results_main.py`, hình `scripts/analysis/figures_main.py` (Hình 1 từ registry: `--only fig1`; Hình 2–5
từ results.json), dữ liệu tổng hợp `scripts/rehearsal/make_synthetic_runs.py` (ra `data/rehearsal/`, `results/rehearsal*/`,
đều gitignore; driver từ chối `--write` trên dữ liệu tổng hợp). Diễn tập 10%: 203/227 khóa; frame ~310 s.

**Sửa sau diễn tập (D68, Addendum 4 §14):** (1) bộ chấm code **1.3.5** — chặn đệ quy vô hạn của quy tắc dòng đáp án 1.3.4
('Answer:' cuối dòng + dòng sau); đồng nhất 110.469/110.469 câu 1.3.4 trả về (3.162 đầu ra thật), 149 ca không dừng đều tổng hợp; sau mở khóa chạy `grader_identity.py --main --put`
(`scripts/analysis/grader_identity.py --put`, `review/qc/grader_1_3_5_identity.json`, khóa `grader135.*`); `grade.py`,
`normalize_vi.py`, prompt tách đáp án nay nằm trong `configs/registered_inputs.yaml [analysis]` → khung từ chối bộ chấm
khác; (2) `prompts.py` khác băm Addendum 3 chỉ vì khối A2 — mọi prompt A0/A1/A3/MCQ dựng lại bằng bản cũ: giống hệt;
(3) `build_frame` nhận temperature None chỉ với anthropic_batch (decoding 'provider_default'); (4) tầng Claude của kiểm nhãn
(40/mô hình, seed 20261127, `label_audit.draw_claude_audit`, cùng phiếu mù); (5) thiên lệch 'bản mới nhất' theo định nghĩa
đăng ký §5.2 (`results_main.latest_version_bias`, Addendum §10.9; 138 mẩu / 142 đơn vị đủ điều kiện, ngày so ở độ chính xác chung); (6) DR4 áp dụng chắc chắn ở chế độ (a) (507 mẩu
hiệu chỉnh, mỗi mẩu tối đa một nhóm; chế độ (b) áp theo từng lần chia; Addendum §9, Methods); (7) tách đáp án chính + kiểm bộ tách 500 câu
(`scripts/workflows/extraction_main.py` lots/merge/check-sample/agreement/final, seed 20261128, prompt
`prompts/extractor_check.md`; DR9 tổng và theo ngôn ngữ); (8) bản thảo: chú thích Hình 5 (rủi ro toàn pool), Methods (d)
errata khớp §10.4, Hình 1 có script.

**Quy trình T6.1 sau mở khóa:** `$PY scripts/analysis/results_main.py --until grade` → `extraction_main.py lots` → agent tách
(prompt cố định, đổi đường dẫn) → `merge` → `check-sample` → A, B → `agreement` → trọng tài → `final` → driver
`--extracted review/extraction_main/extracted.jsonl --until audit` → kiểm nhãn AI (phiếu `review/label_audit/sheet.jsonl`)
→ driver đầy đủ với `--audit-reference` và `--extractor-check review/extractor_check/verdicts.csv --write`.

**Còn chờ tác giả** (không đổi): HG7.2P (E-poster, 17h 30/11), HG5.9 (đăng ký FMC, 30/11), HG4.13 (gói đồng tác giả, 04/12),
HGM2, HG4.16, HG4.17, HGR2.4, HG4.15/HG4.14 (OSF), HG4.5. Sau HGM2 + HG4.16: Claude R2.12 điền trần/tên bài vào Addendum.

## 20. Phiên 27/11/2026 chiều — FMC đã nộp; bản thảo tạp chí tái cấu trúc và sửa theo phản biện (ĐỌC MỤC NÀY TRƯỚC)

**FMC:** người dùng báo đã nộp (chưa gõ `XONG HG1.12/HG1.13/HG7.2P/HG5.9` — nhắc). Thư mục nộp dựng bằng
`scripts/build_fmc_final.py` (4 thư mục theo email Thư ký Chuyên đề 1 ngày 23/11; Short Bio `scripts/build_fmc_shortbio.py`,
ảnh ở `manuscript/fmc/assets/photo_presenter.jpg`, gitignore). Trình bày 12/12 12h00, Bảng điện tử 1.

**Bản thảo (D69):** `manuscript/main.md` ~8.700 từ + `manuscript/appendix/` (Multimedia Appendix 1, 3–8; Appendix 2 =
`tripod_llm_checklist.md`); ba bản tóm tắt viết trước kết quả `manuscript/abstract_options.md` (chọn theo Addendum 4 §16).
Tài liệu cập nhật 27/11 (`review/lit_update_2026-11-27.md`: GT-FENG, AusClinBench, TempoMed, Türksayar). Phản biện trước
kết quả `review/premain_2026-11-27/` (rev-editor, rev-novelty) đã áp phần chữ; `revision_log.md` ghi việc còn lại.
Đường ống sau chạy có thêm bước GLMM R (`scripts/analysis/results_main.py`, `--skip-glmm`).

**Chờ tác giả (gộp vào HGM2):** tên bài; phần D (người kiểm giá trị nước ngoài; rev-novelty #8 khuyên có); thêm phân tích
mốc GT-FENG (khám phá, không tốn tiền) và đối chứng dương "gợi ý nước ngoài" (726 yêu cầu, ~0,3 USD; phải vào Addendum 4 và
bộ yêu cầu đăng ký trước khi tải OSF); hòa CRediT với khai báo AI (đề xuất ở revision_log §6); duyệt câu A3 của tóm tắt;
cho bỏ T5.5 (đã thay bằng nhánh Claude; task không skippable). Sau đó: R2.12 → HG4.15/HG4.14 (OSF) → chạy chính từ 01/12.

## 21. Phiên 27/11/2026 tối — hoàn thiện phần bản thảo không phụ thuộc kết quả (ĐỌC MỤC NÀY TRƯỚC)

**Đã làm (commit 2784cd0 → f7c205e):**
- Phụ lục 3 §1.3: ai kiểm lại chuỗi thay thế = kiểm toán AI (integrity-auditor, 27/9, `review/supersession_audit.md`);
  số qua khóa `supaudit.*` (`scripts/analysis/appendix3_keys.py`); 3 quan hệ suy luận nêu tên; 3192/2010 không có trang QĐ.
  Dòng 82: mẩu ngoài khung chọn mẫu → Bảng A3.13 (`runset.n_excluded*`). Mã `read_by` của Bảng A3.2 giải nghĩa.
- Bảng A3.1 có cột `source_posted_on` (2 tệp Google Drive: 1154/2024 do BVĐK Sa Đéc đăng, 4845/2016 do BV Nhi TƯ đăng).
- Türksayar 2026: câu trích khớp tóm tắt PubMed (lượt chính, bốn LLM, tỉ lệ trên mọi câu trả lời).
- Bảng 2 (`scripts/analysis/table2_corpus.py`) và Bảng 3 (`scripts/analysis/table3_models.py`) dựng trước chạy, chèn khi
  dựng bằng dòng `<!-- table: results/tables/X.md -->`; hình chèn bằng `<!-- figure: results/figures/X.png -->`
  (`scripts/build_manuscript.insert_tables`). Hình 4 ↔ 5 đổi số theo thứ tự trích (Hình 4 = cận chứng nhận, Hình 5 = trôi
  phiên bản; tên tệp đổi theo).
- RQ4 viết lại cho đúng: phần 128 vấn đề cốt lõi đăng ký có điều kiện (ánh xạ T4.10) mà ánh xạ không làm (tác giả quyết
  27/9, trước đăng ký); phần tình huống A6 bị DR6 cắt (bài chính, Phụ lục 1, 6, 8 §3, checklist, Hình 1).
- XLSX phụ lục có ngày tạo cố định (dựng lại không đổi byte).

**DR7 (văn bản ban hành sau 27/9 thay văn bản trong kho):** chưa ai kiểm từ 27/9 → giao agent corpus-librarian kiểm
(`review/dr7_check_2026-11-27.md`, D70): không kích hoạt — không văn bản nào thay văn bản trong kho; 3592/2026 (Dị ứng–MDLS) chỉ trùng chủ đề TT51/2017, 5904/2019 (hen), 3610/2015 (ong đốt). Người dùng có thể tự xem moh.gov.vn/vbpl.vn (không quét được bằng máy).

**Còn cho người dùng xác nhận (quy tắc 3, không có DOI):** holm1979sequential, korn1998survey, nguyen2023vistral,
qwen2025blog — mở URL trong `manuscript/references.yaml`, đối chiếu tên/tác giả/năm.

## 22. Phiên 08/12/2026 — CHẠY CHÍNH đang dở; cách chạy tiếp sau khi tắt máy (ĐỌC MỤC NÀY TRƯỚC)

**Trạng thái 04:57 08/12:** vistral_7b XONG (26.120 + PC 242); qwen3_8b 24.500/26.120; sailor2_8b 13.500/26.120; nhánh Claude
XONG (T5.6R done; Haiku 3 API refusals nhóm bio). Sổ Modal 22,6/38 USD; sổ API 31,29/40. Đầu ra nằm TRÊN LAPTOP
(`data/runs/open/raw/`, gitignore) — Modal chỉ có GPU + volume trọng số; tắt máy làm `modal run` dừng, mất tối đa khúc đang chạy.

**Chạy tiếp (bộ chạy tự gửi phần thiếu, an toàn khi lặp lại):** kiểm `wc -l data/runs/open/raw/*.jsonl` (đủ = 26.120; PC = 242),
rồi chỉ chạy mô hình còn thiếu, mỗi mô hình một lệnh nền, PC sau main của cùng mô hình (`&&`), với biến môi trường
`MODAL_PROFILE=ngobinhminh2322006 PYTHONUTF8=1 PYTHONPATH=src`:
`.venv/Scripts/modal.exe run scripts/modal_ollama.py --requests data/runs/main/requests/requests.jsonl --model-key <m> --out data/runs/open/raw/<m>.jsonl --job T5.2-<m> --max-usd <9.7|16.4> --sec-per-request <1.0|1.4>`
rồi `... --requests data/runs/main/posctl/requests.jsonl --out data/runs/open/raw/posctl_<m>.jsonl --job T5.2-PC-<m> --max-usd 0.4 ...`
(in đúng lệnh: `python -c "import sys;sys.path.insert(0,'scripts');import launch_main as L;[print(' '.join(c)) for c in L.modal_commands()+L.posctl_commands()]"`).
Không dùng `launch_main.py modal --go` khi vistral đã xong (nó khởi động lại cả ba). Ghi giờ GPU vào docs/LOG.md khi mỗi mô hình xong.

**T5.2 done:** lệnh kiểm chính thức `vnsoc.check runs data/runs/open` đọc RunRecord, mà RunRecord chỉ được gom (`results_main.py collect`)
SAU sự kiện mở khóa → trước mở khóa chỉ kiểm độ đủ bằng `<m>.jsonl.stats.json` (requests_sent, error_rows, gave_up) và số dòng.

**Chờ người dùng:** HG4.18 (duyệt Addendum 5 — bản nộp `prereg/addenda/2026-12-08_addendum_5_exploratory.md`, tải bằng
`scripts/osf_upload_addenda.py --set 5` SAU khi đăng ký 6 băm (bảng SHA của bản nộp, gồm A5.6 đối chứng dương nhánh Claude) vào configs/registered_inputs.yaml [analysis]; phải trước mở khóa);
HG4.13 (CSV đồng tác giả, hạn 10/12) → mở khóa muộn nhất 11/12 → T6.1. D75 (GT-FENG v3, 6 trích dẫn), D76 (Hình 1B, đoạn audit kit).

### §22.1 Phiếu kiểm đồng tác giả trực tuyến (D77)

- Trang: Thống https://claude.ai/artifact/4kzPduMx2XRnYx2nv7oCK8 (slug 1e6fc41f-9388-4f24-a4b7-6321596f4517); Hương https://claude.ai/artifact/VstLCbxYYvri65HFmeHhvW (slug e9dab471-527a-4950-a277-7f8295f1788f). Riêng tư; người dùng chia sẻ mỗi trang cho đúng một người, quyền Contributor.
- Thu về: `db_get <slug> submissions/<thong|huong>` → ghi `csv_abc` thành `review/coauthor_check/inbox/ketqua_<rv>.csv` và `csv_d` thành `inbox/ketqua_D_<rv>.csv` (UTF-8 BOM, CRLF), rồi `coauthor_check.py import <tệp>` (tự chuyển tệp phần D sang import_d; ghi vào returned/). Nếu chưa nộp: `db_list <slug> answers` để xem tiến độ (không dùng làm kết quả). Tệp người kiểm gửi qua email/Zalo cũng nhập như cũ.
- Dựng lại (nếu sửa): `PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/coauthor_artifact.py build --reviewer all` rồi publish_files (patch) với slug trên; giữ khóa localStorage và id mục.

## 23. NGÀY MỞ KHÓA (11/12/2026, hoặc sớm hơn khi đủ CSV của Thống và Hương) — thứ tự lệnh

`$PY` = `PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe`. Mọi bước ghi số chạy `--dry-run` trước, xem log, rồi mới `--write`.

0. **Trước mở khóa:**
   - ~~HG4.18~~ XONG 10/12: 6 băm đã đăng ký, Addendum 5 đã tải lên OSF trước mở khóa (D85, `state/gates/HG4.18_osf_upload.json`). Không sửa 6 tệp có băm.
   - Thu kết quả đồng tác giả: §22.1, hoặc CSV gửi qua email/Zalo, nhập bằng `scripts/coauthor_check.py import <tệp>`.
   - Chạy `$PY -m vnsoc.analysis.unlock status`.
1. **Mở khóa:** `$PY -m vnsoc.analysis.unlock unlock`. Sự kiện được ghi một lần và không dời được.
2. **T6.1:**
   - Chạy `$PY scripts/analysis/results_main.py --until grade`.
   - Tách đáp án LLM: `scripts/workflows/extraction_main.py lots` → agent tách → `merge` → `check-sample` → A, B → `agreement` → trọng tài → `final`.
   - Chạy `results_main.py --extracted review/extraction_main/extracted.jsonl --until audit`.
   - Kiểm nhãn AI.
   - Chạy driver đầy đủ: `--audit-reference … --extractor-check review/extractor_check/verdicts.csv --write`.
   - Ghi giờ GPU (`runs.cloud_hours`), chi phí và số câu Haiku bị từ chối ("3 API refusals", để thiếu, không gán nhãn).
   - Rồi `vs unblock T5.2` → `vs done T5.2`.
3. **Kiểm danh tính bộ chấm:** `$PY scripts/analysis/grader_identity.py --main --put`.
4. **Đối chứng dương:**
   - Mô hình mở: `$PY scripts/analysis/posctl.py results --extracted …`.
   - Nhánh Claude (A5.6): `… posctl.py results --arm claude --extracted …`. Câu PC cần tách LLM nằm trong `data/processed/analysis_main/posctl*_needs_llm_worklist.jsonl`; tách bằng cùng prompt cố định.
5. **GT-FENG (Addendum 4 §17.1):** `$PY scripts/analysis/gtfeng.py --dry-run`, rồi `--write`.
6. **Addendum 5 (A5.1–A5.5, A5.7 giữ giá trị qua ngôn ngữ, A5.8 đồng xuất hiện giữa các mô hình; D83):** `$PY scripts/analysis/addendum5.py --pc-frame … --gtfeng-results … --dry-run`, rồi `--write`. Nếu HG4.18 chưa nộp thì mọi kết quả A5 ghi là post hoc.
7. **Hình:** `$PY scripts/analysis/figures_main.py --results results/main/results.json` (Hình 2–5), rồi `--only fig1`. Panel 2C (hai mốc ngẫu nhiên, D80): `$PY scripts/analysis/figure_two_baselines.py --results results/main/results.json --gtfeng results/gtfeng/results.json` (đường dẫn kết quả gtfeng thật theo `--out` lúc `--write`). Hình 1B đã có. Sau khi dựng lại 1A: `$PY scripts/analysis/figure1_composite.py` ghép A (quy trình) trên B (giải phẫu mẩu) thành `results/figures/fig1_composite.{png,pdf}`, đúng tệp mà main.md trỏ tới (JMIR: một tệp cho mỗi hình).
8. **Viết:**
   - Nạp skill paper-research, chốt claim theo quy tắc §16.
   - Chọn câu kết quả trong abstract_options.md (A, A′, B theo kết quả H1, không theo ý thích).
   - Câu cho A5.1–A5.8 viết đúng theo `manuscript/interpretation_rules_addendum5.md` (chốt trước mở khóa, D86).
   - Điền các ô `[Result-dependent …]` trong main.md.
   - Chạy `$PY -m vnsoc.numbers verify` cho tới khi 0 lỗi.
   - Chạy paper-write W6, paper-review, rồi `/review-panel M3`.

### §23.1 Diễn tập ngày mở khóa trên dữ liệu tổng hợp 10% (10/12/2026, 03:00–03:45)

Dữ liệu: `scripts/rehearsal/make_synthetic_runs.py` (runs / pc / reference) vào `data/rehearsal/runs_f010*`; kết quả ở `results/rehearsal_2026-12-10*/` (gitignored), log `logs/rehearsal_2026-12-10_step*.log`. Hình mang dấu "SYNTHETIC REHEARSAL — NOT A RESULT"; driver từ chối `--write` trên dữ liệu tổng hợp.

| Bước | Lệnh | Thời gian |
|---|---|---|
| 1 | `results_main.py --until audit` | 39 s |
| 2 | `results_main.py` đầy đủ, B mặc định | 4 phút 39 s (221 khóa) |
| 3 | `gtfeng.py --frame <khung> --dry-run --out …` | 36 s (100 khóa) |
| 4 | `addendum5.py --frame <cùng khung> --gtfeng-results <kết quả bước 3>` | 19–36 s (211 khóa) |
| 5 | `posctl.py results --arm open` và `--arm claude` | 6 s mỗi nhánh |
| 6 | `figures_main.py`, `figure_two_baselines.py`, `figure1_composite.py` | dưới 5 s |

Kết quả và việc đã sửa:
- Sau ba driver, chỉ còn 28 ô chưa có số: 20 `coauthor.*` (cần CSV HG4.13), 2 `grader.extractor_err_*` (cần `--extractor-check`), 6 `posctl.*` và `a5.claude_pc.*.pi_cued` (dữ liệu tổng hợp không có tệp PC thô; tên khóa đã đối chiếu và khớp với main.md).
- Báo cáo `coverage.md` của results_main trước đây ghi "unmapped" cho `a5.*` và `gtfeng.*`. Nay ghi đúng script cần chạy.
- Hình 2A: nhãn trục x chồng lên nhau. Nay mỗi cột ghi EN/VI, tên mô hình ghi một lần dưới mỗi cặp.
- Hình 4: chú giải che đường dữ liệu. Nay chuyển xuống dưới hình.
- Bẫy: `gtfeng.py` và `addendum5.py` phải dùng cùng `--frame`. Kết quả gtfeng của khung khác cho A5.5 sai mà không báo lỗi.
- Chưa diễn tập được: nhánh posctl đọc tệp PC thô thật (`posctl_<model>.jsonl` → chấm). Nhánh này chỉ có test đơn vị (`tests/test_posctl_claude_arm.py`). Ngày mở khóa, chạy `--dry-run` trước và xem số câu có nhãn khác 0.

### §23.2 Sau mở khóa (13/12/2026, 23:44) — trạng thái

- Mở khóa: 13/12 23:44:46 (D87, PR #9). Đồng tác giả chưa nộp (0/180, 0/230).
- Chấm xong (D88): `data/processed/analysis_main/` (không commit), log `logs/t61_grade_2026-12-13.log`; 116 lô ở `logs/wf/extract_main/`.
- **DR9 kích hoạt** (Sailor2-8B needs_llm 6,0%). Thứ tự tiếp theo:
  1. Phân loại kiểu câu needs_llm của Sailor2 và Haiku (đếm theo mẫu, không chép văn bản đầu ra vào test).
  2. Viết ca tự soạn cho từng kiểu trong `tests/`, sửa bộ tách trong `vnsoc.grade`, tăng `grader_version`.
  3. Chấm lại toàn bộ bằng cả hai phiên bản; cả hai vào registry (`grader.*`).
  4. Trích LLM (116 lô, prompt cố định) cho phần còn needs_llm sau bản sửa, kiểm bộ tách 500 câu (A, B, trọng tài).
  5. Tiếp §23 bước 2 trở đi.
- Trích LLM bằng agent cần người dùng đồng ý chạy workflow nhiều agent (khoảng 116 lô + 3 lượt kiểm).

**Cập nhật 15/12/2026** (D89–D91, PR #10–#12 và PR này):
- Bước 1–4 ở trên đã xong: bộ chấm 1.4.0 (`src/vnsoc/grade_dr9.py`, D90), trích LLM 4.602 + 139 câu (`review/extraction_main/extracted*.jsonl`), kiểm bộ tách 27/500 lỗi, kiểm nhãn 765 câu (`review/label_audit/reference.csv`).
- Kết quả ghi registry: `results/main_dr9/` (1.4.0, chính) và `results/main/` (1.3.5, khóa `g135.`); GT-FENG, Addendum 5, đối chứng dương trên khung 1.3.5 (D91).
- Hình dựng lại: `figures_main.py --results results/main_dr9/results.json --out results/figures`, `figure_two_baselines.py --results results/main_dr9/results.json --gtfeng results/gtfeng_dry_run/results.json --out results/figures/fig2c_two_baselines`, `figure1_composite.py`.
- Thời gian đo (laptop): chấm 5m47s; đến kiểm nhãn 3m39s; chạy thử dr9 đầy đủ 14m02s; ghi dr9 13m38s; ghi frozen 12m52s.
- Bài học: không đổi nhánh git khi một lượt phân tích dài đang chạy (file mã có thể biến mất khỏi đĩa giữa chừng).
- Còn lại: kiểm đồng nhất 1.3.5 trên dữ liệu chính (`grader_identity.py --main --put`); viết Results trong `manuscript/main.md` theo `manuscript/interpretation_rules_addendum5.md` và quy tắc H1 (A′); `make verify` (hiện chỉ còn khóa `coauthor.*` chờ HG4.13); paper-review; /review-panel M3/M4.

**Cập nhật 15/12/2026, tối** (D92, D93, PR #16 và PR kế tiếp): Abstract, Results, Discussion, Conclusions của `manuscript/main.md` đã viết theo phương án A′ (phân tích trượt đầu tiên: L4 nghiêm đối xứng). Thứ tự chạy lại khóa: `results_main.py --write` (dr9 rồi frozen) → `label_audit_keys.py --put`. Giao việc cho Hiếu ở issue #17. Còn lại: đoạn kiểm mẫu đồng tác giả (HG4.13), TODO ở phần cuối bài, các ô `[...]` còn trống trong Phụ lục 1, 5, 6 và Bảng A6.2, paper-review, /review-panel M3 và M4, HG6.2.

## 24. Phiên 16/12/2026 — nghiên cứu mở rộng (Addendum 6) và bản ngắn (ĐỌC MỤC NÀY TRƯỚC)

**Cập nhật chiều 16/12 (D100–D103).**
- **Nơi nộp:** bản ngắn `manuscript/jamia/main.md` nhắm IJMI, không nhắm JAMIA (DR12 đã đăng ký; D103). Tên thư mục giữ nguyên. Giới hạn từ trong `configs/venue_jamia.yaml` là tạm, chờ tác giả chép hướng dẫn của IJMI.
- **Bản ngắn đã viết lại** theo ba phản biện AI (`review/jamia_2026-12-16/`), hình 1–3 mới từ `scripts/analysis/figures_jamia.py`. Vòng soát hai ở `review/jamia_2026-12-16/round2/`.
- **Đính chính D102:** 19 trong 66 giá trị của bản Bộ Y tế cũ không xác nhận được; kho đóng băng không sửa; quyết định H1–H4 không đổi, nhưng 7 mẩu đáng lẽ là xung đột đã không được hỏi (`supaudit.*`). Không dùng lại ví dụ “2020: trên 12 tuổi”.
- **Laptop (T5.9), xong 16/12 lúc 20:52:** `gemma3_4b`, `qwen35_4b`, `medgemma_4b`, `llama31_8b` đủ 1.210/1.210, SHA-256 khớp, không còn câu bị cắt. Chỉ còn chờ 7 mô hình của Hiếu (HG5.10). Các thẻ Ollama đã xóa khỏi ổ D.
- **T5.4 (8 bit):** mã, cấu hình và 300 câu đã cố định (D100); **đã xong 16/12**: q8 và q4 cùng nhãn 87,7% (83,9–90,9), hiệu π_f 0,020 (−0,014 đến 0,072); khóa `quant.*`, Bảng A6.17. Chấm lại: `quant_check.py grade --extracted review/extraction_main/extracted_quant.jsonl --put`.
- **Câu bị cắt dở (D104):** nhận tệp thô của mô hình mở rộng nào cũng chạy `$PY extension/resend_incomplete.py --check --out data/runs/extension/raw` trước; có câu bị cắt thì gửi lại (Hiếu chạy trên Kaggle), rồi `$PY scripts/analysis/cutoff_answers.py --put`. Bốn mô hình của laptop đã sạch (3 câu đã gửi lại); bản gốc ở `data/runs/backup_D104/`.
- **Ổ C gần đầy:** đặt `TMPDIR`, `TEMP`, `TMP` sang ổ D và gọi pytest với `--basetemp` trên ổ D; nếu không, test báo lỗi giả “No space left on device”.
- `extension_claude.py send --dry-run` vẫn gửi thật (D100): không dùng cờ này.

**Đang ở đâu.** Mã, bộ câu hỏi, đề cương và test của Addendum 6 đã xong và đã qua kiểm toán độc lập (`review/audit_2026-12-16.md`). **Addendum 6 đã nộp OSF** lúc 2026-12-16T08:09:13Z (D99): bước 1 và 2 dưới đây đã xong, đang ở bước 3–5. Không sửa addendum và 13 tệp ghim ở mục 7 của nó; mọi thay đổi là sai khác phải ghi. Việc của tác giả: gõ dòng `XONG HG4.19 …`; mở công khai dự án OSF s9exr trước khi nộp bài (hiện là riêng tư).

**Thứ tự bắt buộc** (bộ chạy và mã phân tích tự từ chối nếu sai):
1. Tác giả nộp `prereg/addenda/2026-12-16_addendum_6_extension.md` lên https://osf.io/s9exr/files. Sau lúc nộp, không sửa tệp này: bản ghi giữ SHA-256 của nó.
2. `$PY scripts/analysis/extension.py file --url <địa chỉ OSF> --filed-at <giờ OSF>` → commit `prereg/addenda/addendum_6_filed.json` → push.
3. Báo Hiếu trong issue #20 (đăng 16/12; bước 1 là đo tốc độ, hạn 18/12, không cần chờ OSF); Hiếu chạy 7 mô hình lớn trên Kaggle (HG5.10, `extension/README.md`).
4. Laptop (T5.9), từng mô hình một: `$PY extension/run_extension.py --model gemma3_4b --out data/runs/extension/raw --url http://127.0.0.1:11435 --pull`. Đo 16/12: 52 token/giây cho gemma3_4b và qwen35_4b, khoảng 0,6 giờ mỗi mô hình nếu câu trả lời dài 100 token. Ổ D còn khoảng 4,3 GB: xóa thẻ Ollama đã chạy xong trước khi tải thẻ kế tiếp.
5. Ô MD của Claude: `$PY scripts/analysis/extension_claude.py send --model claude_haiku_5_5`, rồi `claude_sonnet_5_5` (ô PC cùng cỡ đã tốn 0,52 USD).
6. Khi đủ chín mô hình (hoặc sau 10/1/2027) — T6.10: `extension.py grade` → tách đáp án cho các câu trong `needs_llm_worklist.jsonl` (mã dòng ẩn danh) → `grade --extracted …` → lặp lại với `--grader frozen` → `extension.py results` (chạy một lần) → `extension_claude.py results` → `figure_extension.py` → điền `manuscript/jamia/main.md` theo `interpretation_rules_addendum6.md`.

**Tệp đã ghim:** không sửa nữa (đã nộp OSF).

**Bài báo.** Hai bản: `manuscript/main.md` (đầy đủ, khuôn JMIR) và `manuscript/jamia/main.md` (bản ngắn, nhắm IJMI; kiểm giới hạn: `$PY scripts/build_jamia.py --check`). D95: H1 không bền với lỗi trích xuất và ghép cặp theo B.20 (19 so với 70); câu này phải có trong mọi bản. Còn 81 ô `ext.*` chờ kết quả mở rộng và 32 ô `coauthor.*` chờ HG4.13.

**Cùng ngày, sau kiểm toán lần hai** (PR #19, #21; D96–D98): năm phương án so sánh của RQ3 đã tính (`rq3cmp.*`); tỉ lệ lỗi truy hồi tách theo ngôn ngữ (`rq2.*_vi`, `rq2.*_en`), không dùng số gộp 56,8% cho kết luận về tiếng Việt; Phụ lục 1, 5, 6 đã điền, bảng A6.4–A6.14 dựng lại bằng `scripts/analysis/appendix6_tables.py`. Chưa chạy: kiểm lượng tử Q8_0 (T5.4, 300 câu, cần khoảng 10 GB trống). Chưa nhìn bằng mắt các bảng Phụ lục 6 trong Word.

**Cập nhật 16/12/2026, đêm (D105):** bản dài đã sửa theo phần soát của Hiếu. KHÔNG viết lại câu nào của Abstract (cam kết trong `manuscript/abstract_options.md`). Hình 2: dựng lại A+B và C rồi ghép theo lệnh ghi ở đầu `scripts/analysis/figure1_composite.py`. Muốn đổi câu chữ hoặc định dạng của khóa kết quả: sửa `build_keys` rồi chạy `scripts/analysis/reword_keys.py --put` (không chấm lại). `results_main.py --jobs 6` cần nhiều RAM; khi máy đang chạy việc khác thì các tiến trình con chết và lệnh treo, nên dùng `--jobs 2`.

## 25. Phiên 23–24/12/2026 — nâng cấp phương pháp, bản ngắn IJMI, phiên cue (ĐỌC MỤC NÀY TRƯỚC)

Biên bản đầy đủ (việc đã làm, chất lượng, việc còn dở, việc của tác giả): `review/session_report_2026-12-24.md`. Quyết định: D108–D113.

**Không được làm trước khi đủ điều kiện:**
- Không chấm phần mở rộng (T6.10) trước khi Addendum 7 có trên OSF và đủ 7 tệp của Hiếu. Không mở `data/runs/extension/`, `data/runs/backup_D104/`.
- Không đẩy `render-cue --mode run`: lượt kiểm runner kết luận "fail" (`review/method_upgrade_2026-12-23/cue_runner_review.md`), ba câu GI/EX/EN chưa duyệt, chưa có bản ghi kế hoạch.
- Không trích `cue_design_sim.md`: đã cũ.

**Làm tiếp theo thứ tự:** mục 3 của biên bản, bắt đầu từ việc sửa runner.

**Môi trường:** ổ D gần đầy, ổ C còn khoảng 18 GB: mọi `--basetemp` và tệp nháp đặt trên C (ngược với ghi chú ở §24). Đặt `PYTHONDONTWRITEBYTECODE=1`. Chia bộ test thành các phần chạy song song.

**Khi có 7 tệp của Hiếu:** `$PY scripts/check_extension_received.py` → `$PY extension/resend_incomplete.py --check --out data/runs/extension/raw` → chờ Addendum 7 → T6.10.
