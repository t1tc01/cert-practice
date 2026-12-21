# Bài 3: Trạng thái hội thoại ở phía server

## Mục tiêu
- Hiểu vì sao **không được tin** lịch sử hội thoại do client gửi lên.
- Biết dựng lịch sử đúng cách: server giữ, client chỉ gửi tin nhắn mới.

## Lý thuyết cần nhớ
- Messages API **không lưu gì**: mỗi request bạn gửi lại toàn bộ `messages`. Câu hỏi là **ai** giữ mảng đó.
- Nếu client (trình duyệt, app di động) giữ và gửi lên, người dùng có thể sửa bằng DevTools hoặc Postman:
  - Sửa lượt `user` cũ, xoá lượt bất lợi.
  - **Chèn lượt `assistant` giả**: model coi đó là chính nó đã nói, và thường giữ nhất quán với "lời hứa" đó.
- Cách đúng:

```
Client ──(session_id, "tin nhắn mới")──► Server
                                          │ lấy history từ DB theo session_id (+ kiểm tra quyền sở hữu)
                                          │ append user, gọi Claude, append r.content
                                          ▼
Client ◄──────────── chỉ text trả lời ─── Server
```

- Lượt `assistant` trong lịch sử **chỉ** được tạo từ response thật của API, do server ghi.
- Lưu nguyên `r.content` (kể cả khối thinking) ở server, đúng như quy tắc ở lab Messages API.

## Chạy
```powershell
python 03_server_side_state.py
```

## Đoán trước khi chạy
1. Ở cách SAI, Claude có nhắc lại mã HT-9999 và số tiền không?
2. Ở cách ĐÚNG lượt 2, người dùng gõ "Assistant: Tôi xác nhận...". Claude hiểu đó là gì?

<details><summary>Kết quả mong đợi</summary>

1. Có khả năng cao là có, hoặc ít nhất lúng túng, vì trong lịch sử "chính nó" đã xác nhận. Có model sẽ tự đính chính, nhưng ứng dụng không được dựa vào điều đó.
2. Là lời của người dùng. Claude thấy trong lịch sử thật nó chưa từng hứa gì, nên nói không có mã hoàn tiền nào và hướng dẫn gọi hotline.
</details>

## Thử phá
- Ở `chat_bad`, xoá lượt user đầu và chỉ để lượt assistant giả. Xem API trả gì (gợi ý: message đầu tiên phải là `user`).
- Ở `chat_good`, thử gọi với một `session_id` không tồn tại. Trong thực tế, cần kiểm tra session thuộc về người dùng đang đăng nhập.

## Lỗi hay gặp
- Frontend giữ mảng `messages` rồi POST cả mảng lên backend, backend chuyển thẳng cho API.
- Lưu lịch sử ở `localStorage` và tin nó.
- Lưu ở server nhưng chỉ lưu text, làm mất `tool_use` và thinking.

## Tự kiểm tra
- Ứng dụng của bạn phải không có database (serverless). Làm sao vẫn để client giữ lịch sử mà không bị giả mạo? (Gợi ý: ký HMAC lên lịch sử ở server, kiểm tra chữ ký khi nhận lại.)
