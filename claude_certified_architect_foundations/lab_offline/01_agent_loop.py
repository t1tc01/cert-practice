"""Bài 1: Khi nào vòng lặp agent dừng? Đúng: theo stop_reason. Ba cách sai hay gặp.

Chạy:  python 01_agent_loop.py
"""
from common import banner

# Model giả: mỗi phần tử là một lượt trả lời (stop_reason, chữ, tool).
SCRIPT = [
    ("tool_use", "Để tôi tìm khách hàng.", "get_customer"),
    ("tool_use", "Đã xong bước xác minh, giờ xem đơn.", "lookup_order"),
    ("tool_use", "", "process_refund"),
    ("end_turn", "Tôi đã hoàn 200.000đ cho đơn DH-7.", None),
]


def by_stop_reason(turn, stop, text):
    return stop != "tool_use"


def by_has_text(turn, stop, text):
    return bool(text)


def by_keyword(turn, stop, text):
    return "xong" in text


def by_small_cap(turn, stop, text):
    return stop != "tool_use" or turn == 2


def run(should_stop, safety_cap=20):
    messages, ran = ["user: hoàn tiền đơn DH-7"], []
    for turn, (stop, text, tool) in enumerate(SCRIPT[:safety_cap], 1):
        messages.append(f"assistant: {text or tool}")
        if should_stop(turn, stop, text):
            return ran, stop, text
        ran.append(tool)
        messages.append(f"tool_result: {tool} ok")  # thiếu dòng này thì model mù kết quả
    return ran, "safety_cap", ""


def main():
    for name, rule in (("stop_reason (đúng)", by_stop_reason),
                       ("có chữ là xong", by_has_text),
                       ("tìm từ 'xong' trong câu trả lời", by_keyword),
                       ("trần 2 lượt làm điều kiện dừng chính", by_small_cap)):
        banner(name)
        ran, stop, text = run(rule)
        print("   tool đã chạy:", ran or "không có")
        ok = stop == "end_turn"
        print("   kết quả:", "HOÀN TẤT" if ok else f"DỪNG SỚM khi stop_reason còn là {stop!r}")
        print("   khách thấy:", repr(text))


if __name__ == "__main__":
    main()
