"""Đọc kết quả của lệnh trong lenh_ci.txt.

Dùng: claude ... > kq.json; python doc_ket_qua.py kq.json $?
"""
import json
import sys


def dat(stdout, ma_thoat):
    try:
        kq = json.loads(stdout)
    except ValueError:                  # có lỗi in ra chữ thường, không phải JSON
        return False
    if ma_thoat != 0 or kq.get("is_error"):     # lỗi API: is_error là true mà subtype vẫn "success"
        return False
    # Claude từ chối thì không có structured_output. Thiếu phán quyết cũng là không đạt
    return (kq.get("structured_output") or {}).get("dat") is True


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        sys.exit(0 if dat(f.read(), int(sys.argv[2])) else 1)
