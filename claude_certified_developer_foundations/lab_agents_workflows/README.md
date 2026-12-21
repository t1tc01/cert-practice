# Lab: Agents và Workflows

## Mảng kiến thức này nói về gì?
Hai lab trước dạy **một lần gọi API** (lab 1) và **ranh giới** quanh lần gọi đó (lab 2). Lab này lên một tầng: khi ứng dụng cần **nhiều lần gọi nối nhau** để hoàn thành một việc, thì **ai điều khiển chuỗi đó**, **chạy ở đâu**, **ràng buộc bằng gì**, và **sửa thế nào khi nó hỏng**.

```
                  ┌─ Ai quyết định bước tiếp theo? ──► Code (workflow)  |  Model (agent)     Bài 1
                  ├─ Chạy ở đâu? ────────────────────► Managed runtime  |  Harness tự host   Bài 1
Nhiều lần gọi ────┼─ Vòng lặp đúng là gì? ───────────► stop_reason + giới hạn cứng          Bài 2
                  ├─ Ép luật bằng gì? ───────────────► Hook (cưỡng chế), không phải prompt   Bài 3, 4
                  └─ Hỏng thì sửa sao? ──────────────► Đọc trace → pattern còn thiếu        Bài 5, 6
```

Ba ý chính:
1. **Đơn giản nhất có thể.** Một lần gọi → workflow → agent. Nhiều tự chủ hơn không bao giờ là mặc định.
2. **Code cưỡng chế, prompt đề nghị.** Việc gì phải xảy ra mỗi lần thì đặt trong code hoặc hook.
3. **Sửa cấu trúc, không sửa triệu chứng.** Tăng `max_turns`, giảm temperature, thêm "hãy cẩn thận" không chữa được pattern còn thiếu.

## Các bài
| Bài | Hướng dẫn | Code | Nội dung |
|---|---|---|---|
| 1 | [01_workflow_vs_agent.md](01_workflow_vs_agent.md) | `01_workflow_vs_agent.py` | Cùng nghiệp vụ hoàn tiền: workflow vs agent; chọn runtime |
| 2 | [02_agent_loop.md](02_agent_loop.md) | `02_agent_loop.py` | Viết tay vòng lặp; vì sao nhìn content[0] là sai |
| 3 | [03_hooks_in_harness.md](03_hooks_in_harness.md) | `03_hooks_in_harness.py` | PreToolUse / PostToolUse / Stop trong harness tự viết |
| 4 | [04_claude_code_hooks/README.md](04_claude_code_hooks/README.md) | `04_claude_code_hooks/` | Hook thật của Claude Code: exit 2, deny, Stop chạy test |
| 5 | [05_diagnose_traces.md](05_diagnose_traces.md) | (bài tập trên giấy) | Đọc 5 trace, gọi tên pattern còn thiếu |
| 6 | [06_fix_patterns.md](06_fix_patterns.md) | `06_fix_patterns.py` | Lỗi actionable + chặn lặp, subagent tóm tắt, memory |

`common.py` chứa `run_agent()`: một harness tự host tối giản (vòng lặp + giới hạn cứng + 3 loại hook) mà các bài 1, 3, 6 dùng lại.

## Cài đặt
```powershell
cd D:\code\cert-practice\claude_certified_developer_foundations\lab_agents_workflows
pip install anthropic
ant auth login   # hoặc: $env:ANTHROPIC_API_KEY = "sk-ant-..."
```
Muốn tập rẻ hơn: `$env:LAB_MODEL = "claude-haiku-5-5"`. Bài 4 không gọi API trực tiếp mà dùng Claude Code bạn đang có.

## Lưu ý
- Mọi "hệ thống" (đơn hàng, file, log, hoàn tiền) đều là dữ liệu giả lập trong bộ nhớ.
- Kết quả của agent có biến thiên. Một lần cách SAI chạy "đúng" không có nghĩa nó an toàn.
