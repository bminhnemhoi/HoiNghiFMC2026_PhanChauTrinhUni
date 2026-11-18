# HG4.12 — Chuẩn bị máy trước chạy chính (việc của bạn, ~15 phút)

Lý do: ổ D: chỉ còn 1,1 GB (đo 18/11/2026); hội đồng M2 yêu cầu ≥ 15 GB trống trước P5. Ollama của máy đã tự nâng
0.40.8 → 0.40.16 (lần thứ ba); bản đăng ký mới ghim 0.40.16, runner sẽ DỪNG nếu phiên bản lại đổi giữa lúc chạy.

## 1. Lấy lại chỗ trên ổ D: (≈ 16 GB)

Thư mục `D:\ollama\models` (30 GB) có các mô hình KHÔNG thuộc đề tài. Nếu bạn không dùng chúng cho dự án khác, xóa
bằng lệnh của Ollama (tải lại được bất cứ lúc nào). Mở **PowerShell** và dán:

```powershell
$env:OLLAMA_HOST = "127.0.0.1:11435"
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" rm qwen3.5:2b qwen3.5:4b qwen2.5:1.5b-instruct qwen2.5:3b-instruct llama3.2:3b llama3.1:8b
```

TUYỆT ĐỐI giữ: `qwen3:8b`, `sailor2:8b`, `vistral-7b-chat-vnsoc`, `hf.co/uonlp/Vistral-7B-Chat-gguf:Q4_0`, `bge-m3`.
(`llama3.1:8b` đã bị loại khỏi thiết kế theo D60.) Nếu vẫn chưa đủ 15 GB, dọn thêm thư mục khác của bạn trên D:.

## 2. Tắt tự cập nhật Ollama

- Chuột phải biểu tượng Ollama ở khay đồng hồ → **Quit Ollama**.
- Ctrl+Shift+Esc → **Startup apps** → Ollama → **Disable**.
- Máy chủ của đề tài vẫn chạy bằng `powershell -ExecutionPolicy Bypass -File scripts\ollama_d.ps1` (Claude bật khi cần).

## 3. Giữ máy chạy liên tục trong lúc chạy chính

- Settings → Windows Update → **Pause updates** (2 tuần).
- Settings → System → Power → Screen and sleep: **Never** khi cắm sạc; luôn cắm sạc.

## 4. Báo xong

Gõ trong Claude Code: `XONG HG4.12 <số GB trống trên D:>`
