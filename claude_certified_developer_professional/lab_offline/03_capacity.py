"""Bài 3: Ràng buộc nào đang chặn thật sự? Và một tenant ồn ào làm hại ai?

Chạy:  python 03_capacity.py      (các con số giới hạn là ví dụ, không phải hạn mức thật)
"""
from collections import deque

from common import banner

LIMITS = {"RPM": 1_000, "ITPM": 2_000_000, "OTPM": 400_000}


def utilization(rpm, input_tokens, cached_tokens, output_tokens):
    """Token đọc từ cache không tính vào ITPM."""
    return {"RPM": rpm / LIMITS["RPM"],
            "ITPM": rpm * (input_tokens - cached_tokens) / LIMITS["ITPM"],
            "OTPM": rpm * output_tokens / LIMITS["OTPM"]}


def show(name, **load):
    use = utilization(**load)
    binding = max(use, key=use.get)
    print(f"\n   {name}")
    for k, v in use.items():
        print(f"      {k:5}{v:7.0%} {'<-- đang chặn' if k == binding and v > 1 else ''}")


def fifo(jobs, slots):
    return jobs[:slots]


def fair(jobs, slots):
    """Xoay vòng giữa các tenant, mỗi tenant một hàng đợi riêng."""
    queues = {}
    for tenant in jobs:
        queues.setdefault(tenant, deque()).append(tenant)
    served = []
    while len(served) < slots and any(queues.values()):
        for q in queues.values():
            if q and len(served) < slots:
                served.append(q.popleft())
    return served


def main():
    banner("Tìm ràng buộc thật")
    show("Chat ngắn", rpm=1200, input_tokens=500, cached_tokens=0, output_tokens=200)
    show("Hỏi đáp tài liệu dài", rpm=200, input_tokens=20_000, cached_tokens=0, output_tokens=500)
    show("Như trên, cache 18.000 token", rpm=200, input_tokens=20_000,
         cached_tokens=18_000, output_tokens=500)
    show("Sinh báo cáo", rpm=150, input_tokens=3_000, cached_tokens=0, output_tokens=4_000)

    banner("Tenant A đổ 900 job, B và C mỗi bên 20 job, có 100 chỗ")
    jobs = ["A"] * 900 + ["B"] * 20 + ["C"] * 20
    for name, policy in (("một hàng đợi chung", fifo), ("hàng đợi theo tenant", fair)):
        served = policy(jobs, 100)
        print(f"   {name:22}", {t: served.count(t) for t in "ABC"})


if __name__ == "__main__":
    main()
