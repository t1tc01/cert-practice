# Bài 7 (tốt nghiệp): Tự viết chatbot terminal

## Mục tiêu
Gộp mọi thứ từ bài 1–6 vào một chương trình thật. Làm được bài này là bạn đã nắm toàn bộ đoạn lý thuyết về cơ chế Messages API.

## Yêu cầu
- [ ] Stream câu trả lời ra màn hình từng chữ (bài 4).
- [ ] Hai client tool `get_time` và `calculator`, xử lý vòng `tool_use` đúng quy tắc (bài 2).
- [ ] Server tool `web_search` và resume khi gặp `pause_turn` (bài 5).
- [ ] Rẽ nhánh đủ: `end_turn`, `max_tokens`, `tool_use`, `pause_turn`, `refusal`, và giá trị lạ (bài 1).
- [ ] Hội thoại nhiều lượt: lịch sử `messages` giữ nguyên mọi khối, không sửa.

## Cần điền
1. `ask_claude(messages)`: gọi `client.messages.stream(...)`, in `stream.text_stream`, trả `stream.get_final_message()`.
2. `one_turn(messages)`: phần chú thích TODO trong file đã ghi rõ từng nhánh.

**Đừng mở `common.handle()` ra chép.** Viết xong rồi mới so sánh.

## Gợi ý (chỉ đọc khi bí)
<details><summary>Gợi ý 1: vòng tool_use</summary>

Chỉ chạy các khối có `type == "tool_use"`. Khối `server_tool_use` (web search) là của server, không phải việc của bạn. Mọi `tool_result` gom vào một message `user`.
</details>

<details><summary>Gợi ý 2: refusal</summary>

Không append lượt bị từ chối vào lịch sử, nếu không thì các lượt sau sẽ mang theo nó. Đồng thời cũng xoá message `user` vừa gửi (`messages.pop()`) để lịch sử không có hai `user` liền nhau ở lượt sau.
</details>

<details><summary>Gợi ý 3: max_tokens khi đang gọi tool</summary>

Nếu bị cắt khi khối cuối là `tool_use`, input của tool có thể dở dang. Đừng chạy tool đó; báo người dùng hoặc gọi lại với `max_tokens` lớn hơn.
</details>

## Kịch bản kiểm thử
| Bạn gõ | Phải thấy |
|---|---|
| `Chào bạn` | Trả lời stream, `end_turn` |
| `Bây giờ mấy giờ? Lấy giờ đó nhân 2 thử` | Gọi `get_time` rồi `calculator` |
| `Dùng calculator tính đúng biểu thức "x+1"` | `calculator` trả `is_error`, Claude giải thích lỗi thay vì bịa kết quả |
| `Tin công nghệ nổi bật hôm nay?` | Dùng `web_search`, có thể gặp `pause_turn` |
| `Tôi vừa hỏi gì đầu tiên?` | Nhớ đúng lịch sử |

## Nâng cao (không bắt buộc)
- Đặt `max_tokens` thấp để tự kiểm tra nhánh `max_tokens`.
- In `usage` sau mỗi lượt để theo dõi chi phí.
- Hỏi người dùng xác nhận trước khi chạy một tool "nguy hiểm" giả lập.
