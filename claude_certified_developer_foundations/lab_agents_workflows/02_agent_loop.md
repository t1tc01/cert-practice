# Bài 2: Agent loop đúng chuẩn

## Mục tiêu
- Tự viết vòng lặp agent mà không cần framework.
- Biết điều kiện **tiếp tục** và **dừng** chính xác.
- Thấy vì sao nhìn khối content đầu tiên để đoán "xong chưa" là sai.

## Lý thuyết cần nhớ
```
while số_vòng < MAX and token < BUDGET:          ◄── giới hạn CỨNG nằm trong harness
    r = gọi API
    append r.content (nguyên vẹn)
    if r.stop_reason == "end_turn":  dừng          ◄── chỉ tin stop_reason
    if r.stop_reason == "tool_use":
        chạy MỌI khối tool_use                      ◄── không chỉ khối đầu
        append MỘT user message chứa mọi tool_result
    else: xử lý max_tokens / refusal / ...
```
- Một response có thể là `[thinking, text "Để tôi kiểm tra kho...", tool_use, tool_use]`. Có text nhưng **chưa xong**.
- Giới hạn vòng và ngân sách phải nằm trong **code**. Viết "đừng gọi quá 5 lần" vào prompt không phải là giới hạn.

Đây chính là cái lõi mà Claude Agent SDK, Claude Code hay Managed Agents chạy bên trong, kèm thêm nhiều tính năng (hook, quản lý context, subagent...).

## Chạy
```powershell
python 02_agent_loop.py
```

## Đoán trước khi chạy
1. Vòng 1: `content` gồm những khối gì? Hai cách SAI nói gì?
2. Claude gọi 6 tool (3 sku × tồn kho, giá) trong một vòng hay nhiều vòng?
3. Tổng giá trị tồn kho đúng là bao nhiêu?

<details><summary>Kết quả mong đợi</summary>

1. Thường là `['thinking', 'text', 'tool_use', ...]`. "SAI 2" nói XONG ngay vòng 1, nghĩa là ứng dụng sẽ dừng trước khi có số liệu. "SAI 1" có thể nói "chưa" chỉ nhờ may mắn vì khối đầu là thinking; đổi model không thinking là nó sai.
2. Thường là một vòng với nhiều `tool_use` song song. Vì vậy phải chạy **mọi** khối.
3. 4 × 3.200.000 + 0 × 650.000 + 12 × 5.900.000 = **83.600.000đ**.
</details>

## Thử phá
- Đặt `MAX_TURNS = 1` để xem harness dừng giữa chừng.
- Sửa vòng lặp chỉ chạy khối `tool_use` **đầu tiên**: API sẽ báo lỗi vì thiếu `tool_result` cho các khối còn lại.
- Đổi `"TU-03"` trong `STOCK` thành không tồn tại để xem `is_error` hoạt động.

## Tự kiểm tra
- Vì sao giới hạn số vòng phải là giới hạn **cứng** trong code chứ không phải chỉ dẫn trong prompt?
