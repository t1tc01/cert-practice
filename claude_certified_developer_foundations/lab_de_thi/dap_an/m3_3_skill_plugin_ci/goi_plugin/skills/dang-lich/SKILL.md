---
name: dang-lich
description: Đăng lịch chiếu phim của một ngày lên trang web của rạp
argument-hint: "[ngày, ví dụ 2026-12-31]"
disable-model-invocation: true
allowed-tools: Bash(python cong_cu/dang_lich.py *)
disallowed-tools: Edit, Write
---
1. Chạy `python cong_cu/dang_lich.py $ARGUMENTS`.
2. Mở trang lịch, xem ngày vừa đăng đã hiện chưa.
