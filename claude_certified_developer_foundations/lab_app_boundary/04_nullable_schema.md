# Bài 4: Schema trung thực với dữ liệu vắng mặt

## Mục tiêu
- Thấy một schema "bắt buộc mọi trường" ép model bịa dữ liệu.
- Thiết kế schema có chỗ cho câu trả lời "không có".

## Lý thuyết cần nhớ
- Structured outputs **bảo đảm output khớp schema**. Nếu schema bắt buộc `phone` là chuỗi, model **phải** viết ra một chuỗi, kể cả khi văn bản không có số điện thoại.
- Kết quả: `"0000000000"`, `""`, `"Không có"`, `"N/A"`, hay tệ nhất là một số trông như thật. Code phía sau không phân biệt được với dữ liệu thật.
- Cách đúng: cho dữ liệu vắng mặt một **cách biểu diễn trung thực**:
  - Trường **nullable**: `phone: str | None` (JSON Schema: `"type": ["string", "null"]` hoặc `anyOf` có `null`).
  - Trường **optional**: không nằm trong `required`.
  - Với enum, thêm giá trị như `"unknown"` / `"other"` thay vì ép chọn một nhãn sai.
- Thêm vào system prompt câu "Nếu thông tin không có trong văn bản, để null" giúp model dùng đúng chỗ đó.

## Chạy
```powershell
python 04_nullable_schema.py
```

## Đoán trước khi chạy
1. Ở cách A, `phone` và `email` sẽ có giá trị gì? 3 lần chạy có giống nhau không?
2. Ở cách B, `name` và `city` có bị null không?

<details><summary>Kết quả mong đợi</summary>

1. Một chuỗi nào đó (rỗng, "Không có", "N/A"...), có thể khác nhau giữa các lần. Sự không nhất quán này cho thấy giá trị là bịa.
2. Không. Thông tin có trong tin nhắn thì vẫn được điền; chỉ `phone` và `email` là `None`.
</details>

## Thử phá
- Thêm trường `budget_vnd: int` (bắt buộc) vào `ContactStrict`. Tin nhắn không nói ngân sách, model điền số mấy?
- Thêm trường `intent` là `Literal["buy", "complain"]` và đổi tin nhắn thành một lời khen. Sau đó thêm `"other"` vào để so sánh.

## Lỗi hay gặp
- Copy schema từ database (cột NOT NULL) sang schema cho LLM. Hai thứ có mục đích khác nhau.
- Lọc bằng `if value:` nên `"N/A"` lọt qua như dữ liệu thật.

## Tự kiểm tra
- Bạn trích "ngày giao hàng mong muốn" từ email. Khách viết "càng sớm càng tốt". Schema nên biểu diễn trường hợp này thế nào?
