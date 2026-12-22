"""Bài 6: Cảnh báo theo burn rate nhiều cửa sổ, so với ngưỡng tức thời.

Chạy:  python 06_burn_rate.py      SLO 99,9% trong 30 ngày, mỗi điểm dữ liệu là 5 phút.
"""
from common import banner

BUDGET = 0.001                      # 1 - 99,9%
HOUR = 12                           # 12 điểm 5 phút
RULES = [("GỌI NGAY", 1 * HOUR, 1, 14.4), ("GỌI NGAY", 6 * HOUR, HOUR // 2, 6)]


def avg(series, end, width):
    window = series[max(0, end - width):end]
    return sum(window) / width      # thiếu dữ liệu coi như không lỗi


def burn_alert(series):
    """Báo khi CẢ cửa sổ dài (có ý nghĩa) và cửa sổ ngắn (còn đang xảy ra) cùng vượt."""
    first, last = None, None
    for end in range(1, len(series) + 1):
        for level, long_w, short_w, rate in RULES:
            if all(avg(series, end, w) > rate * BUDGET for w in (long_w, short_w)):
                first = first or f"{level} ở phút {end * 5} (burn > {rate})"
                last = end * 5
    return f"{first}, còn kêu tới phút {last}" if first else "im lặng"


def naive_alert(series, threshold=0.05):
    for i, x in enumerate(series, 1):
        if x > threshold:
            return f"GỌI NGAY ở phút {i * 5}"
    return "im lặng"


def main():
    quiet = [0.0] * 12
    cases = {
        "Đỉnh 6% trong 5 phút rồi hết": quiet + [0.06] + [0.0] * 60,
        "Sập 50% suốt 5 giờ": quiet + [0.5] * 60,
        "Sập 50% từ phút 60 đến phút 90": quiet + [0.5] * 6 + [0.0] * 100,
        "Rò 1% kéo dài": quiet + [0.01] * 140,
        "Nền 0,05% (trong ngân sách)": [0.0005] * 200,
    }
    for name, series in cases.items():
        banner(name)
        spent = sum(series) / (30 * 24 * HOUR * BUDGET)
        print(f"   ngân sách lỗi 30 ngày đã đốt: {spent:.1%}")
        print("   ngưỡng tức thời 5%:", naive_alert(series))
        print("   burn rate:         ", burn_alert(series))


if __name__ == "__main__":
    main()
