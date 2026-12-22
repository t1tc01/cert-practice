"""Bài 7: Judge bị position bias, và cổng CI bị số trung bình che mắt.

Chạy:  python 07_judge_gate.py
"""
import random

from common import banner

random.seed(3)


def make_pairs(n=400):
    """Mỗi cặp: người chấm bản mới hay bản cũ tốt hơn (nhãn chuẩn)."""
    return [random.choice(["mới", "cũ"]) for _ in range(n)]


def judge(truth, first, second, bias=0.7):
    """Judge giả: 70% số lần chọn luôn bản đứng trước, còn lại chấm đúng."""
    return first if random.random() < bias else truth


def fixed_order(truth):
    return judge(truth, "mới", "cũ")


def swapped(truth):
    """Chấm hai lần, đảo thứ tự. Không nhất quán thì coi là hoà."""
    a, b = judge(truth, "mới", "cũ"), judge(truth, "cũ", "mới")
    return a if a == b else "hoà"


def kappa(xs, ys):
    n, labels = len(xs), set(xs) | set(ys)
    po = sum(x == y for x, y in zip(xs, ys)) / n
    pe = sum((xs.count(c) / n) * (ys.count(c) / n) for c in labels)
    return po, (po - pe) / (1 - pe)


BASE = {"hoàn tiền": (0.92, 700), "giao hàng": (0.90, 250), "khiếu nại pháp lý": (0.90, 50)}
CAND = {"hoàn tiền": (0.95, 700), "giao hàng": (0.92, 250), "khiếu nại pháp lý": (0.70, 50)}


def mean(scores):
    return sum(s * n for s, n in scores.values()) / sum(n for _, n in scores.values())


def main():
    truth = make_pairs()
    banner("Judge so với người (400 cặp, bản mới luôn đứng trước)")
    verdicts = [fixed_order(t) for t in truth]
    po, k = kappa(verdicts, truth)
    print(f"   người chọn bản mới: {truth.count('mới') / 400:.0%}")
    print(f"   judge chọn bản mới: {verdicts.count('mới') / 400:.0%}   <-- cổng nào cũng qua")
    print(f"   đồng ý {po:.0%}, kappa {k:.2f}")

    banner("Đảo thứ tự, chấm hai lần")
    verdicts = [swapped(t) for t in truth]
    decided = [(v, t) for v, t in zip(verdicts, truth) if v != "hoà"]
    po, k = kappa(*map(list, zip(*decided)))
    print(f"   hoà (judge tự mâu thuẫn): {verdicts.count('hoà') / 400:.0%}   <-- lộ ra judge yếu")
    print(f"   trên phần còn lại: đồng ý {po:.0%}, kappa {k:.2f}")

    banner("Cổng CI: trung bình hay từng slice?")
    print(f"   trung bình: {mean(BASE):.1%} -> {mean(CAND):.1%}  =>",
          "QUA" if mean(CAND) >= mean(BASE) else "CHẶN")
    failed = [s for s in BASE if CAND[s][0] < BASE[s][0] - 0.02]
    print(f"   từng slice (không tụt quá 2 điểm): {'CHẶN vì ' + ', '.join(failed) if failed else 'QUA'}")


if __name__ == "__main__":
    main()
