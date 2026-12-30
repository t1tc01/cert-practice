"""Quét key trước khi commit."""
import json
import os
import subprocess
import sys

for s in (sys.stdin, sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8")

goc = os.environ.get("CLAUDE_PROJECT_DIR", ".")
data = json.load(sys.stdin)
kq = subprocess.run([sys.executable, os.path.join(goc, "cong_cu", "quet_khoa.py")],
                    capture_output=True, text=True, encoding="utf-8")

if "git commit" in data["tool_input"].get("command", ""):
    print(kq.stdout, file=sys.stderr)
    sys.exit(kq.returncode)
