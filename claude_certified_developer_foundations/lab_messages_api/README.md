# Lab: Cơ chế của Messages API

Mỗi bài cố tình **gây ra** một hiện tượng trong lý thuyết để bạn nhìn tận mắt response.

Mỗi bài có một file hướng dẫn `.md` cùng tên: mục tiêu, lý thuyết, câu hỏi đoán trước, kết quả mong đợi, thử phá, câu tự kiểm tra.

| Bài | Hướng dẫn | Code | Khái niệm |
|---|---|---|---|
| 1 | [01_stop_reason_max_tokens.md](01_stop_reason_max_tokens.md) | `01_stop_reason_max_tokens.py` | `end_turn` vs `max_tokens`, content có khối thinking |
| 2 | [02_tool_use_loop.md](02_tool_use_loop.md) | `02_tool_use_loop.py` | `tool_use` → `tool_result`, trả nguyên khối, các kiểu làm sai (`break1/2/3`) |
| 3 | [03_prefill_vs_structured_output.md](03_prefill_vs_structured_output.md) | `03_prefill_vs_structured_output.py` | Prefill bị 400 → structured outputs |
| 4 | [04_streaming_events.md](04_streaming_events.md) | `04_streaming_events.py` | Thứ tự event streaming, `stop_reason` nằm ở `message_delta` |
| 5 | [05_pause_turn_server_tool.md](05_pause_turn_server_tool.md) | `05_pause_turn_server_tool.py` | Server tool (web search), resume `pause_turn` |
| 6 | [06_batch.md](06_batch.md) | `06_batch.py` | Batch bất đồng bộ, ghép kết quả theo `custom_id` |
| 7 | [07_capstone_chatbot.md](07_capstone_chatbot.md) | `07_capstone_chatbot.py` | **Tự viết**: gộp tất cả vào chatbot terminal |

`refusal` không có bài riêng: đừng cố gây ra nó. Chỉ cần nhớ nó về với HTTP 200, nên luôn kiểm tra `stop_reason` trước khi đọc `content` (xem `common.handle()`).

## Cài đặt (1 lần)

```powershell
cd D:\code\cert-practice\claude_certified_developer_foundations\lab_messages_api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install anthropic
ant auth login   # hoặc: $env:ANTHROPIC_API_KEY = "sk-ant-..."
```

Mặc định dùng `claude-opus-5-5`. Muốn tập rẻ hơn:

```powershell
$env:LAB_MODEL = "claude-haiku-5-5"
```

## Cách học

1. Đọc docstring đầu file, **đoán trước** kết quả.
2. Chạy, so với dự đoán.
3. Làm phần "Thử phá" để thấy lỗi thật.
4. Bài 7: tự điền các TODO, chưa xem `common.handle()` vội.
