"""Bài 7: Dashboard xanh mà hệ thống đang sai. Monitor nào bắt được lỗi nào?

Chạy:  python 07_silent_failure.py
"""
from common import banner


def day(**fault):
    base = {"http_error": 0.002, "p95": 2.1, "cost": 100,
            "assigned": 200, "returned": 200, "index_age_h": 3, "recall": 0.93, "reopened": 0.04}
    return base | fault


DAYS = {
    "bình thường": day(),
    "subagent âm thầm rơi 18 việc": day(returned=182),
    "job cập nhật index chết 9 ngày": day(index_age_h=216, reopened=0.11),
    "đổi cách cắt chunk": day(recall=0.71, reopened=0.13),
    "API quá tải": day(http_error=0.09, p95=9.0),
    "đổi prompt, trả lời trôi chảy nhưng sai": day(reopened=0.15),
}

MONITORS = {
    "lỗi HTTP": lambda d: d["http_error"] > 0.02,
    "độ trễ p95": lambda d: d["p95"] > 5,
    "chi phí": lambda d: d["cost"] > 150,
    "đối soát giao/trả": lambda d: d["returned"] < d["assigned"],
    "tuổi của index": lambda d: d["index_age_h"] > 24,
    "recall trên tập có nhãn": lambda d: d["recall"] < 0.85,
    "khách mở lại ticket": lambda d: d["reopened"] > 0.08,
}
CLASSIC = ("lỗi HTTP", "độ trễ p95", "chi phí")


def fired(d, names):
    return [n for n in names if MONITORS[n](d)]


def main():
    for name, d in DAYS.items():
        banner(name)
        print("   dashboard cổ điển:", fired(d, CLASSIC) or "XANH")
        rest = fired(d, [m for m in MONITORS if m not in CLASSIC])
        print("   monitor bổ sung  :", rest or "không báo")


if __name__ == "__main__":
    main()
