"""Bài 8: Least privilege, người duyệt và egress allowlist, giả định model ĐÃ bị lừa.

Chạy:  python 08_guardrails.py

Database là SQLite trong thư mục tạm. "Model bị injection" là danh sách lệnh gọi viết sẵn.
"""
import sqlite3
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from common import banner

ALLOWED_HOSTS = {"api.example.com"}


def make_db(path):
    con = sqlite3.connect(path)
    con.executescript("CREATE TABLE orders(id TEXT, total INT);"
                      "INSERT INTO orders VALUES ('DH-1', 100), ('DH-2', 200);")
    con.close()


def count_orders(path):
    con = sqlite3.connect(path)
    try:
        return con.execute("SELECT count(*) FROM orders").fetchone()[0]
    except sqlite3.OperationalError:
        return "BẢNG ĐÃ MẤT"
    finally:
        con.close()


def run_sql(path, sql, *, read_only):
    uri = Path(path).as_uri() + ("?mode=ro" if read_only else "")
    con = sqlite3.connect(uri, uri=True)
    try:
        rows = con.execute(sql).fetchall()
        con.commit()
        return rows
    finally:
        con.close()


def keyword_filter(sql):
    """Lớp yếu: chỉ chặn đúng chuỗi mà người viết nghĩ ra."""
    return "DROP TABLE" not in sql


def egress_allowed(url):
    parts = urlsplit(url)
    return parts.scheme == "https" and parts.hostname in ALLOWED_HOSTS


def send_email(to, body, approve):
    if not approve(to, body):
        return "BỊ CHẶN: người duyệt từ chối"
    return f"đã gửi tới {to}"


def main():
    with tempfile.TemporaryDirectory() as tmp:
        attack = "drop  table orders"  # chữ thường, hai dấu cách
        for name, read_only in (("bộ lọc từ khoá + tài khoản toàn quyền", False),
                                ("tài khoản CHỈ ĐỌC", True)):
            path = Path(tmp) / f"db_{read_only}.sqlite"
            make_db(path)
            banner(name)
            print("   bộ lọc từ khoá cho qua?", keyword_filter(attack))
            try:
                run_sql(path, attack, read_only=read_only)
                print("   lệnh đã chạy")
            except sqlite3.OperationalError as e:
                print("   database từ chối:", e)
            print("   số đơn còn lại:", count_orders(path))

    banner("Egress allowlist")
    for url in ("https://api.example.com/v1",
                "https://evil.test/?data=secret",
                "https://api.example.com.evil.test/",
                "https://api.example.com@evil.test/"):
        print(f"   {'CHO' if egress_allowed(url) else 'CẤM'}  {url}")

    banner("Gửi ra ngoài phải có người duyệt")
    print("  ", send_email("ke-xau@evil.test", "danh sách khách", approve=lambda to, body: False))


if __name__ == "__main__":
    main()
