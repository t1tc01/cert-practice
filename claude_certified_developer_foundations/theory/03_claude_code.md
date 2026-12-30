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

**File cấp dưới không ghi đè file cấp trên.** Mọi `CLAUDE.md` và `CLAUDE.local.md` được **nối lại** với nhau. Hai câu trái nhau thì Claude có thể theo câu nào cũng được, nên phải xoá một câu, đừng thêm câu thứ ba "ưu tiên câu này".

| Triệu chứng | Nguyên nhân | Sửa |
|---|---|---|
| Quy ước ở `api/CLAUDE.md` bị bỏ qua khi tạo file ở `web/` | File thư mục con chỉ nạp khi làm việc trong đó | Luật dùng cho cả repo thì đưa lên file gốc |
| "Viết code sạch" không có tác dụng | Câu không kiểm tra được | "Hàm tối đa 40 dòng. Chạy `npm run lint` trước khi báo xong" |
| Đã ghi "không sửa `migrations/`" mà vẫn bị sửa | `CLAUDE.md` chỉ là lời đề nghị | Hook `PreToolUse` hoặc deny rule |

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

### Sửa settings mà không thấy đổi

- File settings là **JSON chặt**: không có ghi chú `//`, không có dấu phẩy thừa. Sai cú pháp thì cả file đó không được dùng.
- `/status` cho biết những nguồn settings nào đang có hiệu lực. Đây là bước đầu tiên khi "luật của tôi không chạy".
- Phần lớn khoá được nạp lại ngay khi lưu. `model` và `effortLevel` thì chỉ đọc **lúc mở phiên**: đang mở thì dùng `/model`, `/effort`.
- Vì danh sách được **gộp**, thêm luật `deny` cho riêng CI chỉ cần một file nhỏ truyền qua `--settings`. Không phải chép lại cả file của dự án.
- Hook dùng chung phải nằm trong `.claude/settings.json` **đã commit**. Để ở `settings.local.json` thì chỉ máy bạn có.

### Chọn model cho phiên và cho cả đội

Ưu tiên từ cao xuống: `/model` → `--model` → biến `ANTHROPIC_MODEL` → `model` trong settings.

| Yêu cầu | Dùng |
|---|---|
| Đặt `model` trong settings mà vẫn chạy model khác | Tìm biến `ANTHROPIC_MODEL` trong shell |
| Cả đội mở phiên bằng đúng một phiên bản | Ghi **ID đầy đủ** ở `model`. Alias như `opus` tự đổi theo thời gian. Người dùng vẫn đổi được bằng `/model` |
| Chạy qua Bedrock | Ghim `ANTHROPIC_DEFAULT_OPUS_MODEL` và các biến tương tự bằng ID của Bedrock |
| Công ty chỉ cho dùng vài model | `availableModels` **kèm** `enforceAvailableModels: true` trong managed settings. Thiếu khoá thứ hai thì mục Default vẫn có thể trỏ tới model bị cấm |

### Chính sách cho cả công ty

| | Managed `CLAUDE.md` | Managed settings |
|---|---|---|
| Bản chất | Chỉ dẫn | **Cưỡng chế** |
| Ví dụ | "Viết commit bằng tiếng Anh" | Cấm đọc `.env`, giới hạn model |

Managed settings có hai đường phát. **Server-managed** được tải từ Anthropic, hợp với phiên chạy trên cloud và máy không ai quản lý. **File đẩy qua MDM** được hệ điều hành bảo vệ nên chắc hơn trên laptop công ty, nhưng **không tới được phiên cloud**. Dùng cả hai loại máy thì cần cả hai đường, và phải ghi **đủ** chính sách ở mỗi nơi: mặc định hai nguồn không gộp, có server-managed thì phần lớn file MDM bị bỏ qua.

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

### Dừng một lần chạy

`kill` gửi SIGTERM: Claude Code thoát với mã **143**, lượt đang làm bỏ dở và **không có kết quả**. Muốn kết thúc lượt cho gọn thì gửi SIGINT, hoặc gọi `interrupt()` của Agent SDK, trước khi dừng process.

### GitHub Actions

`/install-github-app` cài app, tạo secret và soạn sẵn một pull request chứa file workflow. **Merge pull request đó** thì workflow mới chạy. Hai cách chạy khác nhau ở đúng một input:

| Trong workflow | Claude chạy khi |
|---|---|
| Có input `prompt` | Workflow kích hoạt, ví dụ mỗi pull request |
| Không có `prompt` | Có người nhắc `@claude` trong bình luận |

Key nằm trong **repository secret**, không ghi vào file YAML.

## 6. Quản lý phiên dài

