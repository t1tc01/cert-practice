"""Stop hook: chạy khi Claude định kết thúc. Test đỏ thì không cho kết thúc.

Đây là "bước xác minh ở cấp harness": không tin câu "Tôi đã sửa xong", mà chạy test thật.

exit 2 + stderr  -> Claude KHÔNG được dừng, nhận nội dung stderr và làm tiếp.
stop_hook_active -> true khi Claude đang tiếp tục VÌ chính hook này; dùng để tránh lặp vô hạn.
"""
import json
import os
import subprocess
import sys

for stream in (sys.stdin, sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8")

data = json.load(sys.stdin)
if data.get("stop_hook_active"):
    sys.exit(0)  # đã đẩy lại một lần rồi, để con người xem tiếp

project = os.environ.get("CLAUDE_PROJECT_DIR", os.path.dirname(os.path.dirname(__file__)))
result = subprocess.run([sys.executable, "-m", "unittest", "-q"], cwd=project,
                        capture_output=True, text=True)
if result.returncode != 0:
    tail = (result.stdout + result.stderr)[-1500:]
    print("Test vẫn đỏ, chưa được kết thúc. Sửa cho test xanh rồi mới dừng.\n" + tail,
          file=sys.stderr)
    sys.exit(2)
sys.exit(0)
