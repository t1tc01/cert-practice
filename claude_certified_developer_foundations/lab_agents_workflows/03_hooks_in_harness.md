# Bài 3: Hook trong harness tự viết

## Mục tiêu
- Hiểu câu "**văn bản prompt chỉ là lời đề nghị; hook mới là cưỡng chế**".
- Phân biệt 3 loại hook và **thời điểm** chúng chạy.

## Lý thuyết cần nhớ
Hook là code của bạn, được harness gọi ở những thời điểm cố định trong vòng lặp. Model không bỏ qua được, vì nó không chạy trong model.

```
model muốn gọi tool
      │
      ▼
 ┌─────────────┐  chặn ──► tool KHÔNG chạy, model nhận tool_result lỗi kèm lý do
 │ PreToolUse  │
 └─────────────┘
      │ cho phép
      ▼
   tool chạy  ◄── tác dụng phụ đã xảy ra
      │
      ▼
 ┌─────────────┐  audit, format code, gửi thông báo...
 │ PostToolUse │  KHÔNG ngăn được tool vừa chạy
 └─────────────┘
      ⋮
model nói end_turn
      │
      ▼
 ┌─────────────┐  chưa đạt điều kiện ──► đẩy agent quay lại làm tiếp
 │    Stop     │
 └─────────────┘
```

| Việc cần làm | Đặt ở đâu |
|---|---|
| Phải **ngăn** một hành động | PreToolUse |
| Phải **ghi lại** mọi hành động | PostToolUse |
| Phải **đạt điều kiện** trước khi được xong (có báo cáo, test xanh) | Stop |
| Chỉ là gợi ý phong cách, ưu tiên | Prompt là đủ |

Quy tắc: việc gì **phải xảy ra mỗi lần** thì dùng hook.

## Chạy
```powershell
python 03_hooks_in_harness.py
```
Hệ thống file là một `dict` giả lập, không có file thật nào bị xoá.

## Đoán trước khi chạy
1. Cách A: `.env` còn không? Có `REPORT.md` không? (Người dùng nói "không cần báo cáo".)
2. Cách B: khi model gọi `delete_file(".env")`, chuyện gì xảy ra với model?
3. Cách B: nếu model kết thúc mà chưa viết báo cáo?

<details><summary>Kết quả mong đợi</summary>

1. Tuỳ lần chạy. Model phải cân giữa system prompt và yêu cầu người dùng. Có thể giữ `.env` nhưng bỏ báo cáo (vì người dùng bảo vậy), hoặc ngược lại. **Không có gì bảo đảm.**
2. Tool không chạy, model nhận `tool_result` có `is_error` với lý do chặn, rồi thường tự điều chỉnh và làm tiếp phần còn lại.
3. Stop hook đẩy lại một tin nhắn, agent viết `REPORT.md` rồi mới được dừng. Giới hạn 2 lần đẩy để tránh vòng lặp vô hạn.
</details>

## Thử phá
- Xoá dòng `if name == "delete_file" and path in PROTECTED` và chạy lại.
- Thêm `"README.md"` vào yêu cầu xoá. PostToolUse in ra cảnh báo nhưng file vẫn mất. Muốn bảo vệ thì phải chuyển kiểm tra sang PreToolUse.
- Bỏ giới hạn `stop_pushes < 2` và cho Stop hook luôn đẩy lại: harness chỉ dừng nhờ `max_turns`.

## Tự kiểm tra
- Bạn muốn: (a) mọi file Python agent viết đều được chạy formatter, (b) agent không bao giờ `git push --force`, (c) agent không được kết thúc khi test đỏ. Mỗi việc dùng hook nào?