| Lệnh | Làm gì | Dùng khi |
|---|---|---|
| `/compact [ghi chú]` | Tóm tắt lịch sử, giữ tiếp phiên | Cùng việc, context đã đầy |
| `/clear` | Xoá context, bắt đầu mới | Chuyển sang việc **không liên quan**, hoặc phiên đầy các lần thử sai |
| `/context` | Xem thứ gì đang chiếm chỗ | Trước khi chọn một trong hai lệnh trên |
| `/resume`, `claude --resume` | Mở lại phiên cũ | Quay lại việc dở |

Khi compact, nói rõ cần giữ gì: `/compact giữ quyết định về schema và danh sách việc còn mở`.

### `/compact` hay `/clear`?

Hỏi: **lịch sử này còn có ích không?**

| Tình huống | Lệnh | Vì sao |
|---|---|---|
| Lịch sử có ích nhưng quá dài | `/compact` kèm lời dặn | Giữ quyết định, bỏ log |
| Đã sửa Claude **hai lần** cùng một lỗi mà vẫn sai, context còn trống nhiều | `/clear`, rồi viết **một** prompt gồm yêu cầu và điều đã học được | Các bản sai còn đó thì nó cứ dựa vào. Tóm tắt vẫn có thể mang theo hướng sai |
| Gỡ lỗi bốn tiếng, chưa xong, Claude lặp lại hướng đã loại | Cho nó ghi file: điều đã chắc, hướng **đã loại kèm bằng chứng**, việc tiếp theo. Bạn duyệt, rồi `/clear` | Giữ kiến thức, bỏ nhiễu |

### Sau khi compact còn lại gì

| Thứ | Sau compact |
|---|---|
| `CLAUDE.md` ở gốc dự án, rule không có `paths:` | Đọc lại từ đĩa, còn đủ |
| `CLAUDE.md` thư mục con, rule có `paths:` | Nạp lại khi đụng tới file liên quan |
| Điều chỉ nói trong chat | Có thể mất |
| Skill đã gọi | Chỉ giữ **khoảng 5.000 token đầu** của mỗi skill, tổng 25.000. Skill gọi từ lâu có thể mất hẳn |

- **Claude quên mục cuối của một skill dài?** Gọi lại skill là có đủ nội dung. Để lâu dài thì chuyển luật quan trọng lên **đầu** `SKILL.md`.
- **Quy ước thống nhất miệng từ đầu phiên?** Ghi vào `CLAUDE.md`. Lời dặn kèm `/compact` chỉ đi cùng lần đó, các lần tự compact sau không có gì bảo đảm.
- **Subagent không theo quy ước đó?** Nó không thấy hội thoại. Viết quy ước vào prompt giao việc là chắc nhất. Ghi vào `CLAUDE.md` cũng được, trừ Explore, Plan và subagent bật `omitClaudeMd`, vì chúng không đọc file này.

