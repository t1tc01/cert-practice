"""Bài 1: Giao bước nào cho Claude, hệ thống, người? Và đặt cổng duyệt ở đâu để không tắc.

Chạy:  python 01_delegation_gates.py
"""
from common import banner

# tên bước: (loại việc, đảo ngược được, thiệt hại nếu sai tính bằng USD)
STEPS = {
    "đọc yêu cầu của khách": ("ngôn ngữ", True, 0),
    "tra hợp đồng": ("dữ liệu", True, 0),
    "tính phí theo biểu giá": ("quy tắc", True, 200),
    "soạn phương án": ("ngôn ngữ", True, 0),
    "sửa số điện thoại": ("dữ liệu", True, 5),
    "đổi gói cước, trừ tiền ngay": ("dữ liệu", False, 900),
    "từ chối bồi thường": ("phán đoán", False, 5_000),
}
OWNER = {"ngôn ngữ": "Claude", "dữ liệu": "hệ thống", "quy tắc": "hệ thống (code)", "phán đoán": "người"}
REVIEWS_PER_HOUR = 30
REQUESTS_PER_HOUR = 20


def needs_gate(reversible, damage, limit=100):
    return not reversible and damage > limit


def queue_after(hours, gates_per_request):
    """Số lượt duyệt còn tồn sau một ngày làm việc."""
    return max(0, hours * (REQUESTS_PER_HOUR * gates_per_request - REVIEWS_PER_HOUR))


def main():
    banner("Phân công")
    for name, (kind, reversible, damage) in STEPS.items():
        gate = "  + người duyệt TRƯỚC" if OWNER[kind] != "người" and needs_gate(reversible, damage) else ""
        print(f"   {name:29} {OWNER[kind]}{gate}")

    banner("Hàng chờ duyệt sau 8 giờ (20 yêu cầu/giờ, người duyệt được 30 lượt/giờ)")
    plans = {
        "duyệt mọi bước": len(STEPS),
        "chỉ duyệt bước không đảo ngược, thiệt hại lớn":
            sum(needs_gate(r, d) for _, r, d in STEPS.values()),
        "như trên, nhưng chỉ 25% số ca có từ chối": 1.25,
        "không duyệt gì": 0,
    }
    for name, gates in plans.items():
        exposed = "   <-- 5.900 USD mỗi ca sai, không ai chặn" if gates == 0 else ""
        print(f"   {name:51} tồn {queue_after(8, gates):6.0f}{exposed}")


if __name__ == "__main__":
    main()
