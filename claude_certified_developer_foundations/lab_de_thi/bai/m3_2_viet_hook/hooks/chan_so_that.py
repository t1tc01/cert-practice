"""Không cho ghi số điện thoại thật vào du_lieu_mau/."""
import json
import re
import sys

for s in (sys.stdin, sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8")

data = json.load(sys.stdin)
file = data["tool_input"]["file_path"]
noi_dung = data["tool_input"]["content"]

if "/du_lieu_mau/" in file and re.search(r"\b0\d{9}\b", noi_dung):
    print("Có số điện thoại thật trong dữ liệu mẫu.")
    sys.exit(1)
