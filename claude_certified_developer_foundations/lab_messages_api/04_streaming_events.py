"""Bài 4: Nhìn tận mắt thứ tự các event streaming.

Chạy:  python 04_streaming_events.py

Ghi lại vào giấy rồi đối chiếu với lý thuyết:
  message_start
    content_block_start (index 0) -> content_block_delta ... -> content_block_stop
    content_block_start (index 1) -> ...
  message_delta   <- stop_reason nằm Ở ĐÂY (cùng usage output)
  message_stop

Câu hỏi tự kiểm tra:
  1. Có bao nhiêu content block? Block nào là thinking, block nào là text?
  2. stop_reason xuất hiện ở event nào?
  3. Đổi display "summarized" -> bỏ đi: delta thinking còn chữ không?
"""
from common import MODEL, client

with client.messages.stream(
    model=MODEL,
    max_tokens=4000,
    thinking={"type": "adaptive", "display": "summarized"},
    messages=[{"role": "user", "content": "Viết đúng 3 câu về con mèo."}],
) as stream:
    for e in stream:
        if e.type == "message_start":
            print("message_start           id =", e.message.id)
        elif e.type == "content_block_start":
            print(f"  content_block_start   [{e.index}] type={e.content_block.type}")
        elif e.type == "content_block_delta":
            d = e.delta
            piece = getattr(d, "text", None) or getattr(d, "thinking", None) or ""
            print(f"    content_block_delta [{e.index}] {d.type}: {piece[:60]!r}")
        elif e.type == "content_block_stop":
            print(f"  content_block_stop    [{e.index}]")
        elif e.type == "message_delta":
            print("message_delta           stop_reason =", e.delta.stop_reason,
                  "| output_tokens =", e.usage.output_tokens)
        elif e.type == "message_stop":
            print("message_stop")
        # Các event khác (ví dụ "text", "thinking") là event tiện ích do SDK Python tự sinh
        # ra từ delta; bỏ qua để chỉ thấy event gốc của API.

    final = stream.get_final_message()  # SDK tự ráp lại thành Message đầy đủ

print("\nget_final_message().stop_reason =", final.stop_reason)
