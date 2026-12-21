"""Bài 1: Gây ra stop_reason = max_tokens.

Chạy:  python 01_stop_reason_max_tokens.py

Quan sát:
  - Lần 1 (max_tokens=30)   -> stop_reason "max_tokens", câu trả lời bị cụt.
  - Lần 2 (max_tokens=4000) -> stop_reason "end_turn".
  - Để ý content[0] có thể là khối "thinking" chứ không phải "text".
    Vì thế luôn duyệt content theo .type, đừng mặc định content[0].text.

Thử phá:
  1. Hạ max_tokens xuống 5: có khi chỉ còn khối thinking, không có chữ nào.
  2. Đổi effort "low" -> "high" ở lần 1: thinking ăn hết token, phần text còn ít hơn.
"""
from common import MODEL, client, handle, show

PROMPT = "Kể chi tiết lịch sử Internet từ 1960 đến nay."

for limit in (30, 4000):
    r = client.messages.create(
        model=MODEL,
        max_tokens=limit,
        output_config={"effort": "low"},
        messages=[{"role": "user", "content": PROMPT}],
    )
    show(r, f"max_tokens={limit}")
    print("=> handle():", handle(r))
