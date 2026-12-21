"""Bài 3: Prefill bị từ chối -> dùng structured outputs thay thế.

Chạy:  python 03_prefill_vs_structured_output.py

Quan sát:
  - Phần A: gửi message cuối là role "assistant" (prefill "{") -> lỗi 400.
  - Phần B: client.messages.parse + Pydantic -> JSON luôn đúng schema.
  - Phần C: cùng ý đó nhưng viết schema JSON thô qua output_config.format.
"""
import json

import anthropic
from pydantic import BaseModel

from common import MODEL, client, show, text_of

REQUEST = "Trích thông tin: Nguyễn Văn An (an@vidu.vn) muốn mua gói Pro, cần demo."

print("===== A. Prefill =====")
try:
    client.messages.create(
        model=MODEL, max_tokens=1000,
        messages=[
            {"role": "user", "content": REQUEST + " Trả về JSON."},
            {"role": "assistant", "content": "{"},  # prefill
        ],
    )
    print("Không lỗi?! Model này vẫn nhận prefill.")
except anthropic.BadRequestError as e:
    print("400 như dự đoán:", e.message)


class Lead(BaseModel):
    name: str
    email: str
    plan: str
    wants_demo: bool


print("\n===== B. messages.parse + Pydantic =====")
r = client.messages.parse(
    model=MODEL, max_tokens=2000,
    messages=[{"role": "user", "content": REQUEST}],
    output_format=Lead,
)
show(r)
print("parsed_output:", r.parsed_output)

print("\n===== C. output_config.format (schema thô) =====")
r = client.messages.create(
    model=MODEL, max_tokens=2000,
    messages=[{"role": "user", "content": REQUEST}],
    output_config={"format": {"type": "json_schema", "schema": {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "email": {"type": "string"},
            "plan": {"type": "string"},
            "wants_demo": {"type": "boolean"},
        },
        "required": ["name", "email", "plan", "wants_demo"],
        "additionalProperties": False,
    }}},
)
print(json.loads(text_of(r)))
