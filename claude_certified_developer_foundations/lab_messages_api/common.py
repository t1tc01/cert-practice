"""Phần dùng chung cho mọi bài lab.

Đổi model để tập rẻ hơn:  $env:LAB_MODEL = "claude-haiku-5-5"
"""
import json
import os

import anthropic

MODEL = os.environ.get("LAB_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()  # tự nhận ANTHROPIC_API_KEY hoặc profile từ `ant auth login`


def show(r, title="RESPONSE"):
    """In response ra dạng dễ đọc: stop_reason, từng content block, usage."""
    print(f"\n===== {title} =====")
    print("stop_reason :", r.stop_reason)
    print("stop_details:", getattr(r, "stop_details", None))
    for i, b in enumerate(r.content):
        if b.type == "text":
            print(f"  [{i}] text      : {b.text!r}")
        elif b.type == "thinking":
            print(f"  [{i}] thinking  : (dài {len(b.thinking)} ký tự, có signature)")
        elif b.type == "tool_use":
            print(f"  [{i}] tool_use  : {b.name}({json.dumps(b.input, ensure_ascii=False)})  id={b.id}")
        else:
            print(f"  [{i}] {b.type}")
    print("usage       :", r.usage.input_tokens, "in /", r.usage.output_tokens, "out")


def text_of(r):
    """Gộp mọi khối text (đừng giả định content[0] là text: có thể là thinking)."""
    return "".join(b.text for b in r.content if b.type == "text")


def handle(r):
    """Rẽ nhánh theo stop_reason. Trả về một chuỗi nói ứng dụng phải làm gì tiếp.

    Đây là "đáp án mẫu". Ở bài 7 bạn sẽ tự viết lại hàm này.
    """
    match r.stop_reason:
        case "end_turn":
            return "XONG: hiển thị câu trả lời"
        case "max_tokens":
            return "CỤT: tăng max_tokens hoặc gọi tiếp; tool_use bị cắt thì KHÔNG được chạy"
        case "tool_use":
            return "TOOL: chạy tool, gửi tool_result trong user message ngay sau"
        case "pause_turn":
            return "PAUSE: gửi lại nguyên content của assistant, không thêm user message"
        case "refusal":
            return "TỪ CHỐI: HTTP 200 nhưng không có câu trả lời, đừng đọc content như bình thường"
        case other:
            return f"LẠ: {other} (API có thể thêm giá trị mới, đừng crash)"
