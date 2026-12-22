"""Bài 8: So hai prompt. Bao nhiêu lượt chạy mới tách được khác biệt khỏi nhiễu?

Chạy:  python 08_experiment_design.py
"""
import random

from common import banner

CASES = 50
REPEATS = 1_000   # số lần lặp lại cả thí nghiệm để xem nó hay kết luận sai cỡ nào


def difficulty(rng):
    """Mỗi ca có xác suất đúng riêng: vài ca chắc chắn, nhiều ca chập chờn."""
    return [rng.choice((0.98, 0.9, 0.6, 0.4)) for _ in range(CASES)]


def score(rng, probs, trials):
    return sum(rng.random() < p for p in probs for _ in range(trials)) / (len(probs) * trials)


def wrong_winner_rate(*, lift, trials, paired=True, margin=0.0):
    """Tỷ lệ thí nghiệm tuyên bố SAI: chọn bản kém hơn, hoặc thấy khác biệt khi không có."""
    rng = random.Random(7)
    wrong = undecided = 0
    for _ in range(REPEATS):
        cases = difficulty(rng)
        other = cases if paired else difficulty(rng)
        a = score(rng, cases, trials)
        b = score(rng, [min(1, p + lift) for p in other], trials)
        if abs(b - a) <= margin:
            undecided += 1
        elif lift == 0 or b < a:
            wrong += 1
    return wrong / REPEATS, undecided / REPEATS


def show(label, **kw):
    wrong, undecided = wrong_winner_rate(**kw)
    print(f"   {label:44} kết luận sai {wrong:5.1%}   chưa kết luận {undecided:5.1%}")


def main():
    banner("Hai prompt GIỐNG HỆT nhau. Tuyên bố 'có bản thắng' là sai")
    show("1 lượt/ca, hễ hơn là thắng", lift=0, trials=1)
    show("1 lượt/ca, phải hơn 5 điểm", lift=0, trials=1, margin=0.05)
    show("8 lượt/ca, phải hơn 5 điểm", lift=0, trials=8, margin=0.05)

    banner("Bản B thật sự tốt hơn 8 điểm")
    show("1 lượt/ca, phải hơn 5 điểm", lift=0.08, trials=1, margin=0.05)
    show("8 lượt/ca, phải hơn 5 điểm", lift=0.08, trials=8, margin=0.05)

    banner("Cùng 8 lượt/ca, nhưng A và B chạy trên hai bộ ca KHÁC nhau")
    show("giống hệt nhau, phải hơn 5 điểm", lift=0, trials=8, margin=0.05, paired=False)

    print(f"\n   Chi phí: 1 lượt = {CASES * 2} lần gọi, 8 lượt = {CASES * 2 * 8} lần gọi")


if __name__ == "__main__":
    main()