Nguồn: [Context window, mục "What survives compaction"](https://code.claude.com/docs/en/context-window#what-survives-compaction) · [Skills, mục "Skill content lifecycle"](https://code.claude.com/docs/en/skills#skill-content-lifecycle) · [Best practices](https://code.claude.com/docs/en/best-practices)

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
| **Output style** | Chữ | Mọi câu trả lời trong phiên | Đổi **giọng, độ dài, vai trò** |
| **Plugin** | Gói phân phối | Khi cài và bật | Chia sẻ các thứ trên cho nhiều dự án, có phiên bản |

```
Phải xảy ra MỖI lần?                 → Hook
Là sự thật luôn đúng cho dự án?      → CLAUDE.md
Chỉ đúng với một nhóm file?          → Rules file
Là quy trình thỉnh thoảng mới dùng?  → Skill
Việc nhiễu, cần context riêng?       → Subagent
Cần dữ liệu từ hệ thống ngoài?       → MCP server
Muốn đổi cách nói của MỌI câu?       → Output style
Muốn phân phối cho nhiều repo?       → Plugin
```

### Output style: đổi cách nói, không đổi việc làm

Người mới vào đội muốn Claude **luôn** giải thích lý do sau mỗi thay đổi. Đây là yêu cầu cho *mọi câu trả lời*, nên dùng output style: `/output-style explanatory`. Các kiểu có sẵn: Default, Proactive, Concise, Explanatory, Learning.

Tự viết thì đặt file ở `.claude/output-styles/`:

```markdown
---
name: Ngắn cho quản lý
description: Kết luận trước, không thuật ngữ
keep-coding-instructions: true
---
Câu đầu tiên là kết luận. Tối đa năm câu. Giải thích mọi từ kỹ thuật.
```

Với system prompt **đầy đủ**, thiếu `keep-coding-instructions: true` thì kiểu tự viết sẽ bỏ phần chỉ dẫn lập trình có sẵn của Claude Code. Model mới mặc định dùng system prompt bản ngắn, vốn không có phần đó, nên trường này không có tác dụng. Muốn dùng bản đầy đủ thì đặt `CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT=0`.

Output style vẫn chỉ là chữ: việc bắt buộc thì dùng hook.

Nguồn: [Output styles](https://code.claude.com/docs/en/output-styles)

### Hook dùng model để phán đoán

"Đã làm xong hết việc được giao chưa?" không kiểm tra được bằng một lệnh shell. Hook có `type: "prompt"` gửi câu hỏi cho một model Claude, và model trả `ok` đúng hoặc sai:

```json
{
  "hooks": {
    "Stop": [{"hooks": [{
      "type": "prompt",
      "prompt": "Mọi việc được giao đã xong chưa? Chưa thì trả {\"ok\": false, \"reason\": \"còn thiếu gì\"}."
    }]}]
  }
}
```

Ở sự kiện `Stop`, `ok: false` làm Claude **làm tiếp** với `reason` làm chỉ dẫn. Để khỏi lặp mãi, Claude vẫn được dừng khi model trả thêm `impossible: true`, hoặc sau 8 lần làm tiếp liên tục. Việc kiểm tra được bằng code, như "test phải đạt", thì vẫn nên dùng hook dạng lệnh.

Nguồn: [Hooks guide, mục "Prompt-based hooks"](https://code.claude.com/docs/en/hooks-guide#prompt-based-hooks)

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

### Viết skill cho đúng

Lúc mở phiên, Claude chỉ thấy **tên và mô tả**. Dùng tới mới đọc `SKILL.md`, cần nữa mới mở file đi kèm. Cách nạp dần này (*progressive disclosure*) sinh ra bốn lời khuyên:

- **Skill không được gọi?** Sửa `description`: làm gì, **khi nào dùng**, kèm những từ người dùng hay nói. Sửa thân bài vô ích, vì Claude chưa đọc tới.
- **`SKILL.md` dài?** Giữ dưới 500 dòng. Tách phần tra cứu sang file riêng và nói rõ khi nào mở file nào.
- **Skill dùng tool MCP?** Viết tên đầy đủ `TenServer:ten_tool`. Trong hook và luật quyền thì vẫn là `mcp__server__tool`.
- **Skill đọc rất nhiều?** `context: fork` cho nó chạy trong subagent, để phiên chính không bị đầy.

Skill của người lạ có thể chứa lệnh độc. Đọc hết mọi file, gồm cả script, trước khi cài.

### Plugin

| Việc | Cách làm |
|---|---|
| Thử plugin đang viết | `claude --plugin-dir ./my-plugin`, sửa xong thì `/reload-plugins` |
| Plugin cần plugin khác | Khai báo `dependencies`, ghim khoảng phiên bản. `~2.1.0` nhận 2.1.x, không nhận 2.2 |
| Đồng đội vẫn chạy bản cũ | Marketplace bên thứ ba mặc định **không tự cập nhật**. Bật auto-update, hoặc chạy `claude plugin update <plugin>@<marketplace>` |
| Plugin tốn bao nhiêu context | `claude plugin details <tên>`, dòng `Always-on` |
| Dọn plugin thừa | Mục **Not used recently** trong tab Installed của `/plugin` |
| Tắt plugin của dự án cho riêng mình | **Disable for me**: ghi `false` vào `.claude/settings.local.json`, đồng đội không bị ảnh hưởng |

### Thói quen làm việc hiệu quả

- **Nêu phạm vi và một ví dụ có sẵn:** "Thêm trang đổi mật khẩu, làm theo `pages/doi-email.tsx`, chưa đụng tới API".
- **Tái cấu trúc code cũ:** viết test ghi lại hành vi hiện tại → `plan` → sửa từng bước nhỏ, mỗi bước chạy test rồi commit.
- **GitHub:** cài CLI `gh` là đủ. Nó tốn ít context hơn một MCP server.
- **Ngôn ngữ có kiểu, repo lớn:** plugin *code intelligence* cho Claude nhảy thẳng tới định nghĩa thay vì đọc nhiều file, và báo lỗi kiểu ngay sau khi sửa.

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

## Nguồn
Các mục bổ sung ở phần 2, 3, 5 và 7 đối chiếu với tài liệu chính thức ngày 29/12/2026: [Settings](https://code.claude.com/docs/en/settings) · [Memory](https://code.claude.com/docs/en/memory) · [Model](https://code.claude.com/docs/en/model-config) · [Server-managed settings](https://code.claude.com/docs/en/server-managed-settings) · [Headless](https://code.claude.com/docs/en/headless) · [GitHub Actions](https://code.claude.com/docs/en/github-actions) · [Skills](https://code.claude.com/docs/en/skills) · [Plugins](https://code.claude.com/docs/en/discover-plugins)

Tiếp theo: [Mảng 4: Eval, Testing, Debugging](04_eval_testing_debugging.md)
