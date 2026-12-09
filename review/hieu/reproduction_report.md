# Issue #3: Tái lập trên máy khác (cài đặt và chạy test)

- **Ngày chạy:** 08/12/2026. **Máy:** laptop của Hiếu. Lệnh do Claude Code (AI) thực thi trên máy này theo đúng `README.md`; mọi số dưới đây lấy từ log của lần chạy thật.
- **Bản mã:** hai bản clone mới từ `https://github.com/bminhnemhoi/HoiNghiFMC2026_PhanChauTrinhUni.git`, vào thư mục tạm ngoài repo làm việc (nên không có tệp nào chưa phát hành):
  - clone mặc định: commit `f289fe1` (HEAD của `main` lúc 00:12 ngày 08/12); mọi số ở bảng "Kết quả từng bước" lấy từ bản này;
  - clone với `-c core.autocrlf=false`, làm sau đó trong ngày: commit `eb3872c` (HEAD của `main` lúc 22:39). Giữa hai commit, mã và test có đổi (27 tệp), nên số test của hai bản không so trực tiếp được từng con; phần so sánh CRLF bên dưới dựa trên hash của 15 tệp đăng ký, không dựa trên chênh số test.
- **Không mở** `data/runs/` (bản clone cũng không có thư mục này vì `.gitignore` loại nó).

## Môi trường

| Mục | Giá trị |
| --- | --- |
| Hệ điều hành | Windows 11 Home Single Language, build 10.0.26300 |
| Python | 3.12.6 (64-bit, MSC v.1940) |
| Git | 2.50.0.windows.1, cấu hình hệ thống mặc định `core.autocrlf=true` |
| Không cài | R, Ollama (README ghi là tùy chọn; các bước dưới không cần) |
| Shell | Git Bash (lệnh trong README là cú pháp bash) |

## Kết quả từng bước (theo README)

| Bước | Lệnh | Thời gian | Kết quả |
| --- | --- | --- | --- |
| 1 | `git clone …` | 11 giây (lần 2: 113 giây, do mạng) | OK; cây làm việc 214 MB, `.git` 32 MB |
| 2 | `python -m venv .venv` | ~20 giây | OK |
| 3 | `pip install -e ".[dev]"` | 335 giây (cache trống) | OK (exit 0). Có cảnh báo vô hại "Can't uninstall 'vnsoc'" vì `src/vnsoc.egg-info/` đang được commit (xem đề xuất 4) |
| 4 | `pytest -m "not raw_data"` | 172 giây | **Không xanh: 1984 qua, 2 thất bại, 14 lỗi**, 8 bỏ qua, 147 loại theo marker |
| 5 | `python -m vnsoc.numbers verify` | 1 giây | Exit 1: "436 vấn đề; 879 số trong registry". **Cả 436 dòng đều là "placeholder chưa có số"** (main.md 240, abstract_options.md 71, appendix 6: 68, appendix 5: 56, appendix 1: 1), đúng như issue dự kiến; không có loại lỗi nào khác |
| 6 | `scripts/vs list` | | **Hỏng trên Windows:** wrapper chỉ tìm `.venv/bin/python`, rơi về `python3` của hệ thống (không có gói `vnsoc`) → `No module named 'vnsoc'`. Lệnh thay thế chạy được: `.venv\Scripts\python -m vnsoc.state list` |

Tổng thời gian từ clone đến hết bước 5: khoảng 10 phút.

## Nguyên nhân 16 test thất bại/lỗi

### (a) 15/16: xuống dòng CRLF trên Windows làm lệch hash của tệp đăng ký trước

Thông báo lỗi giống nhau ở 15 test (gồm `tests/test_analysis_m2_frame.py` ×9, `tests/test_build_supplement.py` ×5, `tests/test_posctl.py` ×1):

```
vnsoc.run.engine.InputChanged: scripts/workflows/prompts/answer_extraction.md: SHA-256 879d82dfea6c khác giá trị đăng ký 82dcfdefef82 (configs/registered_inputs.yaml)
```

Chẩn đoán đã kiểm bằng hash, **không có tệp nào bị sửa**:

| Bản của `scripts/workflows/prompts/answer_extraction.md` | SHA-256 (16 ký tự đầu) |
| --- | --- |
| Giá trị đăng ký trong `configs/registered_inputs.yaml` | `82dcfdefef8214d8` |
| Blob trong Git (`git show HEAD:…`) | `82dcfdefef8214d8` (khớp đăng ký) |
| Blob đổi LF → CRLF | `879d82dfea6ce9e3` |
| Tệp checkout trên Windows (clone mới, và cả bản làm việc của Hiếu) | `879d82dfea6ce9e3` |

Git for Windows mặc định `core.autocrlf=true`, còn repo không có `.gitattributes`, nên khi checkout Git đổi LF thành CRLF. So 15 tệp đăng ký có trong repo:

| Cách clone | Tệp đăng ký lệch hash | Tệp `data/frozen` lệch (5 tệp có trong repo) | pytest |
| --- | --- | --- | --- |
| Mặc định (`autocrlf=true`), `f289fe1` | **5**: `answer_extraction.md`, `configs/gtfeng.yaml`, `src/vnsoc/analysis/gtfeng.py`, `configs/posctl.yaml`, `src/vnsoc/analysis/posctl.py` | 0 | 1984 qua, 2 thất bại, 14 lỗi |
| `git clone -c core.autocrlf=false`, `eb3872c` | **0** | 0 | **2025 qua, 1 thất bại**, 8 bỏ qua |

