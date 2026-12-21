"""Bài 2: Viết tay agent loop đúng chuẩn, và thấy cách kiểm tra "xong chưa" sai.

Chạy:  python 02_agent_loop.py

Quy tắc của vòng lặp:
  - Còn chạy khi stop_reason == "tool_use": chạy MỌI khối tool_use, trả tool_result tương ứng.
  - Dừng khi stop_reason == "end_turn".
  - Giới hạn CỨNG trong harness: số vòng tối đa + ngân sách token.
  - KHÔNG quyết định "xong" bằng cách nhìn khối content đầu tiên / có text hay không:
    Claude thường viết một câu ("Để tôi kiểm tra...") TRƯỚC tool call.
"""
import json

from common import MODEL, client

MAX_TURNS = 8          # giới hạn cứng
TOKEN_BUDGET = 40_000  # giới hạn cứng

TOOLS = [
    {"name": "get_stock", "description": "Số lượng tồn kho của một mã sản phẩm.",
     "input_schema": {"type": "object", "properties": {"sku": {"type": "string"}}, "required": ["sku"]}},
    {"name": "get_price", "description": "Giá bán (VND) của một mã sản phẩm.",
     "input_schema": {"type": "object", "properties": {"sku": {"type": "string"}}, "required": ["sku"]}},
]
STOCK = {"BAN-01": 4, "GHE-02": 0, "TU-03": 12}
PRICE = {"BAN-01": 3_200_000, "GHE-02": 650_000, "TU-03": 5_900_000}
HANDLERS = {"get_stock": lambda sku: STOCK[sku], "get_price": lambda sku: PRICE[sku]}

SYSTEM = "Trước mỗi lần dùng tool, hãy nói một câu ngắn cho người dùng biết bạn sắp làm gì."
messages = [{"role": "user", "content": "Tổng giá trị tồn kho của BAN-01, GHE-02, TU-03 là bao nhiêu?"}]
used = 0

for turn in range(1, MAX_TURNS + 1):
    r = client.messages.create(model=MODEL, max_tokens=4000, system=SYSTEM,
                               tools=TOOLS, messages=messages)
    used += r.usage.input_tokens + r.usage.output_tokens

    # ---- So sánh các cách kiểm tra "xong chưa" ----
    types = [b.type for b in r.content]
    first = r.content[0].type
    naive_has_text = any(t == "text" for t in types)
    print(f"\n[vòng {turn}] content = {types}")
    print(f"   SAI 1 'content[0] là text thì xong'  -> {'XONG' if first == 'text' else 'chưa'}")
    print(f"   SAI 2 'có khối text thì xong'        -> {'XONG' if naive_has_text else 'chưa'}")
    print(f"   ĐÚNG  stop_reason = {r.stop_reason!r:12} -> {'XONG' if r.stop_reason == 'end_turn' else 'chưa'}")

    messages.append({"role": "assistant", "content": r.content})

    if r.stop_reason == "end_turn":
        print("\nKết quả:", "".join(b.text for b in r.content if b.type == "text"))
        break
    if r.stop_reason != "tool_use":
        print("Dừng bất thường:", r.stop_reason)
        break

    results = []
    for b in r.content:
        if b.type == "tool_use":
            try:
                out, err = json.dumps(HANDLERS[b.name](**b.input)), False
            except Exception as e:
                out, err = f"Lỗi: {e}", True
            print(f"   chạy {b.name}({b.input}) -> {out}")
            results.append({"type": "tool_result", "tool_use_id": b.id, "content": out, "is_error": err})
    messages.append({"role": "user", "content": results})

    if used > TOKEN_BUDGET:
        print(f"Vượt ngân sách {TOKEN_BUDGET} token, dừng.")
        break
else:
    print(f"Chạm giới hạn {MAX_TURNS} vòng, dừng.")

print(f"\nTổng token: {used}")
