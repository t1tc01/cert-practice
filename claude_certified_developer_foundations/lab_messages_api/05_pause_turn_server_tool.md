# Bài 5: Server tool và `pause_turn`

## Mục tiêu
- Phân biệt **client tool** (bạn tự chạy, bài 2) với **server tool** (Anthropic chạy).
- Biết cách xử lý `pause_turn` đúng chuẩn.

## Lý thuyết cần nhớ
| | Client tool | Server tool (web search, code execution...) |
|---|---|---|
| Ai chạy | Code của bạn | Hạ tầng Anthropic |
| Khai báo | `name` + `input_schema` | `type` có phiên bản, vd `web_search_20260318` |
| Khối trong content | `tool_use` | `server_tool_use` + `web_search_tool_result` |
| `stop_reason` | `tool_use` | thường là `end_turn`; nếu chạm giới hạn vòng lặp phía server thì `pause_turn` |

Khi gặp `pause_turn`:
1. Append **nguyên** `r.content` làm message `assistant`.
2. Gọi lại với cùng `tools` (và `container` nếu response trước có trả về).
3. **Không** thêm message `user` kiểu "tiếp đi". API tự nhận ra lượt đang dở và chạy tiếp.
4. Giới hạn số lần resume.

Lỗi của server tool **không ném exception**: chúng về với HTTP 200, nằm trong khối kết quả dưới dạng object lỗi (vd `max_uses_exceeded`).

## Chạy
```powershell
python 05_pause_turn_server_tool.py
```
Bài này tốn token hơn (kết quả tìm kiếm được đưa vào input).

## Đoán trước khi chạy
1. Bạn có phải viết hàm `run_tool` không?
2. Trong `content` sẽ có những loại khối nào?
3. Có chắc gặp `pause_turn` không?

<details><summary>Kết quả mong đợi</summary>

1. Không. Kết quả tìm kiếm đã nằm sẵn trong response.
2. `thinking`, `server_tool_use`, `web_search_tool_result`, `text` (có thể xen kẽ nhiều lần).
3. Không chắc. Thường là `end_turn` luôn. Code vẫn phải có nhánh `pause_turn`.
</details>

## Thử phá
- Thêm `"max_uses": 1` vào định nghĩa tool và xem khối kết quả báo lỗi thế nào (không có exception).
- Ở nhánh `pause_turn`, thử thêm một `user` message "tiếp đi" để thấy cách làm sai.

## Lỗi hay gặp
- Coi `pause_turn` là lỗi và báo người dùng thất bại.
- Truy cập `content[0]` của kết quả tìm kiếm mà không kiểm tra: khi thành công `content` là list, khi lỗi lại là object.

## Tự kiểm tra
- Điểm khác nhau giữa `pause_turn` và `tool_use` về việc **ai** phải làm gì tiếp theo?
