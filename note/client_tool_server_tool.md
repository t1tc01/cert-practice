Điểm khác nhau là **code chạy ở đâu**. Với client tool, bạn viết hàm và tự chạy. Với server tool, bạn chỉ khai báo, vì phần chạy nằm trên hạ tầng của Anthropic.

| | Client tool | Server tool |
|---|---|---|
| Bạn viết | Schema và hàm xử lý | Một dòng khai báo |
| Ví dụ | Tra đơn hàng, gọi API nội bộ | `web_search`, `web_fetch`, `code_execution`, `tool_search` |
| Trả `tool_result` | Có | Không cần |

Bạn không tự tạo được server tool mới. Muốn host tool riêng trên server của mình, hãy viết MCP server.

## 1. Server tool

```python
import anthropic

client = anthropic.Anthropic()  # đọc ANTHROPIC_API_KEY

response = client.messages.create(
    model="claude-opus-5-6",
    max_tokens=4096,
    tools=[{"type": "web_search_20260209", "name": "web_search"}],
    messages=[{"role": "user", "content": "Tin mới nhất về tàu thăm dò sao Hỏa?"}],
)
for block in response.content:
    if block.type == "text":
        print(block.text)
```

## 2. Client tool, dùng chung với server tool

Quy trình: khai báo tool → Claude trả về `tool_use` → bạn chạy hàm → gửi lại `tool_result` → Claude trả lời.

```python
import json
import anthropic

client = anthropic.Anthropic()

def get_order(order_id: str) -> dict:
    # Thay bằng truy vấn database/API thật
    return {"order_id": order_id, "status": "đang giao"}

HANDLERS = {"get_order": get_order}

tools = [
    {
        "name": "get_order",
        "description": "Tra trạng thái một đơn hàng theo mã. "
                       "Dùng khi khách hỏi về đơn hàng cụ thể.",
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Mã đơn, ví dụ DH123"}
            },
            "required": ["order_id"],
            "additionalProperties": False,
        },
    },
    {"type": "web_search_20260209", "name": "web_search"},
]

messages = [{"role": "user", "content": "Đơn DH123 của tôi tới đâu rồi?"}]

for _ in range(10):  # giới hạn số vòng lặp
    response = client.messages.create(
        model="claude-opus-5-6",
        max_tokens=4096,
        tools=tools,
        messages=messages,
    )

    if response.stop_reason not in ("tool_use", "pause_turn"):
        break

    messages.append({"role": "assistant", "content": response.content})
    if response.stop_reason == "pause_turn":
        continue  # server tool chưa xong, gửi lại để chạy tiếp

    results = []
    for block in response.content:
        if block.type != "tool_use":
            continue
        result = {"type": "tool_result", "tool_use_id": block.id}
        try:
            output = HANDLERS[block.name](**block.input)
            result["content"] = json.dumps(output, ensure_ascii=False)
        except Exception as e:
            result["content"] = f"Lỗi: {e}"
            result["is_error"] = True
        results.append(result)
    messages.append({"role": "user", "content": results})

print("".join(b.text for b in response.content if b.type == "text"))
```

Mình chưa chạy thử hai đoạn code này với API thật.

## Lưu ý

- **`description` rất quan trọng:** ghi rõ tool làm gì, khi nào dùng và trả về gì. Claude dựa vào đó để quyết định có gọi tool hay không.
- **`strict: True`** giúp tham số Claude gửi khớp với schema. Bạn vẫn phải tự kiểm tra quyền và giá trị trước khi chạy hàm.
- **Claude có thể gọi nhiều tool cùng lúc:** trả đủ một `tool_result` cho mỗi `tool_use`, tất cả trong cùng một tin nhắn.
- **`pause_turn`** nghĩa là API tạm dừng một lượt chạy dài. Khi gửi tiếp, giữ nguyên nội dung và danh sách tool.
- **Không muốn tự viết vòng lặp:** SDK có Tool Runner, tự chạy tool và gửi kết quả lại.

Bạn định làm tool gì, và dùng Python hay TypeScript? Mình có thể viết schema và hàm cho đúng trường hợp đó.