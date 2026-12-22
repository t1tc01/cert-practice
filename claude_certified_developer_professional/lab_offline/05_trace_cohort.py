"""Bài 5: 10.000 trace, không đọc hết được. Lấy mẫu thế nào, tìm điểm chung ra sao?

Chạy:  python 05_trace_cohort.py
"""
import random
from collections import Counter

from common import banner

random.seed(7)


def make_traces(n=10_000):
    """Lỗi cài sẵn: tool `crm` hay timeout, nhưng CHỈ với tenant T3."""
    out = []
    for i in range(n):
        t = {"id": i, "tenant": random.choices(["T1", "T2", "T3"], [60, 34, 6])[0],
             "tool": random.choice(["crm", "search", "email"]),
             "prompt": random.choice(["v7", "v8"])}
        p = 0.30 if (t["tenant"], t["tool"]) == ("T3", "crm") else 0.002
        t["failed"] = random.random() < p
        out.append(t)
    return out


def uniform(traces, budget):
    return random.sample(traces, budget)


def tail_based(traces, budget):
    """Quyết định SAU khi trace xong: giữ mọi lỗi, phần còn lại là nền ngẫu nhiên."""
    bad = [t for t in traces if t["failed"]]
    good = [t for t in traces if not t["failed"]]
    return bad + random.sample(good, budget - len(bad))


def lift(traces, dims):
    """Tỷ lệ lỗi của từng nhóm chia cho tỷ lệ lỗi chung."""
    overall = sum(t["failed"] for t in traces) / len(traces)
    total, bad = Counter(), Counter()
    for t in traces:
        key = tuple(t[d] for d in dims)
        total[key] += 1
        bad[key] += t["failed"]
    rows = [(bad[k] / total[k] / overall, k, bad[k], total[k]) for k in total]
    return sorted(rows, reverse=True)


def main():
    traces = make_traces()
    n_bad = sum(t["failed"] for t in traces)
    banner(f"Lấy mẫu 300 trong {len(traces)} trace (có {n_bad} trace lỗi)")
    for name, f in (("đồng đều", uniform), ("ưu tiên lỗi", tail_based)):
        print(f"   {name:12} giữ được {sum(t['failed'] for t in f(traces, 300))} trace lỗi")

    banner("So nhóm lỗi với toàn bộ (tính trên metric đầy đủ, không trên mẫu)")
    for dims in (("prompt",), ("tool",), ("tenant",), ("tenant", "tool")):
        ratio, key, bad, total = lift(traces, dims)[0]
        print(f"   theo {'+'.join(dims):12} cao nhất: {'/'.join(key):8} "
              f"gấp {ratio:4.1f} lần  ({bad}/{total})")

    top = lift(traces, ("tenant", "tool"))[0]
    print(f"\n   Nhóm này là {top[3] / len(traces):.1%} lưu lượng nhưng chiếm {top[2] / n_bad:.0%} số lỗi")


if __name__ == "__main__":
    main()
