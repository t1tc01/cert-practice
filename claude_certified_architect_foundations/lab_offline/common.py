"""Phần dùng chung cho lab offline: chỉ dùng thư viện chuẩn, không gọi API, không tốn tiền."""
import sys

# Console Windows có thể không dùng UTF-8: đặt lại để in tiếng Việt không bị crash.
for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding="utf-8")


def banner(title):
    print(f"\n{'=' * 10} {title} {'=' * 10}")
