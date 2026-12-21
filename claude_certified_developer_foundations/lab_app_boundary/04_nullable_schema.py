"""Bài 4: Schema cho phép dữ liệu vắng mặt được biểu diễn trung thực.

Chạy:  python 04_nullable_schema.py

Trích thông tin liên hệ từ một đoạn tin nhắn KHÔNG có số điện thoại, KHÔNG có email.
  A. SAI:  phone: str, email: str  (bắt buộc, không được null) -> model buộc phải điền gì đó.
  B. ĐÚNG: phone: str | None, email: str | None -> model trả null.

Sau đó chạy vài lần để thấy cách A sinh ra giá trị bịa / chuỗi rỗng / "không có"...,
toàn những thứ code phía sau khó phân biệt với dữ liệu thật.
"""
from pydantic import BaseModel

from common import MODEL, banner, client

MESSAGE = "Chào shop, mình là Lê Minh Quân ở Đà Nẵng, muốn hỏi giá bộ bàn ghế gỗ sồi 6 người."


class ContactStrict(BaseModel):
    name: str
    city: str
    phone: str
    email: str


class ContactHonest(BaseModel):
    name: str | None
    city: str | None
    phone: str | None
    email: str | None


for title, schema in (("A. SAI: bắt buộc", ContactStrict), ("B. ĐÚNG: nullable", ContactHonest)):
    banner(title)
    for i in range(3):
        r = client.messages.parse(
            model=MODEL, max_tokens=2000,
            system="Trích thông tin liên hệ từ tin nhắn của khách.",
            messages=[{"role": "user", "content": f"<message>{MESSAGE}</message>"}],
            output_format=schema,
        )
        print(f"  lần {i + 1}:", r.parsed_output)

banner("Code phía sau xử lý thế nào")
print("""  A: if contact.phone: gửi_sms(contact.phone)   # có thể gửi SMS tới số bịa / chuỗi 'N/A'
  B: if contact.phone is None: hỏi_lại_khách()    # rẽ nhánh rõ ràng""")
