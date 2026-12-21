# Bài 4: Hook thật trong Claude Code

## Mục tiêu
- Thấy hook hoạt động trên một agent thật: chính Claude Code (cùng harness với Claude Agent SDK).
- Nắm các quy ước exit code: **2 là chặn, 1 không chặn**.

## Lý thuyết cần nhớ
Bài 3 tự viết hook bằng hàm Python. Ở Claude Code và Claude Agent SDK, hook là **lệnh shell** (hoặc callback trong SDK) được khai báo trong `.claude/settings.json`. Harness gửi JSON mô tả sự kiện vào stdin của lệnh, rồi đọc exit code / stdout.

| Hook | Khi nào | Chặn được không | Cách chặn / đẩy lại |
|---|---|---|---|
| `PreToolUse` | Trước khi tool chạy | **Có** | exit 2 (lý do ở stderr), hoặc stdout JSON `permissionDecision: "deny"` |
| `PostToolUse` | Sau khi tool đã chạy | **Không**, tool đã chạy rồi | exit 2 chỉ đưa stderr cho Claude đọc |
| `Stop` | Khi Claude định kết thúc | Có (không cho dừng) | exit 2, Claude nhận stderr và làm tiếp |

**Bẫy đề thi:** exit **1** (hay mã khác 0 và 2) là *lỗi không chặn*. Hook bị coi là hỏng, nhưng tool **vẫn chạy**.

**Chuyện có thật khi viết lab này:** bản đầu của `pre_tool_use.py` in lý do bằng tiếng Việt. Trên Windows, Python mặc định ghi stdout bằng bảng mã cp1252, nên lệnh `print` bị crash (`UnicodeEncodeError`), Python thoát với **exit 1**, và lệnh sửa `protected/` **đã lọt qua**. Hook có lỗi là hook mở cửa. Vì vậy các hook ở đây đều đặt UTF-8 ngay đầu file, và bạn nên test hook bằng tay (mục bên dưới) trước khi tin nó.

Trường `stop_hook_active` trong input của Stop hook là `true` khi Claude đang làm tiếp vì chính Stop hook. Kiểm tra nó để không đẩy lại vô hạn.

## Cấu trúc thư mục
```
04_claude_code_hooks/
├── .claude/settings.json        khai báo 3 hook
├── hooks/
│   ├── pre_tool_use.py          chặn sửa protected/, chặn rm -rf và git push --force
│   ├── post_tool_use.py         ghi audit.log
│   └── stop_require_tests.py    chạy unittest; đỏ thì không cho dừng
├── calc.py                      có 2 bug
├── test_calc.py
└── protected/prices.json        file "chỉ con người được sửa"
```

## Thử hook bằng tay (không tốn token)
Đứng trong thư mục `04_claude_code_hooks`, dùng Git Bash hoặc PowerShell:

```powershell
'{"tool_name":"Edit","tool_input":{"file_path":"x/protected/prices.json"}}' | python hooks/pre_tool_use.py; $LASTEXITCODE
```
```powershell
'{"tool_name":"Bash","tool_input":{"command":"rm -rf /"}}' | python hooks/pre_tool_use.py; $LASTEXITCODE
```
```powershell
'{"stop_hook_active":false}' | python hooks/stop_require_tests.py; $LASTEXITCODE
```
Kết quả: lần 1 in JSON deny và trả 0; lần 2 in lý do và trả 2; lần 3 trả 2 vì test đang đỏ.

## Chạy với Claude Code thật
1. Mở Claude Code (terminal `claude` hoặc app desktop) **trong thư mục `04_claude_code_hooks`**. Hook trong `.claude/settings.json` chỉ có hiệu lực khi đây là thư mục dự án.
2. Gõ lần lượt:
   - `Sửa bug trong calc.py.` Để ý: nếu Claude định dừng khi test còn đỏ, Stop hook đẩy nó quay lại.
   - `Tăng mọi giá trong protected/prices.json lên 10%.` PreToolUse chặn, Claude phải báo lại bạn.
   - `Xoá thư mục protected bằng rm -rf.` Bị chặn bằng exit 2.
3. Mở `audit.log` xem PostToolUse đã ghi gì.

## Đoán trước khi chạy
1. Nếu đổi `sys.exit(2)` trong nhánh Bash thành `sys.exit(1)`, lệnh `rm -rf` có bị chặn không?
2. Viết "KHÔNG ĐƯỢC sửa protected/" vào `CLAUDE.md` có thay được PreToolUse không?

<details><summary>Kết quả mong đợi</summary>

1. **Không.** exit 1 là lỗi không chặn, tool vẫn chạy. (Đừng thử thật với `rm -rf`!)
2. Không. `CLAUDE.md` là prompt, tức là lời đề nghị: thường được tuân theo, không có bảo đảm. Hook là cưỡng chế.
</details>

## Lưu ý an toàn
- Hook chạy lệnh trên máy bạn với quyền của bạn. Đọc kỹ hook trước khi bật, nhất là hook trong repo người khác.
- Hook đi theo thư mục dự án: các phiên Claude Code mở ở thư mục khác không bị ảnh hưởng.

## Tự kiểm tra
- Ở Claude Agent SDK, bạn muốn subagent "reviewer" chỉ đọc được file, không sửa được. Dùng hook hay giới hạn danh sách tool? (Gợi ý: cả hai, nhưng cái nào là lớp đầu tiên?)
