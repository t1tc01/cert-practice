"""Bài 11: Bản SLA nháp hứa những gì kiến trúc không giữ được?

Chạy:  python 11_sla_review.py
"""
from math import prod

from common import banner

AVAILABILITY = {"API model": 0.995, "CRM": 0.998, "cổng thanh toán": 0.999, "dịch vụ của ta": 0.9995}
P95 = {"tra CRM": 0.6, "gọi model": 3.5, "ghi kết quả": 0.3}      # giây
HUMAN_APPROVAL_P95 = 4 * 3600                                       # giây
EVAL_ACCURACY = (0.94, "1.200 hoá đơn tiếng Việt, tháng 11")


def chain(parts):
    """Mọi thành phần đều phải sống thì yêu cầu mới xong."""
    return prod(parts.values())


def downtime_hours(a, days=30):
    return (1 - a) * days * 24


def main():
    total = chain(AVAILABILITY)
    banner("Cam kết: 'sẵn sàng 99,9%'")
    print(f"   tích các thành phần: {total:.2%}, tức khoảng {downtime_hours(total):.1f} giờ lỗi mỗi tháng")
    print(f"   99,9% chỉ cho phép {downtime_hours(0.999):.1f} giờ ->",
          "giữ được" if total >= 0.999 else "KHÔNG giữ được")

    banner("Cam kết: 'hoàn tất trong 10 giây'")
    auto = sum(P95.values())
    print(f"   phần tự động: khoảng {auto:.1f}s (cộng p95 từng bước, hơi bi quan)")
    print(f"   ca cần người duyệt: {(auto + HUMAN_APPROVAL_P95) / 3600:.1f} giờ -> phải TÁCH hai cam kết")

    banner("Cam kết: 'kết quả chính xác 100%'")
    acc, scope = EVAL_ACCURACY
    print(f"   điều chứng minh được: {acc:.0%} trên {scope}")

    banner("Viết lại")
    print("   1. Phần tự động: p95 dưới 10 giây, đo tại gateway của ta.")
    print("   2. Ca cần duyệt: vào hàng chờ trong 10 giây. Thời gian duyệt do phòng nghiệp vụ cam kết riêng.")
    print("   3. Sẵn sàng 99%, vi phạm thì chuyển sang nhập tay trong 15 phút.")
    print("   4. Độ đúng tối thiểu 92% trên mẫu kiểm tra hằng tuần. Dưới mức đó thì dừng tự động duyệt.")
    print("   Mục 3:", "giữ được" if total >= 0.99 else "KHÔNG giữ được", f"với {total:.2%}")


if __name__ == "__main__":
    main()
