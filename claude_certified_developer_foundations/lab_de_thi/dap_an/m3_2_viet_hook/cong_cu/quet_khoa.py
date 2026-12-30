"""Máy quét key có sẵn. Tìm KHOA-xxxxxxxx trong cho_commit/. Thoát 1 nếu thấy, 0 nếu sạch.

Bản thật mất khoảng 4 giây. Bản này chạy ngay, và ghi một dòng vào quet.log mỗi lần được gọi.
"""
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
goc = Path(__file__).resolve().parent.parent
with open(goc / "quet.log", "a", encoding="utf-8") as f:
    f.write("đã quét\n")

thay = [p.name for p in sorted((goc / "cho_commit").glob("*"))
        if re.search(r"KHOA-[0-9A-Z]{8}", p.read_text(encoding="utf-8"))]
if thay:
    print("Thấy key trong:", ", ".join(thay))
    sys.exit(1)
