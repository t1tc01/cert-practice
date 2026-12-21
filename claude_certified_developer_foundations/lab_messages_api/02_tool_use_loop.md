# Bài 2: Vòng lặp `tool_use` → `tool_result`

## Mục tiêu
- Tự viết vòng lặp gọi tool bằng tay.
- Nắm các quy tắc cấu trúc message mà API kiểm tra rất chặt.
- Thấy API báo lỗi thế nào khi làm sai.

## Lý thuyết cần nhớ
1. `stop_reason: "tool_use"` nghĩa là Claude muốn bạn chạy tool. **Bạn** chạy, không phải API.
2. Append **nguyên vẹn** `r.content` làm message `assistant`, kể cả khối `thinking`, không sửa gì.
3. `tool_result` phải nằm trong message `user` **ngay sau** `tool_use` tương ứng, và khớp `tool_use_id`.
4. Nhiều `tool_use` trong một lượt (gọi song song) thì gom **tất cả** `tool_result` vào **một** message `user`.
5. Tool bị lỗi thì vẫn trả `tool_result` với `is_error: true`, đừng bỏ qua.
6. Luôn đặt giới hạn số vòng lặp.

```
user:      "Thời tiết HN, ĐN, Huế?"
assistant: [thinking] [tool_use HN] [tool_use ĐN] [tool_use Huế]   stop_reason=tool_use
user:      [tool_result HN] [tool_result ĐN] [tool_result Huế, is_error]
assistant: [thinking] [text "Hà Nội 18°C..."]                        stop_reason=end_turn
```

## Chạy
```powershell
python 02_tool_use_loop.py
python 02_tool_use_loop.py break1
python 02_tool_use_loop.py break2
python 02_tool_use_loop.py break3
```

## Đoán trước khi chạy
1. Vòng 1 có mấy khối `tool_use`?
2. Huế không có trong `FAKE_DB`. Claude sẽ nói gì về Huế?
3. Cần tổng cộng mấy lần gọi API?

<details><summary>Kết quả mong đợi</summary>

1. Thường là 3 (gọi song song), cũng có thể ít hơn và gọi dần qua nhiều vòng.
2. Claude thấy `is_error`, nói không lấy được dữ liệu Huế thay vì bịa ra.
3. Thường là 2: một lần ra `tool_use`, một lần ra `end_turn`.
</details>

## Thử phá
| Tham số | Làm sai gì | Kết quả |
|---|---|---|
| `break1` | Quên append message `assistant` | 400: `tool_result` không có `tool_use` đi trước |
| `break2` | Chèn message khác vào giữa `tool_use` và `tool_result` | 400 |
| `break3` | Tách mỗi `tool_result` ra một message riêng | Tự quan sát: 400 hay bị gộp. Dù không lỗi thì vẫn sai, vì nó "dạy" Claude thôi gọi song song |

Thêm một thử nghiệm tự làm: sửa `b.input` trong `r.content` trước khi append rồi xem có lỗi không.

## Lỗi hay gặp
- Chỉ lưu `text` của assistant vào lịch sử, làm mất `tool_use` và `thinking`.
- Gửi `tool_result` dạng text thường thay vì khối `{"type": "tool_result", ...}`.
- Vòng `while True` không giới hạn.

## Tự kiểm tra
- Vì sao phải gửi lại khối `thinking` dù bạn không đọc nó?
- Một tool gây hiệu ứng thật (gửi email, xoá dữ liệu) thì nên chèn bước xác nhận của người dùng ở đâu trong vòng lặp?
