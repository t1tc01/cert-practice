"""Bài 7 (tốt nghiệp): TỰ VIẾT chatbot terminal gộp mọi thứ đã học.

Chạy:  python 07_capstone_chatbot.py      (gõ "exit" để thoát)

File này cố tình để trống các chỗ TODO. Đừng mở common.handle() ra chép,
hãy tự viết rồi mới so sánh.

Yêu cầu hoàn thành:
  [ ] Stream câu trả lời ra màn hình từng chữ (bài 4).
  [ ] Có tool get_time và calculator, xử lý vòng tool_use đúng quy tắc (bài 2).
  [ ] Có web_search và resume khi pause_turn (bài 5).
  [ ] Rẽ nhánh đủ: end_turn, max_tokens, tool_use, pause_turn, refusal, giá trị lạ.
  [ ] Hội thoại nhiều lượt: lịch sử messages giữ nguyên mọi khối, không sửa.
"""
from datetime import datetime

from common import MODEL, client

tools = [
    {"name": "get_time", "description": "Giờ hiện tại trên máy người dùng.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "calculator", "description": "Tính một biểu thức số học, ví dụ '12*(3+4)'.",
     "input_schema": {"type": "object", "properties": {"expr": {"type": "string"}},
                      "required": ["expr"]}},
    {"type": "web_search_20260318", "name": "web_search"},
]


def run_tool(name, args):
    if name == "get_time":
        return datetime.now().isoformat(timespec="seconds")
    if name == "calculator":
        allowed = set("0123456789+-*/(). ")
        if not set(args["expr"]) <= allowed:
            raise ValueError("Biểu thức chứa ký tự không cho phép")
        return str(eval(args["expr"]))  # đã lọc ký tự, chỉ dùng cho bài tập
    raise ValueError(f"Không biết tool {name}")


def ask_claude(messages):
    """Gọi API (stream), in chữ ra màn hình, trả về Message cuối cùng."""
    # TODO: dùng client.messages.stream(...) với tools=tools, in stream.text_stream,
    #       rồi return stream.get_final_message()
    raise NotImplementedError


def one_turn(messages):
    """Chạy cho tới khi Claude trả lời xong lượt này."""
    for _ in range(10):
        r = ask_claude(messages)
        # TODO: rẽ nhánh theo r.stop_reason
        #   end_turn   -> append assistant, return
        #   tool_use   -> append assistant, chạy MỌI tool_use phía client
        #                 (bỏ qua server_tool_use), gửi tool_result trong 1 user message
        #   pause_turn -> append assistant, lặp lại (không thêm user message)
        #   max_tokens -> báo người dùng câu trả lời bị cụt, append, return
        #   refusal    -> báo người dùng, KHÔNG append lượt đó, return
        #   khác       -> in cảnh báo, return
        raise NotImplementedError


def main():
    messages = []
    while (user := input("\nBạn: ").strip()) != "exit":
        messages.append({"role": "user", "content": user})
        print("Claude: ", end="", flush=True)
        one_turn(messages)


if __name__ == "__main__":
    main()
