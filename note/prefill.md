**Prefill** (điền trước) là kỹ thuật viết sẵn phần đầu câu trả lời cho AI, để mô hình viết tiếp từ đó thay vì tự bắt đầu.

**Ví dụ:** bạn muốn AI chỉ trả về JSON, không kèm lời dẫn:

```python
messages = [
    {"role": "user", "content": "Trích tên và tuổi: An, 25 tuổi"},
    {"role": "assistant", "content": "{"}   # prefill
]
```

Mô hình viết tiếp `"ten": "An", "tuoi": 25}`. Kết quả API trả về không gồm đoạn điền trước, nên bạn phải tự ghép dấu `{` vào đầu.

**Thường dùng để:**

- Ép định dạng đầu ra (JSON, XML, bảng)
- Bỏ câu mở đầu kiểu "Dưới đây là..."
- Giữ vai nhân vật khi nhập vai

**Lưu ý nếu dùng Claude API:** từ thế hệ Claude 4.6 trở đi, kỹ thuật này đã bị bỏ. Nếu tin nhắn cuối mang vai trò `assistant`, bạn sẽ gặp lỗi 400. Cách thay thế là structured outputs hoặc ghi rõ yêu cầu định dạng trong system prompt. Với nhà cung cấp khác, bạn cần xem tài liệu của từng mô hình.

**Nghĩa thứ hai:** khi nói về tốc độ chạy mô hình, prefill là giai đoạn AI đọc và xử lý toàn bộ prompt trước khi viết ra token đầu tiên. Sau đó là giai đoạn **decode**, sinh từng token một. Prompt càng dài thì prefill càng lâu, nên bạn phải chờ lâu hơn mới thấy chữ đầu tiên. Prompt caching giúp giảm thời gian này bằng cách dùng lại phần đã xử lý.