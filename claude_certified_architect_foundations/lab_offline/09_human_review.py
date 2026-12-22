"""Bài 9: 97% chính xác có đủ để bỏ người duyệt? Phân khúc, hiệu chỉnh confidence, lấy mẫu phân tầng.

Chạy:  python 09_human_review.py
"""
import random

from common import banner

random.seed(5)
#             loại tài liệu: (số lượng, tỷ lệ đúng, confidence model tự báo)
SEGMENTS = {"hoá đơn in": (9_000, 0.99, 0.97), "biên lai": (800, 0.93, 0.95),
            "viết tay": (200, 0.60, 0.94)}


def make():
    rows = []
    for seg, (n, acc, conf) in SEGMENTS.items():
        for _ in range(n):
            ok = random.random() < acc
            c = min(0.999, max(0.5, random.gauss(conf if ok else conf - 0.08, 0.03)))
            rows.append({"seg": seg, "ok": ok, "conf": c})
    return rows


def acc(rows):
    return sum(r["ok"] for r in rows) / len(rows)


def threshold_for(rows, target):
    """Ngưỡng thấp nhất mà phần vượt ngưỡng đạt độ chính xác mục tiêu, trên tập có nhãn."""
    for t in [x / 100 for x in range(50, 100)]:
        kept = [r for r in rows if r["conf"] >= t]
        if len(kept) >= 20 and acc(kept) >= target:
            return t, len(kept) / len(rows)
    return None, 0.0


def main():
    rows = make()
    banner("Độ chính xác")
    print(f"   gộp: {acc(rows):.1%}")
    for seg in SEGMENTS:
        part = [r for r in rows if r["seg"] == seg]
        print(f"   {seg:11} {acc(part):.1%}  (confidence trung bình tự báo "
              f"{sum(r['conf'] for r in part) / len(part):.0%})")

    banner("Ngưỡng để đạt 99%, tính riêng từng loại")
    for seg in SEGMENTS:
        t, share = threshold_for([r for r in rows if r["seg"] == seg], 0.99)
        print(f"   {seg:11}", f"tự động khi confidence >= {t:.2f} ({share:.0%} số ca)" if t
              else "không ngưỡng nào đạt -> người duyệt hết")

    banner("Lấy 300 ca đã tự động để kiểm tra định kỳ")
    auto = [r for r in rows if r["conf"] >= 0.90]
    simple = random.sample(auto, 300)
    print("   ngẫu nhiên đơn giản:", {s: sum(r["seg"] == s for r in simple) for s in SEGMENTS})
    strat = {s: random.sample(p, min(100, len(p)))
             for s in SEGMENTS for p in [[r for r in auto if r["seg"] == s]]}
    print("   phân tầng          :", {s: len(p) for s, p in strat.items()})
    print("   tỷ lệ lỗi thấy được:", {s: f"{1 - acc(p):.0%}" for s, p in strat.items()})


if __name__ == "__main__":
    main()