Trên `eb3872c`, `numbers verify` cho 440 dòng (đều "placeholder chưa có số") và 885 số trong registry (so với 436/879 trên `f289fe1`; chưa tìm hiểu chênh lệch đến từ đâu).

Ý nghĩa ngoài test (suy luận, chưa chạy pipeline thật): kiểm tra hash nằm trong mã (`vnsoc.run.engine`), và Methods viết "the runners refuse requests … from files whose hashes differ from the registered ones". Vì vậy người tái lập dùng Windows với Git mặc định nhiều khả năng sẽ bị dừng với `InputChanged` ở những bước kiểm 5 tệp trên (khung phân tích M2, supplement, positive control, GT-FENG, prompt tách đáp án), dù mã hoàn toàn đúng.

**Cảnh báo khi sửa:** repo đang trộn kiểu xuống dòng ngay trong blob (`git ls-files --eol`: 1309 tệp lưu CRLF, 895 tệp LF, 18 tệp lẫn cả hai). Trong 15 tệp đăng ký, 10 tệp lưu CRLF (hash đăng ký tính trên CRLF, ví dụ `src/vnsoc/grade.py`, `src/vnsoc/normalize_vi.py`, `data/interim/runset_v1.json`) và 5 tệp lưu LF. Vì vậy **không được** dùng cách sửa phổ biến `* text=auto eol=lf` kèm `git add --renormalize`: cách đó đổi blob của hơn 1300 tệp, làm lệch hash của 10 tệp đăng ký và phá tính đăng ký trước.

### (b) 1/16: test cần tệp không phát hành

`tests/test_table3_models.py::test_table_from_configs_and_plans` đọc `data/runs/main/requests/plan.json`. Thư mục `data/runs/` bị `.gitignore` loại (`.gitignore:8`), nên người ngoài nhóm luôn gặp `FileNotFoundError`.

## Đề xuất (tác giả chính quyết định)

1. **An toàn nhất, không đổi blob nào:** thêm `.gitattributes` ở gốc repo với một dòng `* -text`. Git sẽ không bao giờ đổi xuống dòng khi checkout, nên tệp trên mọi hệ điều hành giống từng byte với blob và hash đăng ký giữ nguyên. Người đã clone trên Windows cần clone lại một lần. (Cách checkout lại tại chỗ chưa được kiểm, vì hook của dự án chặn `git reset --hard`.) Nên kiểm lại bằng `pytest` trên một bản clone Windows mới trước khi gộp.
2. **README (đã làm trong PR này):** mục *Getting started* thêm `git clone -c core.autocrlf=false` kèm lý do (đã kiểm: 0 tệp đăng ký lệch, 2025 test qua), và lệnh PowerShell tương đương cho Windows (`.venv\Scripts\python`, `$env:PYTHONUTF8 = "1"`, `.venv\Scripts\python -m vnsoc.state list`; lệnh cuối đã chạy thử được). Sửa cả `README.md` và `README.vi.md`.
3. **Test:** đánh dấu `test_table_from_configs_and_plans` bằng `pytest.mark.raw_data` (hoặc `skipif` khi thiếu `plan.json`), để `pytest -m "not raw_data"` xanh với người ngoài nhóm.
4. **Vệ sinh repo:** bỏ theo dõi `src/vnsoc.egg-info/` (`git rm -r --cached src/vnsoc.egg-info`) và thêm `*.egg-info/` vào `.gitignore`.
5. **Wrapper `scripts/vs`:** ngoài `.venv/bin/python`, tìm thêm `.venv/Scripts/python.exe` để chạy được trên Windows.
6. **Thông tin cũ trong README** (người ngoài nhóm sẽ thấy mâu thuẫn với bản thảo): "Task tracker: 32 of 98 tasks done"; sơ đồ ghi 4 mô hình "Qwen3 · Llama 3.1 · Sailor2 · Vistral" (Llama đã bị cắt theo DR6); "Budget: … no paid API was used" (nay có nhánh Claude qua Batch API và GPU thuê trên Modal); bảng *Roadmap* và *Current status* dừng ở tháng 9–10. Phần này thuộc quyết định nội dung nên tôi không sửa.

## Bình luận đề xuất cho issue #3

> Tái lập ngày 08/12/2026 trên Windows 11 (build 26300), Python 3.12.6, Git 2.50 (`autocrlf=true` mặc định), commit `f289fe1`; khoảng 10 phút (pip 335 giây, pytest 172 giây).
> - `pytest -m "not raw_data"`: **1984 qua, 2 thất bại, 14 lỗi**. 15/16 do CRLF: Git for Windows đổi LF → CRLF, 5 tệp đăng ký lệch SHA-256 → `InputChanged`. Tệp không hề bị sửa (blob khớp đăng ký). Clone với `-c core.autocrlf=false` (commit mới hơn, `eb3872c`): 0 tệp đăng ký lệch, **2025 qua, 1 thất bại**. Test còn lại cần `data/runs/main/requests/plan.json` (không phát hành).
> - `vnsoc.numbers verify`: 436 dòng, đều là "placeholder chưa có số" (đúng dự kiến).
> - `scripts/vs list` hỏng trên Windows (wrapper chỉ tìm `.venv/bin/python`).
> - Lưu ý khi sửa: repo trộn CRLF/LF trong blob (1309/895), nên **đừng** renormalize sang LF (sẽ đổi hash 10 tệp đăng ký). Đề xuất `.gitattributes` với `* -text`. Chi tiết: `review/hieu/reproduction_report.md`; PR kèm sửa README cho Windows.
