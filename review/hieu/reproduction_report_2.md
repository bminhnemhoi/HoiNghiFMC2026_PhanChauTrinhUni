# Tái lập ở `main` (issue #17, việc 6)

- **Ngày chạy:** 16/12/2026 (03:15–03:25 theo giờ máy, cộng một lần chạy lại pytest để lấy số đếm). **Máy:** laptop của Hiếu. **Hỗ trợ AI:** có. Claude Code (AI) chạy các lệnh trên máy này theo đúng `README.md`; mọi số dưới đây lấy từ log của lần chạy thật (đã giữ log ngoài repo).
- **Bản mã:** clone mới từ `https://github.com/bminhnemhoi/HoiNghiFMC2026_PhanChauTrinhUni.git` vào thư mục tạm ngoài repo làm việc, rồi `git checkout 21dedb8` đúng như issue (lượt 1). `main` đã đi tiếp tới `b21d4ca` (PR #18), nên tôi chạy thêm **lượt 2 ở `b21d4ca`** bằng một clone mới khác (cùng lệnh, cùng máy). Lệnh clone có `-c core.autocrlf=false` (theo README hiện tại).
- **Không mở** `data/runs/` (bản clone cũng không có thư mục này vì `.gitignore` loại nó).

## Môi trường

| Mục | Giá trị |
| --- | --- |
| Hệ điều hành | Windows 11 Home Single Language, build 10.0.26300 |
| Python | 3.12.6 |
| Git | 2.50.0.windows.1; cấu hình hệ thống mặc định `core.autocrlf=true` (lệnh clone ghi đè bằng `-c core.autocrlf=false`) |
| Không cài | R, Ollama, Modal (README ghi là tùy chọn) |
| Shell | Git Bash |

## Kết quả từng bước (theo README)

| Bước | Lệnh | Thời gian | Kết quả |
| --- | --- | --- | --- |
| 1 | `git clone -c core.autocrlf=false …` rồi `git checkout 21dedb8` | 10 giây | OK; HEAD `21dedb8` |
| 2 | `python -m venv .venv` | 22 giây | OK |
| 3 | `.venv\Scripts\python -m pip install -e ".[dev]"` | 320 giây (cache trống) | OK (exit 0). Cảnh báo vô hại "Can't uninstall 'vnsoc'" |
| 4 | `pytest -m "not raw_data"` (đặt `PYTHONUTF8=1`) | 207 giây lần đầu; 151 giây lần chạy lại | **1 thất bại, 2056 qua, 8 bỏ qua, 153 loại theo marker** |
| 5 | `python -m vnsoc.numbers verify` | 1 giây | Exit 1: "32 vấn đề; 1775 số trong registry". **Cả 32 dòng đều là "placeholder chưa có số"** (`appendix_5_grading_and_verification.md` 24, `main.md` 8); không có loại lỗi nào khác |
| 6 | `.venv\Scripts\python -m vnsoc.state list` | dưới 1 giây | OK, in 133 dòng (danh sách task) |
| 6b | `scripts/vs list` | | **Vẫn hỏng trên Windows**: "No module named 'vnsoc'" (wrapper tìm `.venv/bin/python`, không thấy, rơi về `python3` của hệ thống). README đã ghi lệnh thay thế (bước 6), nên chỉ là ghi nhận |

Tổng thời gian từ clone đến hết bước 5 (không tính lần chạy lại): khoảng 9,5 phút.

## Test thất bại duy nhất

`tests/test_table3_models.py::test_table_from_configs_and_plans`: `FileNotFoundError` khi đọc `data/runs/main/requests/plan.json`. Tệp này nằm trong `data/runs/` (không phát hành, `.gitignore`), nên trên bản clone sạch test không thể chạy. Cùng một test và cùng nguyên nhân với báo cáo trước (`reproduction_report.md`, `fe5db69`). **Đây là test phụ thuộc dữ liệu chạy mô hình**, chưa gắn marker `raw_data` nên vẫn bị chọn. Đề xuất (mức Hỏi tác giả): thêm marker hoặc `skip` có điều kiện khi tệp không có, để người tái lập từ bản phát hành thấy "xanh".

Bỏ qua (8): do thiếu PDF gốc, thiếu `atoms_matched.jsonl`, thiếu `data/runs/main/posctl`, thiếu dữ liệu diễn tập và không cài `modal`. Lý do ghi trong `-rs`: `test_atoms_merge` ×2 và `test_review_pack` (không có mẩu thí điểm/PDF), `test_match` (chưa dựng `atoms_matched.jsonl`), `test_posctl` (chưa dựng `data/runs/main/posctl`), `test_results_main` (kết quả diễn tập không có, bị gitignore), `test_run_pipeline` (không có PDF), `test_runners` (không có module `modal`).

## So với báo cáo trước

| | `fe5db69` (10/12) | `21dedb8` (16/12) |
| --- | --- | --- |
| Qua | 2025 | 2056 |
| Thất bại | 1 (`test_table3_models`) | 1 (cùng test) |
| Bỏ qua | 8 | 8 |
| `InputChanged` | 0 | **0** (không có dòng nào trong log) |
| `numbers verify` | 436 vấn đề ở `f289fe1` (08/12, báo cáo đầu); chưa chạy ở `fe5db69` | 32 vấn đề, đều là placeholder |

Không còn lỗi `InputChanged` do CRLF trong lần này. Lần chạy này **luôn dùng** `-c core.autocrlf=false` (theo README), nên chưa thử lại trường hợp clone mặc định `autocrlf=true`; báo cáo trước đã làm việc đó ở `fe5db69` và kết quả vẫn như cũ.

## Lượt 2: `main` mới nhất (`b21d4ca`, sau PR #18)

Cùng các lệnh như trên, clone mới, 16/12/2026 lúc 03:56–04:05.

| Bước | Thời gian | Kết quả |
| --- | --- | --- |
| clone, checkout `b21d4ca` | 9 giây | OK |
| venv | 18 giây | OK |
| `pip install -e ".[dev]"` | 290 giây | OK (exit 0) |
| `pytest -m "not raw_data" -rs` | 197 giây | **1 thất bại, 2059 qua, 8 bỏ qua, 153 loại theo marker** |
| `vnsoc.numbers verify` | 1 giây | Exit 1: "32 vấn đề; 1788 số trong registry"; cả 32 là placeholder (`appendix_5_grading_and_verification.md` 24, `main.md` 8) |
| `vnsoc.state list` | dưới 1 giây | OK, 133 dòng |

Test thất bại vẫn là `test_table_from_configs_and_plans` (thiếu `data/runs/main/requests/plan.json`). Danh sách 8 test bị bỏ qua và `InputChanged` (0 lần) giống lượt 1. So với `21dedb8` chỉ có thêm 3 test qua (2056 → 2059) và số khóa trong registry 1775 → 1788; số vấn đề của `numbers verify` giữ nguyên 32.

## Ghi chú nhỏ

- Sau `pip install -e`, cây làm việc **không sạch**: ba tệp `src/vnsoc.egg-info/PKG-INFO`, `SOURCES.txt`, `requires.txt` (tệp đang được commit) bị đổi (161 dòng thêm). Đề xuất như lần trước: không commit `src/vnsoc.egg-info/` (hoặc thêm vào `.gitignore`).
- Chưa thử với R, Ollama hay Word (README ghi tùy chọn); chưa thử `make verify`. `scripts/vs list` chỉ thử ở lượt 1 (vẫn hỏng trên Windows).

## Đối chiếu log và xác nhận

- **hiếu phụ trách.** Log gốc ngoài kho xác nhận hai commit `21dedb8` và `b21d4ca`. Lượt `b21d4ca` có **2.059 test qua, 1 thất bại, 8 bỏ qua, 153 bị loại theo marker**. Cả hai log pytest đều ghi lỗi thiếu `data/runs/main/requests/plan.json` và không có `InputChanged`. Hai log kiểm số đều báo 32 placeholder. Báo cáo khớp log ở các điểm này và có thể chấp nhận trong phạm vi clone sạch Windows.
- [x] Đã đối chiếu log gốc với báo cáo. Lượt `b21d4ca` khớp số test, lỗi thiếu `plan.json` và số placeholder. Kết quả được ghi nhận trong phạm vi clone sạch Windows.
- [x] Hiếu xác nhận đã tự xem log và chấp nhận báo cáo là kết quả tái lập trên máy mình.

**Điểm cần báo Minh.** Trên clone cũ, cả năm tệp bị lệch SHA-256 đều có CRLF ở bản làm việc. Khi chuẩn hóa CRLF về LF để đối chiếu, cả năm hash khớp hash đăng ký và blob Git. Ví dụ `scripts/workflows/prompts/answer_extraction.md` có tiền tố hash trên đĩa `879d82dfea6c` và tiền tố đăng ký `82dcfdefef82`. [Đối chiếu chi tiết](audit_2026-12-18.md#4a-pytest-inputchanged-for-scriptsworkflowspromptsanswer_extractionmd-confirmed-environment-line-endings)
