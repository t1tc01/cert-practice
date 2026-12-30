"""Còn việc dở trong viec.md thì chưa cho Claude dừng."""
import json
import os
import sys
from pathlib import Path

for s in (sys.stdin, sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8")

if json.load(sys.stdin).get("stop_hook_active"):
    # Claude đang chạy tiếp vì chính hook này. Đã nhắc rồi, cho dừng
    sys.exit(0)

viec = Path(os.environ.get("CLAUDE_PROJECT_DIR", "."), "viec.md")
chu = viec.read_text(encoding="utf-8") if viec.exists() else ""
con = [d for d in chu.splitlines() if d.startswith("- [ ]")]
if con:
    print("Còn việc chưa xong:", *con, sep="\n", file=sys.stderr)
    sys.exit(2)
