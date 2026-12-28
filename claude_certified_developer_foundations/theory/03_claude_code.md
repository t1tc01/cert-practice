# Mảng 3: Claude Code

> Vận hành đúng trên các surface và scope, và chọn cơ chế mở rộng khớp với nhu cầu.

Thực hành: [lab hook thật](../lab_agents_workflows/04_claude_code_hooks/README.md) và các bài tập cuối trang.

## 1. Định nghĩa gốc

**Claude Code** là một harness (xem [bài 0b](00_nen_tang.md)) do Anthropic xây: nó bọc Claude bằng tool đọc/sửa file, chạy lệnh, quản lý context và hệ thống quyền.

| Khái niệm | Định nghĩa |
|---|---|
| **Surface** | Nơi bạn dùng nó: terminal, IDE, app desktop, web, CI |
| **Scope** | Phạm vi áp dụng của một cấu hình: tổ chức, dự án, cá nhân |
| **Session** | Một cuộc làm việc có context riêng, mở lại được |
| **Interactive / headless** | Có người trả lời câu hỏi quyền / chạy một phát bằng `claude -p`, không có ai trả lời |
| **Workspace trust** | Bạn xác nhận tin thư mục này, nhờ đó một số cấu hình của repo mới có hiệu lực |
| **Permission rule** | Luật `allow`, `ask`, `deny` cho một tool hoặc một mẫu lệnh |
| **Permission mode** | Mức hỏi mặc định của cả phiên |

## 2. CLAUDE.md: context thường trực

`CLAUDE.md` là file chỉ dẫn được nạp vào context. Nó là **chữ trong prompt**, tức là đề nghị, không phải cưỡng chế.

| File | Phạm vi | Nạp khi nào |
|---|---|---|
| Managed `CLAUDE.md` | Toàn tổ chức | Lúc mở phiên |
| `~/.claude/CLAUDE.md` | Bạn, mọi dự án | Lúc mở phiên |
| `./CLAUDE.md` hoặc `./.claude/CLAUDE.md` | Cả đội, dự án này | Lúc mở phiên |
| `./CLAUDE.local.md` | Bạn, dự án này | Lúc mở phiên |
| `thu_muc_con/CLAUDE.md` | Cây con đó | **Khi Claude làm việc với file trong đó** |

- Giữ ngắn, mục tiêu **dưới 200 dòng**. Dài thì tốn context và bị tuân theo kém hơn.
- `@duong/dan` để import file khác. Import giúp gọn chứ **không** giảm token, vì nội dung vẫn được nạp cùng lúc.
- Sau `/compact`, `CLAUDE.md` ở gốc dự án được đọc lại từ đĩa. Chỉ dẫn bạn chỉ nói trong chat thì có thể mất.

**Nên ghi:** lệnh build/test, quy ước, kiến trúc, điều dễ nhầm. **Không nên ghi:** quy trình dài chỉ thỉnh thoảng dùng (→ Skill), luật cho một loại file (→ rules file), điều bắt buộc mỗi lần (→ hook).

## 3. Settings và thứ tự ưu tiên

```
cao nhất  Managed settings              công ty áp, không ai ghi đè
          Command line                  --settings, cờ cho một phiên
          .claude/settings.local.json   cá nhân, dự án này, không commit
          .claude/settings.json         cả đội, commit
thấp nhất ~/.claude/settings.json       cá nhân, mọi dự án
```

- **Giá trị đơn** (như `model`): scope cao hơn thắng.
- **Danh sách** (như `permissions.allow`): **gộp** từ mọi scope.
- **Luật quyền** xét theo thứ tự **deny → ask → allow**, khớp cái nào trước thì dùng cái đó. Allow cụ thể hơn cũng không thắng được deny.

```json
{
  "permissions": {
    "allow": ["Bash(npm run test *)"],
    "ask":   ["Bash(git push *)"],
    "deny":  ["Read(./.env)", "Read(./secrets/**)"]
  }
}
```

Dấu cách trước `*` có nghĩa: `Bash(git commit *)` không khớp `git commit-tree`, còn `Bash(git commit*)` thì có.

**Giới hạn của deny rule:** `Read(./.env)` chặn tool đọc file và các lệnh Bash quen thuộc mà Claude Code nhận ra (`cat`, `head`...), nhưng không chặn được một script Python tự mở file. Cần chắc chắn thì thêm sandbox. Đây là lý do phải xếp lớp ([mảng 7](07_security_safety.md)).

## 4. Permission mode

| Mode | Hành vi | Dùng khi |
|---|---|---|
| `default` (Manual) | Hỏi trước hầu hết các lần sửa và chạy lệnh | Mặc định |
| `acceptEdits` | Tự nhận sửa file và lệnh file cơ bản trong thư mục làm việc | Bạn sẽ xem lại diff |
| `plan` | Khám phá và đề xuất kế hoạch, không sửa mã nguồn | Việc lớn, chưa rõ hướng |
| `auto` | Classifier xét thay vì hỏi bạn | Muốn ít bị hỏi mà vẫn có lớp soát |
| `dontAsk` | Từ chối mọi thứ đáng lẽ phải hỏi | CI khoá chặt |
| `bypassPermissions` | Bỏ qua gần hết việc hỏi | **Chỉ** trong container hoặc VM cô lập |

## 5. Headless và CI

```bash
claude -p "Chạy test và tóm tắt lỗi" \
  --allowedTools "Read,Bash(npm test)" \
  --output-format json
```

