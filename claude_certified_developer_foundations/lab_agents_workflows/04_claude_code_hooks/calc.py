"""Code mẫu có bug để agent sửa."""


def apply_discount(price, percent):
    """Giảm giá percent% (0-100). Ví dụ apply_discount(200_000, 10) == 180_000."""
    return price - price * percent  # BUG: quên chia 100


def order_total(items):
    """items: list[(price, quantity)]."""
    return sum(price for price, qty in items)  # BUG: quên nhân quantity
