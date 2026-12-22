"""Bài 4: Chọn tier model. Loại phương án vi phạm ràng buộc, rồi mới lấy cái rẻ nhất.

Chạy:  python 04_tier_selection.py      (số liệu giả lập)
"""
from common import banner

# tier: (USD cho 1.000 yêu cầu, p95 giây, độ đúng theo nhóm)
TIERS = {
    "nhỏ": (1.0, 0.8, {"hỏi giờ mở cửa": 0.99, "đổi trả": 0.93, "tranh chấp": 0.61}),
    "vừa": (6.0, 1.9, {"hỏi giờ mở cửa": 0.99, "đổi trả": 0.97, "tranh chấp": 0.84}),
    "lớn": (14.0, 4.2, {"hỏi giờ mở cửa": 0.99, "đổi trả": 0.98, "tranh chấp": 0.95}),
}
MIX = {"hỏi giờ mở cửa": 0.60, "đổi trả": 0.35, "tranh chấp": 0.05}
FLOOR = 0.92          # chốt TRƯỚC khi chạy eval
MAX_P95 = 2.5         # chỉ áp cho nhóm có khách đang chờ
MAX_COST = 8.0
WAITING = {"hỏi giờ mở cửa", "đổi trả"}   # tranh chấp trả lời qua email


def average(acc):
    return sum(MIX[s] * acc[s] for s in MIX)


def problems(tier):
    cost, p95, acc = TIERS[tier]
    out = [f"chi phí {cost} > {MAX_COST}"] if cost > MAX_COST else []
    out += [f"p95 {p95}s > {MAX_P95}s"] if p95 > MAX_P95 else []
    return out + [f"{s} {a:.0%} < {FLOOR:.0%}" for s, a in acc.items() if a < FLOOR]


def route():
    """Mỗi nhóm lấy tier rẻ nhất đạt ngưỡng của chính nhóm đó."""
    pick = {}
    for seg in MIX:
        ok = [t for t, (_, p95, acc) in TIERS.items()
              if acc[seg] >= FLOOR and (seg not in WAITING or p95 <= MAX_P95)]
        pick[seg] = min(ok, key=lambda t: TIERS[t][0]) if ok else "không tier nào đạt"
    return pick


def main():
    banner("Một tier cho tất cả")
    for t, (_, _, acc) in TIERS.items():
        print(f"   {t}: trung bình {average(acc):.1%}   ", "; ".join(problems(t)) or "ĐẠT")

    banner("Định tuyến theo nhóm")
    pick = route()
    for seg, t in pick.items():
        print(f"   {seg:15} -> {t}")
    if all(t in TIERS for t in pick.values()):
        cost = sum(MIX[s] * TIERS[t][0] for s, t in pick.items())
        print(f"   chi phí: {cost:.2f} USD/1.000 yêu cầu (trần {MAX_COST})")


if __name__ == "__main__":
    main()
