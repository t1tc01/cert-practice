"""PostToolUse hook: chạy SAU khi tool đã chạy xong. Ghi audit log.

Không thể ngăn tool ở đây: tool đã chạy rồi. Dùng cho audit, format code, thông báo.
"""
import json
import os
import sys
from datetime import datetime

sys.stdin.reconfigure(encoding="utf-8")
data = json.load(sys.stdin)
log_path = os.path.join(os.environ.get("CLAUDE_PROJECT_DIR", "."), "audit.log")
with open(log_path, "a", encoding="utf-8") as f:
    f.write(f"{datetime.now().isoformat(timespec='seconds')} "
            f"{data.get('tool_name')} {json.dumps(data.get('tool_input', {}), ensure_ascii=False)}\n")
sys.exit(0)
