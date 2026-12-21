# Lab: Ranh giới ứng dụng và hành vi theo surface

Mỗi bài đặt **cách SAI** cạnh **cách ĐÚNG** để bạn thấy khác biệt trên response thật. Mỗi bài có một file hướng dẫn `.md` cùng tên: mục tiêu, lý thuyết, câu hỏi đoán trước, kết quả mong đợi, thử phá, câu tự kiểm tra.

| Bài | Hướng dẫn | Code | Nguyên tắc |
|---|---|---|---|
| 1 | [01_field_projection.md](01_field_projection.md) | `01_field_projection.py` | Chỉ gửi trường tác vụ cần, chiếu ở phía server |
| 2 | [02_system_vs_untrusted.md](02_system_vs_untrusted.md) | `02_system_vs_untrusted.py` | Chỉ dẫn ở system, nội dung không tin cậy ở user content, tách bạch |
| 3 | [03_server_side_state.md](03_server_side_state.md) | `03_server_side_state.py` | Lịch sử hội thoại ở server; client có thể giả lượt assistant |
| 4 | [04_nullable_schema.md](04_nullable_schema.md) | `04_nullable_schema.py` | Trường nullable / optional thay vì ép model bịa |
| 5 | [05_api_vs_chat_app.md](05_api_vs_chat_app.md) | `05_api_vs_chat_app.py` | API chỉ có cái bạn gửi: persona, ngày, quy tắc tường minh, test trên API |

## Một câu tóm tắt cho mỗi bài
1. Cái gì không gửi thì không thể rò rỉ.
2. Chữ của người ngoài là dữ liệu, không bao giờ là lệnh.
3. Client nói gì về quá khứ cũng không tin.
4. "Không có" phải là một câu trả lời hợp lệ.
5. API không biết gì ngoài những gì bạn nói với nó.

## Cài đặt
Giống lab `lab_messages_api` (dùng chung môi trường được):

```powershell
cd D:\code\cert-practice\claude_certified_developer_foundations\lab_app_boundary
pip install anthropic
ant auth login   # hoặc: $env:ANTHROPIC_API_KEY = "sk-ant-..."
```

Muốn tập rẻ hơn: `$env:LAB_MODEL = "claude-haiku-5-5"`.

## Lưu ý
Kết quả của model có biến thiên. Một lần chạy cách SAI mà model "vẫn làm đúng" **không** có nghĩa cách đó an toàn: các bài này dạy bạn không phụ thuộc vào việc model tự cẩn thận.
