"""Bài 5: Mô phỏng prompt caching: khớp prefix, TTL, độ dài tối thiểu, chi phí.

Chạy:  python 05_cache_simulator.py

Mô hình đơn giản hoá: mỗi request là danh sách khối (nội dung, số token) và một breakpoint.
Hệ số giá so với input thường: ghi 1,25 (TTL 5 phút), đọc 0,1. Một số model có hệ số đọc thấp hơn.
Không mô phỏng lookback 20 khối và nhiều breakpoint.
"""
from common import banner

WRITE, READ = 1.25, 0.10


class Cache:
    def __init__(self, ttl=300, minimum=1024):
        self.ttl, self.minimum, self.entries = ttl, minimum, {}

    def request(self, blocks, breakpoint_at, now):
        """breakpoint_at = số khối đầu tiên muốn cache. Trả về (cách xử lý, chi phí quy đổi)."""
        prefix = tuple(text for text, _ in blocks[:breakpoint_at])
        cached = sum(n for _, n in blocks[:breakpoint_at])
        rest = sum(n for _, n in blocks[breakpoint_at:])
        if cached < self.minimum:
            return "quá ngắn, ÂM THẦM không cache", cached + rest
        hit = self.entries.get(prefix, -1) >= now
        self.entries[prefix] = now + self.ttl  # ghi mới hoặc làm mới thời gian sống
        return ("ĐỌC cache", cached * READ + rest) if hit else ("GHI cache", cached * WRITE + rest)


def simulate(title, make_blocks, breakpoint_at, times, minimum=1024):
    banner(title)
    cache, total, plain = Cache(minimum=minimum), 0, 0
    for i, now in enumerate(times):
        blocks = make_blocks(i)
        how, cost = cache.request(blocks, breakpoint_at, now)
        total += cost
        plain += sum(n for _, n in blocks)
        print(f"   t={now:4}s  {how:30} chi phí {cost:8.0f}")
    print(f"   Tổng {total:.0f} so với không cache {plain} -> {total / plain:.0%}")
    return total / plain


def main():
    times = [0, 60, 120, 180, 240]
    simulate("SAI: thời gian nằm ĐẦU prompt",
             lambda i: [(f"Bây giờ 14:0{i}", 10), ("quy tắc + tài liệu", 8000), (f"câu hỏi {i}", 50)],
             2, times)
    simulate("ĐÚNG: thời gian nằm SAU breakpoint",
             lambda i: [("quy tắc + tài liệu", 8000), (f"Bây giờ 14:0{i}. Câu hỏi {i}", 60)],
             1, times)
    simulate("Khoảng cách 10 phút, TTL 5 phút: lần nào cũng hết hạn",
             lambda i: [("quy tắc + tài liệu", 8000), (f"câu hỏi {i}", 60)], 1, [0, 600, 1200])
    simulate("Prompt dưới độ dài tối thiểu",
             lambda i: [("quy tắc ngắn", 400), (f"câu hỏi {i}", 60)], 1, times)


if __name__ == "__main__":
    main()
