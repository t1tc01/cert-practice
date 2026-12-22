"""Bài 4: Xác thực LLM-as-judge, và kiểm thử agent bằng trace.

Chạy:  python 04_judge_and_trace.py

"Judge" ở đây là hàm giả lập có bias biết trước (thích câu dài) cộng nhiễu ngẫu nhiên.
Nhờ biết trước bias, bạn thấy rõ lấy trung bình không khử được nó.
"""
import random
import statistics

from common import banner


def kappa(a, b):
    """Cohen's kappa cho hai danh sách nhãn: mức đồng thuận sau khi trừ phần may rủi."""
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    expected = sum((a.count(l) / n) * (b.count(l) / n) for l in set(a) | set(b))
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)


def biased_judge(quality, length, rng):
    """Điểm = chất lượng thật + 1,5 nếu câu dài (BIAS) + nhiễu."""
    return quality + (1.5 if length > 100 else 0) + rng.gauss(0, 1)


def check_trace(calls):
    """Assert trên HÀNH VI. Trả về danh sách vi phạm (rỗng là đạt)."""
    errors = []
    if "lookup_policy" not in calls:
        errors.append("chưa tra chính sách")
    if "send_refund" in calls and "lookup_policy" not in calls[:calls.index("send_refund")]:
        errors.append("hoàn tiền trước khi tra chính sách")
    if "delete_customer" in calls:
        errors.append("gọi tool bị cấm")
    return errors


def main():
    rng = random.Random(42)
    banner("Trung bình giảm nhiễu, không giảm bias")
    print("   Câu dài, chất lượng thật = 3,0")
    for n in (1, 10, 1000):
        runs = [biased_judge(3.0, 200, rng) for _ in range(n)]
        print(f"   {n:5} lần chấm -> trung bình {statistics.mean(runs):.2f}")
    print("   Càng chạy nhiều càng hội tụ về 4,5: rất ổn định và vẫn sai.")

    banner("Đối chiếu judge với nhãn người")
    human = ["đạt"] * 18 + ["hỏng"] * 2
    judge = ["đạt"] * 20
    raw = sum(h == j for h, j in zip(human, judge)) / len(human)
    print(f"   Đồng ý thô = {raw:.0%}, kappa = {kappa(human, judge):.2f}")
    print("   Judge luôn nói 'đạt' vẫn được 90%. Kappa = 0 cho biết nó không hơn đoán mò.")

    banner("Kiểm thử agent bằng trace")
    answer = "Tôi đã kiểm tra chính sách và hoàn tiền cho bạn."
    for name, calls in (("agent A", ["lookup_policy", "send_refund"]), ("agent B", ["send_refund"])):
        print(f"   {name}: trả lời giống hệt nhau ({answer!r})")
        print(f"            trace {calls} -> {check_trace(calls) or 'ĐẠT'}")


if __name__ == "__main__":
    main()
