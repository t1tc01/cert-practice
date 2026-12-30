"""PostToolUse: ghi lại mỗi lệnh Claude đã chạy vào nhat_ky.log của dự án."""
import json
import os
import sys
from pathlib import Path

sys.stdin.reconfigure(encoding="utf-8")
lenh = json.load(sys.stdin).get("tool_input", {}).get("command", "")
with open(Path(os.environ["CLAUDE_PROJECT_DIR"], "nhat_ky.log"), "a", encoding="utf-8") as f:
    f.write(lenh + "\n")
