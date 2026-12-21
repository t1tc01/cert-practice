# Bài 1: `stop_reason` và bị cắt cụt (`max_tokens`)

## Mục tiêu
- Hiểu rằng **mọi** response đều có `stop_reason` và ứng dụng phải rẽ nhánh theo nó.
- Tận mắt thấy một response bị cắt cụt.
- Biết `content` là **danh sách khối** (thinking, text, tool_use...), chứ không phải một chuỗi.

## Lý thuyết cần nhớ
| `stop_reason` | Nghĩa | Ứng dụng làm gì |
|---|---|---|
| `end_turn` | Claude trả lời xong | Hiển thị câu trả lời |
| `max_tokens` | Chạm giới hạn `max_tokens`, câu trả lời bị cụt | Tăng `max_tokens` hoặc gọi tiếp. Khối `tool_use` bị cắt giữa chừng thì **không dùng được** |

`max_tokens` tính cả token thinking. Với model luôn bật thinking (như Opus 5.5), một phần ngân sách đã bị thinking dùng trước khi có chữ nào.

## Chạy
```powershell
python 01_stop_reason_max_tokens.py
```

## Đoán trước khi chạy
1. Lần `max_tokens=30`: `stop_reason` là gì? Phần text dài khoảng bao nhiêu?
2. `content[0]` là khối loại gì?
3. Lần `max_tokens=4000`: `output_tokens` có gần 4000 không?

<details><summary>Kết quả mong đợi</summary>

1. `max_tokens`. Phần text rất ngắn hoặc trống, vì thinking đã dùng một phần token.
2. Thường là `thinking` (text trống, có signature). Vì vậy đừng bao giờ viết `r.content[0].text`.
3. Không. Claude dừng khi xong (`end_turn`), `max_tokens` chỉ là trần.
</details>

## Thử phá
- Hạ `max_tokens` xuống `5`: có khi không còn khối `text` nào.
- Đổi `effort` từ `"low"` sang `"high"` ở lần đầu: thinking dùng nhiều token hơn, phần text còn ít hơn nữa.

## Lỗi hay gặp
- Đặt `max_tokens` quá thấp "cho tiết kiệm" khiến câu trả lời cụt, phải gọi lại nên tốn hơn.
- Chỉ kiểm tra HTTP status mà không xem `stop_reason`.

## Tự kiểm tra
- Response có `stop_reason: "max_tokens"` và khối cuối là `tool_use`. Có nên chạy tool đó không? Vì sao?
