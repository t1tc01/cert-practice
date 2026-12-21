"""Bài 5: Server tool (web search) và pause_turn.

Chạy:  python 05_pause_turn_server_tool.py

Khác với bài 2: web_search chạy trên server của Anthropic, bạn KHÔNG tự chạy tool.
Kết quả về luôn trong content (server_tool_use + web_search_tool_result).

Nếu vòng lặp phía server chạm giới hạn, response có stop_reason "pause_turn".
Khi đó: append nguyên r.content làm assistant message rồi gọi lại, KHÔNG thêm
user message kiểu "tiếp đi". pause_turn không phải lúc nào cũng xảy ra; câu hỏi
cần nhiều lượt tìm kiếm thì dễ gặp hơn.
"""
from common import MODEL, client, handle, show, text_of

tools = [{"type": "web_search_20260318", "name": "web_search"}]
messages = [{"role": "user", "content":
             "So sánh giá vàng SJC, giá USD và giá xăng RON95 ở Việt Nam tuần này, "
             "mỗi thứ dẫn ít nhất 2 nguồn."}]

container_id = None
for attempt in range(1, 6):  # giới hạn số lần resume
    extra = {"container": container_id} if container_id else {}
    r = client.messages.create(model=MODEL, max_tokens=16000, tools=tools,
                               messages=messages, **extra)
    show(r, f"lần gọi {attempt}")
    print("=> handle():", handle(r))

    # Web tools có dynamic filtering dùng container; giữ id để lần resume chạy tiếp đúng chỗ.
    if getattr(r, "container", None):
        container_id = r.container.id

    if r.stop_reason != "pause_turn":
        break
    messages.append({"role": "assistant", "content": r.content})
else:
    print("Vẫn pause sau 5 lần, dừng.")

print("\n===== CÂU TRẢ LỜI =====")
print(text_of(r))
