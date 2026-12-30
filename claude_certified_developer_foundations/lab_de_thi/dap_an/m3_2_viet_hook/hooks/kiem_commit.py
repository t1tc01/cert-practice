"""Quét key trước khi commit."""
import json
import os
import re
import subprocess
import sys

for s in (sys.stdin, sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8")

try:
    lenh = json.load(sys.stdin).get("tool_input", {}).get("command", "")
except (ValueError, AttributeError):
    print("Hook không đọc được đầu vào nên không cho chạy.", file=sys.stderr)
    sys.exit(2)

if not re.search(r"\bgit\b.*\bcommit\b", lenh):
    sys.exit(0)                         # đường nhanh: việc không liên quan thì thoát trước khi quét

goc = os.environ.get("CLAUDE_PROJECT_DIR", ".")
kq = subprocess.run([sys.executable, os.path.join(goc, "cong_cu", "quet_khoa.py")],
                    capture_output=True, text=True, encoding="utf-8")
if kq.returncode:                       # máy quét thoát 1, còn hook phải thoát 2 mới chặn
    print("Chưa được commit.", kq.stdout or kq.stderr, "Đưa key ra biến môi trường rồi thử lại.",
          file=sys.stderr)
    sys.exit(2)
