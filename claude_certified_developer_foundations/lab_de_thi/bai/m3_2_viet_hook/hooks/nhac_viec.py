"""Còn việc dở trong viec.md thì chưa cho Claude dừng."""
import json
import os
import sys
from pathlib import Path

for s in (sys.stdin, sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8")

data = json.load(sys.stdin)
viec = Path(os.environ.get("CLAUDE_PROJECT_DIR", "."), "viec.md")
con = [d for d in viec.read_text(encoding="utf-8").splitlines() if d.startswith("- [ ]")]
if con:
    print("Đây là lần nhắc cuối. Còn việc chưa xong:", *con, sep="\n", file=sys.stderr)
    sys.exit(2)
