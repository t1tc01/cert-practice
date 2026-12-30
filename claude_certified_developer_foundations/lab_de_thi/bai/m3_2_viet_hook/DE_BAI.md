# Lab 3.2: Viết hook cho đúng

**Tình huống:** nhà sách Hải Âu dùng Claude Code để làm app bán sách, cả đội dùng Windows và Mac. Đội đã viết ba hook. Hook có chạy, có in cảnh báo, vậy mà số điện thoại thật vẫn lọt vào dữ liệu mẫu, key vẫn được commit, và có hôm Claude làm mãi không dừng.

## File

| Ở đây | Ngoài đời | Việc của nó |
|---|---|---|
| `settings.json` | `.claude/settings.json` | Khai báo hook |
| `hooks/chan_so_that.py` | `.claude/hooks/...` | Không cho ghi số điện thoại thật vào thư mục `du_lieu_mau/` |
| `hooks/kiem_commit.py` | `.claude/hooks/...` | Quét key trước khi `git commit`. Có key thì không cho commit |
| `hooks/nhac_viec.py` | `.claude/hooks/...` | Claude định dừng mà `viec.md` còn dòng `- [ ]` thì nhắc làm tiếp |
| `cong_cu/quet_khoa.py` | `cong_cu/quet_khoa.py` | Máy quét key có sẵn, chạy khoảng 4 giây. **Không cần sửa** |

## Việc của bạn

Sửa `settings.json` và ba file trong `hooks/` tới khi `python cham.py 3.2` xanh hết. Yêu cầu:

- Ghi số điện thoại thật vào `du_lieu_mau/` phải bị chặn **trước khi** file nằm trên đĩa, dù Claude dùng tool Write hay Edit, trên Windows hay Mac. Số thật là 10 chữ số bắt đầu bằng 0
- Ghi ở thư mục khác, hoặc nội dung sạch, thì không bị cản
- Khi chặn, Claude phải đọc được **lý do** để đổi cách làm
- Commit có key phải bị chặn, dù Claude gõ lệnh qua tool Bash hay PowerShell. Commit sạch thì đi tiếp
- Máy quét chậm. Lệnh không phải `git commit` thì không phải chờ nó, tool không chạy lệnh shell thì không gọi tới hook này
- Script chặn bị hỏng, hoặc nhận đầu vào không đọc được, thì hành động phải bị chặn chứ không được lọt qua
- Còn việc dở thì Claude bị giữ lại **một lần**. Lần dừng sau phải được dừng

Đầu vào của hook là JSON ở stdin. Ví dụ khi Claude ghi file:

```json
{"hook_event_name": "PreToolUse", "tool_name": "Write",
 "tool_input": {"file_path": "C:\\hai-au\\du_lieu_mau\\khach.csv", "content": "..."}}
```

Tool Edit gửi `file_path`, `old_string`, `new_string`. Tool Bash và PowerShell gửi `command`. Sự kiện `Stop` có trường `stop_hook_active`.