| Cờ | Tác dụng |
|---|---|
| `-p` | Chạy một lượt rồi thoát |
| `--allowedTools` | Quyền **hẹp**, đúng thứ công việc cần |
| `--output-format` | `text`, `json` (kết quả, session id, chi phí), `stream-json` (từng sự kiện một dòng) |
| `--json-schema` | Ép kết quả theo schema, đọc ở trường `structured_output` |
| `--resume <id>` / `--continue` | Tiếp phiên cụ thể / phiên gần nhất |
| `--bare` | Không nạp hook, skill, MCP, CLAUDE.md. Khởi động nhanh, nhưng **hook cũng không chạy** |

Trong script, kiểm tra trường `is_error` trước khi tin `result`.

**Trust trong `-p`, thư mục chưa từng trust:**

| Thứ repo cung cấp | Có hiệu lực? |
|---|---|
| `permissions.allow` trong `.claude/settings.json` | **Không** |
| `permissions.deny`, `ask` | Có |
| Hook | Có |

Hệ quả bảo mật: chạy `claude -p` trong repo lạ là chạy hook của repo đó. Đừng làm với code bạn chưa đọc.

## 6. Quản lý phiên dài

| Lệnh | Làm gì | Dùng khi |
|---|---|---|
| `/compact [ghi chú]` | Tóm tắt lịch sử, giữ tiếp phiên | Cùng việc, context đã đầy |
| `/clear` | Xoá context, bắt đầu mới | Chuyển sang việc **không liên quan** |
| `/resume`, `claude --resume` | Mở lại phiên cũ | Quay lại việc dở |

Khi compact, nói rõ cần giữ gì: `/compact giữ quyết định về schema và danh sách việc còn mở`.

## 7. Chọn cơ chế mở rộng

| Cơ chế | Bản chất | Nạp / chạy khi nào | Chọn khi |
|---|---|---|---|
| **CLAUDE.md** | Chữ | Mọi phiên | Sự thật luôn liên quan |
| **Rules file** (`.claude/rules/*.md` có `paths:`) | Chữ | Khi đụng tới file khớp mẫu | Luật chỉ cho một phần code |
| **Skill** (`.claude/skills/<tên>/SKILL.md`) | Chữ + script | Mô tả luôn có, **thân bài chỉ nạp khi dùng** | Quy trình lặp lại, thỉnh thoảng |
| **Hook** | Code | **Mỗi lần** sự kiện xảy ra | Phải xảy ra, không ngoại lệ |
| **Subagent** (`.claude/agents/*.md`) | Agent riêng | Khi được giao việc | Việc nhiễu, chuyên biệt, cần ít tool |
| **Slash command** | Cách gọi theo tên | Khi gõ `/tên` | Con người chủ động kích hoạt |
| **MCP server** | Kết nối | Khi model gọi tool | Cần nói chuyện với hệ thống ngoài |
| **Plugin** | Gói phân phối | Khi cài và bật | Chia sẻ các thứ trên cho nhiều dự án, có phiên bản |

```
Phải xảy ra MỖI lần?                 → Hook
Là sự thật luôn đúng cho dự án?      → CLAUDE.md
Chỉ đúng với một nhóm file?          → Rules file
Là quy trình thỉnh thoảng mới dùng?  → Skill
Việc nhiễu, cần context riêng?       → Subagent
Cần dữ liệu từ hệ thống ngoài?       → MCP server
Muốn phân phối cho nhiều repo?       → Plugin
```

### Skill và slash command
Custom command đã gộp vào Skill: skill tên `deploy` được gọi bằng `/deploy`. File cũ trong `.claude/commands/` vẫn chạy.

```markdown
---
name: deploy
description: Triển khai lên production theo checklist của đội
disable-model-invocation: true
---
1. Chạy test
2. Build
3. Đẩy lên và kiểm tra health
```

| Frontmatter | Người gọi được | Claude tự gọi được |
|---|---|---|
| (mặc định) | Có | Có |
| `disable-model-invocation: true` | Có | **Không** |
| `user-invocable: false` | Không | Có |

Quy trình có tác dụng phụ (deploy, gửi thư) nên đặt `disable-model-invocation: true`.

## 8. Bài tập thực hành
Tạo một thư mục tạm ngoài repo này rồi thử:

1. **Rules file:** tạo `.claude/rules/tests.md` với frontmatter `paths: ["**/*_test.py"]` và một quy ước. Mở file test và file thường, so sánh.
2. **Skill:** tạo skill `deploy` như trên. Yêu cầu "deploy giúp tôi", rồi gõ `/deploy`. Cái nào kích hoạt?
3. **Deny thắng allow:** đặt `allow: ["Bash(git *)"]` và `deny: ["Bash(git push *)"]`. Yêu cầu push.
4. **Headless:** chạy `claude -p "Tóm tắt README" --allowedTools "Read" --output-format json` và tìm `result`, `session_id`.

## Tự kiểm tra
1. "Format file sau mỗi lần Claude sửa": CLAUDE.md, Skill hay hook?
2. User settings đặt allow, managed settings đặt deny cho cùng lệnh. Ai thắng, và vì sao có hai lý do?
3. Đội muốn dùng chung 3 skill, 2 hook và một MCP server cho 20 repo. Dùng gì?

<details><summary>Đáp án</summary>

1. Hook `PostToolUse` với matcher `Edit|Write`. "Mỗi lần" là tín hiệu của hook.
2. Deny thắng: deny luôn được xét trước allow, và managed nằm trên user.
3. Plugin, phân phối qua marketplace, để cập nhật có phiên bản thay vì chép tay 20 lần.
</details>

Tiếp theo: [Mảng 4: Eval, Testing, Debugging](04_eval_testing_debugging.md)
