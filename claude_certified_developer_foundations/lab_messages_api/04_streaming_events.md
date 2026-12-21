# Bài 4: Thứ tự các event streaming

## Mục tiêu
- Thuộc thứ tự event khi stream.
- Biết `stop_reason` nằm ở event nào.
- Phân biệt event gốc của API với tiện ích do SDK tạo thêm.

## Lý thuyết cần nhớ
```
message_start                       # khung message, content còn rỗng
  content_block_start   [0]         # mở khối 0 (vd: thinking)
  content_block_delta   [0] ...     # từng mảnh nội dung
  content_block_stop    [0]
  content_block_start   [1]         # mở khối 1 (vd: text)
  content_block_delta   [1] ...
  content_block_stop    [1]
message_delta                       # stop_reason + usage output nằm Ở ĐÂY
message_stop                        # kết thúc
```
- Loại delta: `text_delta`, `thinking_delta`, `input_json_delta` (đầu vào tool), `signature_delta`.
- `stream.get_final_message()` ráp lại thành `Message` đầy đủ, khỏi phải tự cộng chuỗi.
- Nên stream cho mọi request có output dài hoặc `max_tokens` lớn, để tránh timeout HTTP.

## Chạy
```powershell
python 04_streaming_events.py
```

## Đoán trước khi chạy
1. Có mấy cặp `content_block_start` / `content_block_stop`?
2. Ở `message_start`, `stop_reason` có giá trị chưa?
3. `message_delta` hay `message_stop` mang `stop_reason`?

<details><summary>Kết quả mong đợi</summary>

1. Thường là 2: một khối `thinking` và một khối `text`.
2. Chưa (`None`), vì lúc đó Claude chưa sinh gì.
3. `message_delta`.
</details>

## Thử phá
- Bỏ `"display": "summarized"`: các `thinking_delta` còn chữ không? (mặc định là `omitted`, text thinking trống)
- Thêm một tool (lấy từ bài 2) và hỏi câu cần dùng tool để thấy `input_json_delta`.
- Đặt `max_tokens=50` để thấy `message_delta` báo `max_tokens`.

## Lỗi hay gặp
- Đọc `stop_reason` ở `message_stop` nên luôn nhận `None`.
- Tự `json.loads` từng `input_json_delta`: các mảnh JSON chỉ hợp lệ khi đã ghép đủ.

## Tự kiểm tra
- Bạn làm UI chat. Muốn hiện "đang suy nghĩ..." thì dựa vào event nào? Muốn biết câu trả lời có bị cụt không thì dựa vào event nào?
