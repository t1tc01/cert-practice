"""Bài 9: Judge lệch theo kiểu nào thì sửa theo kiểu đó.

Chạy:  python 09_judge_bias.py
"""
import random

from common import banner

random.seed(3)


def pairs(n=600):
    """Mỗi cặp: chất lượng thật và độ dài của hai câu trả lời X, Y."""
    return [((random.gauss(0, 1), random.randint(50, 400)), (random.gauss(0, 1), random.randint(50, 400)))
            for _ in range(n)]


def judge(first, second, *, position=0.0, verbosity=0.0):
    """Trả về 0 nếu chọn câu đứng trước. Thiên vị cộng thẳng vào điểm."""
    a = first[0] + position + verbosity * first[1] / 100
    b = second[0] + verbosity * second[1] / 100
    return 0 if a >= b else 1


def single_order(data, **bias):
    return [judge(x, y, **bias) for x, y in data]


def both_orders(data, **bias):
    """Chấm hai thứ tự, chỉ nhận khi nhất quán."""
    out = []
    for x, y in data:
        one, two = judge(x, y, **bias), 1 - judge(y, x, **bias)
        out.append(one if one == two else None)
    return out


def summary(data, verdicts):
    truth = [0 if x[0] >= y[0] else 1 for x, y in data]
    kept = [(v, t, d) for v, t, d in zip(verdicts, truth, data) if v is not None]
    agree = sum(v == t for v, t, _ in kept) / len(kept)
    longer = sum(d[v][1] >= d[1 - v][1] for v, _, d in kept) / len(kept)
    first = sum(v == 0 for v, _, _ in kept) / len(kept)
    return (f"đúng với người {agree:4.0%} | chọn câu đứng trước {first:4.0%} | "
            f"chọn câu dài hơn {longer:4.0%} | bỏ lửng {1 - len(kept) / len(data):4.0%}")


def main():
    data = pairs()
    banner("Judge thiên vị VỊ TRÍ")
    print("   một thứ tự       ", summary(data, single_order(data, position=1.2)))
    print("   hai thứ tự       ", summary(data, both_orders(data, position=1.2)))

    banner("Judge thiên vị ĐỘ DÀI")
    print("   một thứ tự       ", summary(data, single_order(data, verbosity=0.8)))
    print("   hai thứ tự       ", summary(data, both_orders(data, verbosity=0.8)))
    print("   rubric theo nội dung", summary(data, single_order(data, verbosity=0.1)))


if __name__ == "__main__":
    main()
