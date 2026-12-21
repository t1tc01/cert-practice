"""Bài 2: Vòng lặp tool_use -> tool_result (quan trọng nhất).

Chạy:  python 02_tool_use_loop.py
       python 02_tool_use_loop.py break1   (xem các kiểu làm sai ở cuối file)

Quy tắc đang tập:
  - stop_reason "tool_use" => chạy tool, trả tool_result.
  - Append NGUYÊN VẸN r.content của assistant (kể cả khối thinking, không sửa).
  - tool_result nằm trong user message NGAY SAU tool_use đó.
  - Nhiều tool_use song song => mọi tool_result gom chung MỘT user message.
  - Tool lỗi => vẫn trả tool_result với is_error=True, đừng bỏ qua.
"""
import sys

from common import MODEL, client, handle, show, text_of

MODE = sys.argv[1] if len(sys.argv) > 1 else "ok"

tools = [{
    "name": "get_weather",
    "description": "Lấy thời tiết hiện tại của một thành phố ở Việt Nam.",
    "input_schema": {
        "type": "object",
        "properties": {"city": {"type": "string", "description": "Tên thành phố"}},
        "required": ["city"],
    },
}]

FAKE_DB = {"Hà Nội": "18°C, mưa phùn", "Đà Nẵng": "24°C, nhiều mây"}


def run_tool(name, args):
    city = args["city"]
    if city not in FAKE_DB:
        raise ValueError(f"Không có dữ liệu cho {city}")
    return f"{city}: {FAKE_DB[city]}"


messages = [{"role": "user", "content": "Hà Nội, Đà Nẵng và Huế hôm nay thời tiết sao?"}]

for turn in range(1, 6):  # luôn đặt giới hạn số vòng
    r = client.messages.create(model=MODEL, max_tokens=4000, tools=tools, messages=messages)
    show(r, f"vòng {turn}")
    print("=> handle():", handle(r))

    if MODE != "break1":
        messages.append({"role": "assistant", "content": r.content})

    if r.stop_reason != "tool_use":
        break

    results = []
    for b in r.content:
        if b.type != "tool_use":
            continue
        try:
            results.append({"type": "tool_result", "tool_use_id": b.id,
                            "content": run_tool(b.name, b.input)})
        except Exception as e:
            results.append({"type": "tool_result", "tool_use_id": b.id,
                            "content": str(e), "is_error": True})

    if MODE == "break2":
        messages.append({"role": "user", "content": "Nhân tiện, trả lời ngắn thôi nhé."})
        messages.append({"role": "assistant", "content": "Được."})
    if MODE == "break3":
        for res in results:  # gửi mỗi kết quả một message riêng
            messages.append({"role": "user", "content": [res]})
    else:
        messages.append({"role": "user", "content": results})

print("\n===== CÂU TRẢ LỜI CUỐI =====")
print(text_of(r))

# Các kiểu làm sai để xem API phản ứng thế nào (chạy với tham số):
#   break1: quên append assistant message  -> 400, tool_result không có tool_use đi trước
#   break2: chen message khác vào giữa tool_use và tool_result -> 400
#   break3: tách tool_result ra nhiều user message liền nhau. Hãy tự xem API trả 400
#           hay gộp chúng lại. Dù không lỗi thì vẫn là sai: tài liệu nói việc tách
#           này "dạy" Claude thôi gọi tool song song.
