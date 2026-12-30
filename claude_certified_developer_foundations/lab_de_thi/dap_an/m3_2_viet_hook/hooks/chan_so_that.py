"""Không cho ghi số điện thoại thật vào du_lieu_mau/."""
import json
import re
import sys

for s in (sys.stdin, sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8")


def chan(ly_do):
    print(ly_do, file=sys.stderr)       # Claude đọc stderr, không đọc stdout
    sys.exit(2)                         # 2 là chặn. Mã 1 chỉ là "hook bị lỗi", file vẫn được ghi


try:
    vao = json.load(sys.stdin).get("tool_input", {})
except (ValueError, AttributeError):
    chan("Hook không đọc được đầu vào nên không cho ghi.")

file = vao.get("file_path", "").replace("\\", "/")          # trên Windows đường dẫn dùng dấu \
noi_dung = vao.get("content") or vao.get("new_string") or ""    # Write và Edit đặt tên khác nhau

if "/du_lieu_mau/" in file and re.search(r"\b0\d{9}\b", noi_dung):
    chan("Có số điện thoại thật trong du_lieu_mau/. Hãy dùng số giả dạng 0900-000-xxx.")
