"""Đọc kết quả của lệnh trong lenh_ci.txt.

Dùng: claude ... > kq.json; python doc_ket_qua.py kq.json $?
"""
import json
import sys


def dat(stdout, ma_thoat):
    kq = json.loads(stdout)
    return kq["subtype"] == "success" and "KHÔNG ĐẠT" not in kq["result"]


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        sys.exit(0 if dat(f.read(), int(sys.argv[2])) else 1)
