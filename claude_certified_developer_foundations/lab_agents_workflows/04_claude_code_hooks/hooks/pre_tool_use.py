"""PreToolUse hook: chạy TRƯỚC mỗi lần Claude Code dùng Edit / Write / Bash.

Claude Code gửi JSON vào stdin, ví dụ:
  {"hook_event_name": "PreToolUse", "tool_name": "Edit",
   "tool_input": {"file_path": ".../protected/prices.json", ...}, ...}

Hai cách CHẶN:
  1. In JSON có permissionDecision "deny" ra stdout, exit 0  (cách có cấu trúc)
  2. In lý do ra stderr, exit 2                               (cách đơn giản)
Lưu ý: exit 1 (hay mã khác) chỉ là LỖI KHÔNG CHẶN: tool vẫn chạy!
"""
import json
import sys

# Windows mặc định dùng cp1252: in tiếng Việt sẽ crash -> exit 1 -> KHÔNG chặn gì cả!
for stream in (sys.stdin, sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8")

data = json.load(sys.stdin)
tool = data.get("tool_name", "")
args = data.get("tool_input", {})

# Cách 1: quyết định "deny" bằng JSON
if tool in ("Edit", "Write"):
    path = args.get("file_path", "").replace("\\", "/")
    if "/protected/" in path:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": "Thư mục protected/ chỉ con người được sửa. "
                                            "Hãy báo người dùng thay vì sửa file này.",
            }
        }, ensure_ascii=False))
        sys.exit(0)

# Cách 2: exit code 2, lý do đi qua stderr và được đưa lại cho Claude
if tool == "Bash":
    cmd = args.get("command", "")
    if "rm -rf" in cmd or "git push --force" in cmd:
        print(f"Lệnh bị cấm bởi chính sách dự án: {cmd!r}", file=sys.stderr)
        sys.exit(2)

sys.exit(0)  # cho phép
