# Đề ôn mảng 3: Claude Code

> Biết file nào được nạp lúc nào, ai nhìn thấy cấu hình nào, cơ chế nào chỉ đề nghị và cơ chế nào chặn được thật.

Ôn cho [bài 03](03_claude_code.md), cùng vài ý về subagent ở [bài 1b](01b_agent_sdk.md).

Các tình huống ở đây là **tự soạn**, bám theo những ý mà bộ câu hỏi luyện mảng này hay kiểm tra. Đây không phải bản dịch và không phải câu hỏi thi thật.

- 45 câu chọn một, 5 câu ghi rõ **Chọn hai**. Câu chọn hai phải đúng cả hai mới tính điểm.
- Các chủ đề được trộn lẫn. Tên chủ đề nằm trong đáp án để không lộ gợi ý.
- Chia 3 phần. Ghi câu trả lời ra giấy, xong một phần mới mở đáp án.
- Câu nào đoán thì đánh dấu lại, kể cả khi đoán đúng.

## Cách đọc ví dụ code

Mỗi đáp án có một ví dụ ngắn. Để khỏi lặp lại, các ví dụ Python ngầm có sẵn đoạn này ở đầu:

```python
import anthropic

client = anthropic.Anthropic()            # đọc API key từ biến môi trường ANTHROPIC_API_KEY
MODEL = "claude-opus-5-6"

def lay_chu(response):
    """Ghép các khối chữ. Không dùng content[0], vì khối đầu có thể là thinking."""
    return "".join(khoi.text for khoi in response.content if khoi.type == "text")
```

- Ví dụ về agent dùng thêm thư viện `claude_agent_sdk` (`query`, `ClaudeAgentOptions`, `HookMatcher`...).
- Tên hàm tiếng Việt như `trich_truong`, `luu_ban_ghi`, `db.lay` là phần **bạn tự viết** trong app của mình.
- `# SAI` là cách làm gây lỗi trong đề, `# ĐÚNG` là cách sửa. Đây là đoạn trích để hiểu ý, không phải chương trình chạy được ngay.

---

## Phần 1: câu 1 đến 17

### Câu 1

Hook `Stop` chạy bộ test, trượt thì chặn để Claude sửa tiếp. Có test hỏng do mạng, và Claude bị giữ lại hết lần này tới lần khác. Script nên thêm gì?

- **A.** In thêm dòng "đây là lần cuối" ra stderr để Claude biết mà dừng.
- **B.** Đổi sang `SubagentStop` để hook chỉ chạy một lần cho mỗi phiên.
- **C.** Đọc `stop_hook_active` trong input, nếu là `true` thì `exit 0`.
- **D.** Ngủ 60 giây trước khi chạy test để mạng có thời gian ổn định.

<details><summary>Đáp án</summary>

**C.** Trường này cho biết Claude đang chạy tiếp vì chính hook `Stop` đã chặn. Dựa vào đó để không chặn mãi.

Bẫy: `SubagentStop` chạy khi một subagent xong việc, không phải khi phiên chính dừng.

**Ví dụ:**

```bash
#!/bin/bash
INPUT=$(cat)
if [ "$(echo "$INPUT" | jq -r '.stop_hook_active')" = "true" ]; then
  exit 0                                  # đã chặn một lần rồi, cho dừng
fi
if ! npm test > /tmp/test.log 2>&1; then
  tail -20 /tmp/test.log >&2
  exit 2                                  # chưa đạt, làm tiếp
fi
```

Chủ đề: Hook
</details>

### Câu 2

Claude vừa làm xong tính năng xuất PDF. Việc kế tiếp là sửa lỗi đăng nhập, không liên quan. Context đã đầy 70% bởi mã của phần PDF. Nên làm gì?

- **A.** `/rewind` về đầu phiên để lấy lại chỗ
- **B.** Cứ tiếp tục, còn 30% là đủ dùng
- **C.** `/compact`, để giữ bản tóm tắt phần PDF
- **D.** `/clear`

<details><summary>Đáp án</summary>

**D.** Lịch sử không còn ích cho việc mới thì bỏ hẳn. Bản tóm tắt về PDF chỉ là nhiễu.

Bẫy: `/rewind` có thể hoàn tác luôn mã nguồn vừa viết.

**Ví dụ:**

```text
Lịch sử này còn ích cho việc tiếp theo không?
  còn, chỉ là quá dài         → /compact giữ quyết định X và việc còn mở Y
  không (việc khác hẳn)       → /clear
  không (toàn lần thử sai)    → /clear, rồi viết một prompt gồm điều đã học được
```

Chủ đề: Phiên và context
</details>

### Câu 3

Một lập trình viên mệt vì bị hỏi quá nhiều, định bật `bypassPermissions` ngay trên laptop có credential thật. Hai cách nào giảm số lần hỏi mà vẫn an toàn hơn? (Chọn hai)

- **A.** Dùng chế độ `auto`, để classifier xét từng hành động thay cho việc hỏi.
- **B.** Thêm luật `allow: ["Bash(*)"]` để mọi lệnh shell đều được duyệt sẵn.
- **C.** Tắt các hook `PreToolUse` vì chúng cũng làm phiên bị ngắt quãng.
- **D.** Thêm luật `allow` hẹp cho các lệnh hay dùng, như `Bash(npm run test *)`.
- **E.** Bật `bypassPermissions` nhưng dặn trong `CLAUDE.md` là phải cẩn thận.

<details><summary>Đáp án</summary>

**A và D.** Một cách để máy xét thay người, một cách duyệt sẵn đúng thứ đã biết là vô hại.

Bẫy: `Bash(*)` gần như là bỏ qua quyền, chỉ khác tên.

**Ví dụ:**

```bash
# Cách 1: classifier xét thay vì hỏi
claude --permission-mode auto

# Cách 2: để Claude Code đọc lịch sử và gợi ý luật allow cho các lệnh chỉ đọc hay dùng
#   > /fewer-permission-prompts
```

Chủ đề: Quyền và permission mode
</details>

### Câu 4

Skill `phat-hanh` đẩy ứng dụng lên kho ứng dụng thật. Có lần Claude tự gọi nó khi người dùng chỉ hỏi "bản mới xong chưa?". Chỉ người mới được khởi động. Đặt gì?

- **A.** `disable-model-invocation: true`
- **B.** `user-invocable: false`
- **C.** `context: fork`
- **D.** `allowed-tools: Read`

<details><summary>Đáp án</summary>

**A.** Claude không tự gọi được nữa. Người dùng vẫn gõ `/phat-hanh` như thường.

Bẫy: `user-invocable: false` là chiều ngược lại: ẩn khỏi người dùng mà Claude vẫn gọi được.

**Ví dụ:**

```markdown
---
name: phat-hanh
description: Đẩy bản mới lên kho ứng dụng. Chỉ chạy khi người phụ trách gõ lệnh.
disable-model-invocation: true
---
1. Chạy toàn bộ test. Trượt thì dừng.
2. Tăng số phiên bản, build, tải lên.
```

Chủ đề: Skill
</details>

### Câu 5

Bạn và Claude đã thống nhất thiết kế trong một phiên dài. Bạn muốn thử một cách cài đặt khác, nhưng **giữ nguyên** phiên hiện tại để quay lại nếu hỏng. Dùng gì?

- **A.** `claude --resume <id> --fork-session`
- **B.** `/compact` rồi thử cách mới ngay trong phiên
- **C.** `/clear` rồi mô tả lại thiết kế
- **D.** Mở hai terminal cùng `--resume <id>`

<details><summary>Đáp án</summary>

**A.** Bản fork có id mới và mang theo lịch sử. Phiên gốc không bị thêm gì.

Bẫy: Hai terminal cùng mở một phiên thì hai mạch làm việc trộn vào một lịch sử.

**Ví dụ:**

```bash
claude --resume 7f3a21 --fork-session     # bản sao có id mới, phiên 7f3a21 giữ nguyên

# hoặc ngay trong phiên đang mở:
#   > /branch thu-dung-hang-doi
```

Chủ đề: Phiên và context
</details>

### Câu 6

Đội muốn Claude Code tra được trạng thái đơn hàng trong hệ thống ERP nội bộ có API riêng. Bốn người đã viết bốn đoạn `curl` khác nhau vào `CLAUDE.md`. Cách nào bền nhất?

- **A.** Xuất toàn bộ đơn hàng ra CSV mỗi tuần rồi commit vào repo.
- **B.** Tạo output style "ERP" mô tả cách đọc trạng thái đơn hàng.
- **C.** Dựng MCP server cho ERP và khai trong `.mcp.json` đã commit.
- **D.** Viết một đoạn `curl` chuẩn trong `CLAUDE.md` và ghi luôn API key vào đó.

<details><summary>Đáp án</summary>

**C.** Cần nói chuyện với hệ thống ngoài thì dùng MCP server. Một nơi bảo trì, cả đội dùng chung.

Bẫy: Key trong `CLAUDE.md` là key nằm trong Git và trong context.

**Ví dụ:**

```json
{
  "mcpServers": {
    "erp": {
      "type": "http",
      "url": "https://erp-mcp.congty.example/mcp",
      "headers": {"Authorization": "Bearer ${ERP_TOKEN}"}
    }
  }
}
```

Đây là `.mcp.json` ở gốc repo. Mỗi người đặt `ERP_TOKEN` riêng trên máy mình.

Chủ đề: Chọn cơ chế
</details>

### Câu 7

Hook `PreToolUse` phải chặn mọi lệnh có `DROP TABLE`. Script in "Bị cấm" ra stderr rồi `exit 1`. Lệnh vẫn chạy. Sửa gì?

- **A.** In câu "Bị cấm" ra stdout thay vì stderr.
- **B.** Chuyển hook sang `PostToolUse` để nó thấy cả kết quả.
- **C.** Đổi `exit 1` thành `exit 2`.
- **D.** Tăng `timeout` để hook có đủ thời gian chặn.

<details><summary>Đáp án</summary>

**C.** Exit 2 mới có nghĩa là chặn. Mã khác 0 còn lại chỉ báo hook gặp lỗi, và lệnh vẫn chạy.

Bẫy: Stderr đang đúng: đó là chỗ để Claude đọc được lý do.

**Ví dụ:**

```bash
#!/bin/bash
LENH=$(jq -r '.tool_input.command')
if echo "$LENH" | grep -qi 'drop table'; then
  echo "Không được xoá bảng. Hãy viết migration rồi nhờ người duyệt." >&2
  exit 2          # exit 1 thì lệnh VẪN chạy
fi
```

Chủ đề: Hook
</details>

### Câu 8

Phiên mở bằng `--worktree` không khởi động được server: thiếu `.env`. File này nằm trong `.gitignore`. Muốn mọi worktree mới tự có nó thì làm gì?

- **A.** Dán nội dung `.env` vào `CLAUDE.md` để Claude tự tạo lại file.
- **B.** Tạo `.worktreeinclude` ở gốc repo, có dòng `.env`.
- **C.** Bỏ `.env` khỏi `.gitignore` và commit nó để worktree nào cũng có.
- **D.** Chạy `git worktree add --force` để Git chép cả file bị bỏ qua.

<details><summary>Đáp án</summary>

**B.** Worktree là bản checkout mới, chỉ có file Git quản lý. File khớp mẫu trong `.worktreeinclude` sẽ được chép sang.

Bẫy: Commit `.env` là đưa bí mật vào lịch sử Git của mọi người.

**Ví dụ:**

```text
# .worktreeinclude (cú pháp giống .gitignore, commit file này được)
.env
.env.local
config/may_toi.json
```

Chủ đề: Phiên song song và cloud
</details>

### Câu 9

Bạn đóng gói plugin. Cài được, nhưng không skill nào hiện ra. Cấu trúc hiện tại: `.claude-plugin/plugin.json` và `.claude-plugin/skills/soat-hop-dong/SKILL.md`. Lỗi ở đâu?

- **A.** Thư mục `skills/` phải nằm ở gốc plugin, không nằm trong `.claude-plugin/`.
- **B.** `SKILL.md` phải đổi tên thành `soat-hop-dong.md` khi nằm trong plugin.
- **C.** `plugin.json` phải nằm trong thư mục `skills/`, cạnh các skill nó khai báo.
- **D.** Plugin không chứa được skill, phải chuyển skill thành file trong `commands/`.

<details><summary>Đáp án</summary>

**A.** Trong `.claude-plugin/` chỉ có manifest. `skills/`, `agents/`, `hooks/` và `.mcp.json` đều nằm ở gốc.

Bẫy: Plugin vẫn cài được nên dễ đi tìm lỗi trong nội dung skill.

**Ví dụ:**

```text
SAI                                    ĐÚNG
plugin/                                plugin/
└── .claude-plugin/                    ├── .claude-plugin/
    ├── plugin.json                    │   └── plugin.json
    └── skills/soat-hop-dong/...       └── skills/soat-hop-dong/SKILL.md

$ claude plugin validate ./plugin
```

Chủ đề: Plugin và subagent
</details>

### Câu 10

Bạn yêu cầu "cải thiện trang hồ sơ" và Claude sửa 14 file, đổi cả API. Bạn chỉ muốn thêm ô số điện thoại. Hai thay đổi nào trong **cách ra yêu cầu** giúp nhiều nhất? (Chọn hai)

- **A.** Yêu cầu Claude viết lại toàn bộ trang cho nhất quán, rồi tự bỏ phần thừa.
- **B.** Chuyển sang `bypassPermissions` để Claude khỏi bị ngắt giữa chừng.
- **C.** Chỉ ra một file có sẵn làm mẫu, ví dụ ô email trong cùng biểu mẫu.
- **D.** Nói rõ phạm vi: thêm ô nào, ở trang nào, và chưa đụng tới API.
- **E.** Thêm câu "hãy làm thật cẩn thận và chuyên nghiệp" vào cuối yêu cầu.

<details><summary>Đáp án</summary>

**C và D.** Yêu cầu mơ hồ thì Claude phải tự đoán phạm vi. Phạm vi và mẫu có sẵn chốt lại hai điều đó.

Bẫy: "Cẩn thận" không cho Claude biết thêm điều gì về thứ bạn muốn.

**Ví dụ:**

```text
MƠ HỒ:   Cải thiện trang hồ sơ.

RÕ:      Thêm ô "Số điện thoại" vào src/ho_so/BieuMau.tsx, ngay dưới ô email.
         Làm theo đúng cách ô email đang làm (nhãn, kiểm tra, thông báo lỗi).
         Chỉ sửa giao diện, chưa đụng tới API. Xong thì chạy npm test.
```

Chủ đề: Chọn cơ chế
</details>

### Câu 11

Đội chuyển nhiều việc sang phiên cloud và thấy Claude làm khác hẳn trên máy. Hai thứ nào **không** tới được phiên cloud? (Chọn hai)

- **A.** Skill cá nhân ở `~/.claude/skills/`.
- **B.** Skill ở `.claude/skills/` đã push lên GitHub.
- **C.** Luật quyền trong `.claude/settings.local.json`.
- **D.** Hook trong `.claude/settings.json` đã push lên GitHub.
- **E.** `CLAUDE.md` đã commit ở gốc repo.

<details><summary>Đáp án</summary>

**A và C.** Phiên cloud chạy trên bản clone mới. Thứ chỉ có trên máy bạn thì nó không thấy.

Bẫy: Chữ `local` trong tên file nghĩa là không commit, dù nó nằm trong thư mục dự án.

**Ví dụ:**

```text
                                   máy bạn   phiên cloud
CLAUDE.md (đã push)                   ✔          ✔
.claude/settings.json (đã push)       ✔          ✔
.claude/skills/ (đã push)             ✔          ✔
.claude/settings.local.json           ✔          ✘
~/.claude/ (settings, skills...)      ✔          ✘
```

Chủ đề: Phiên song song và cloud
</details>

### Câu 12

Skill `doi-tien` có mô tả: "Hỗ trợ tài chính". Người dùng hỏi "100 đô là bao nhiêu tiền Việt?" thì Claude tự tính, không dùng skill. Sửa ở đâu?

- **A.** Thêm ví dụ chi tiết vào thân bài `SKILL.md` để Claude hiểu cách đổi tiền.
- **B.** Đặt `disable-model-invocation: true` để skill luôn chạy khi có câu hỏi về tiền.
- **C.** Viết lại `description`: làm gì, dùng khi nào, kèm từ người dùng hay nói.
- **D.** Chuyển skill từ `.claude/skills/` sang `~/.claude/skills/` để nó được ưu tiên.

<details><summary>Đáp án</summary>

**C.** Lúc chọn skill, Claude chỉ thấy tên và mô tả. Thân bài chưa được đọc.

Bẫy: `disable-model-invocation: true` làm ngược lại: Claude không tự gọi được nữa.

**Ví dụ:**

```markdown
---
name: doi-tien
description: Đổi tiền giữa các loại ngoại tệ theo tỷ giá hôm nay. Dùng khi người dùng hỏi
  "bao nhiêu tiền Việt", "tỷ giá", hoặc nhắc tới đô, euro, yên kèm một con số.
---
```

Chủ đề: Skill
</details>

### Câu 13

Quy ước "mọi truy vấn phải có `tenant_id`" chỉ liên quan tới file trong `src/truy_van/`. Để trong `CLAUDE.md` thì phiên nào cũng tốn context. Đặt ở đâu?

- **A.** Managed settings, để quy ước áp cho mọi repo của công ty.
- **B.** Output style, để Claude luôn nhắc quy ước này khi trả lời.
- **C.** Skill `truy-van`, để lập trình viên gõ lệnh mỗi khi cần nhớ quy ước.
- **D.** Rules file có `paths: ["src/truy_van/**"]`, nạp khi Claude đụng tới file ở đó.

<details><summary>Đáp án</summary>

**D.** Luật cho một nhóm file thì để nó tự nạp khi Claude đụng tới nhóm file đó.

Bẫy: Nếu vi phạm là lộ dữ liệu thì thêm một bước kiểm tra bằng code. Rules file vẫn chỉ là chữ.

**Ví dụ:**

```markdown
---
paths:
  - "src/truy_van/**"
---
- Mọi truy vấn phải lọc theo `tenant_id` lấy từ phiên đăng nhập.
- Không nối chuỗi SQL. Dùng tham số.
```

Lưu ở `.claude/rules/truy-van.md`.

Chủ đề: Chọn cơ chế
</details>

### Câu 14

Hook format code chạy tốt trên máy của Huy. Khi Huy giao việc cho phiên cloud bằng `claude --cloud`, code trả về không được format. Hook nằm trong `~/.claude/settings.json`. Sửa thế nào?

- **A.** Chuyển hook sang `.claude/settings.local.json` của repo để nó đi theo dự án.
- **B.** Chuyển hook sang `.claude/settings.json` của repo rồi commit và push.
- **C.** Chạy `claude --teleport` trước để đồng bộ settings cá nhân lên cloud.
- **D.** Dặn trong prompt giao việc: "nhớ format code trước khi kết thúc".

<details><summary>Đáp án</summary>

**B.** Phiên cloud chạy trên một bản clone mới. Nó chỉ thấy thứ đã nằm trong repo, không thấy `~/.claude` của bạn.

Bẫy: `settings.local.json` thường không được commit, nên bản clone cũng không có.

**Ví dụ:**

```json
{
  "hooks": {
    "PostToolUse": [{
      "matcher": "Edit|Write",
      "hooks": [{
        "type": "command",
        "command": "jq -r '.tool_input.file_path' | xargs npx prettier --write"
      }]
    }]
  }
}
```

Đây là nội dung `.claude/settings.json`. Commit và push thì phiên cloud, CI và đồng đội đều có.

Chủ đề: Settings và scope
</details>

### Câu 15

Mỗi khi Claude sửa file `.tsx`, bộ kiểm tra kiểu **phải** chạy, không được quên lần nào. Dùng gì?

- **A.** Skill `kiem-tra-kieu`.
- **B.** Một dòng trong `CLAUDE.md`.
- **C.** Hook `PostToolUse`.
- **D.** Rules file có `paths: ["**/*.tsx"]`.

<details><summary>Đáp án</summary>

**C.** "Mỗi lần" và "không được quên" là dấu hiệu của hook: code chạy, không phải model nhớ.

Bẫy: Rules file nạp đúng lúc, nhưng Claude vẫn có thể không làm theo.

**Ví dụ:**

```bash
#!/bin/bash
# .claude/hooks/kiem-tra-kieu.sh, gắn vào PostToolUse, matcher "Edit|Write"
FILE=$(jq -r '.tool_input.file_path')
case "$FILE" in
  *.tsx) npx tsc --noEmit >&2 || exit 2 ;;    # exit 2: đưa lỗi cho Claude sửa
esac
```

Chủ đề: Chọn cơ chế
</details>

### Câu 16

Hook sau khi sửa file đang chạy `prettier --write .` trên cả repo, mất 40 giây mỗi lần. Chỉ cần format đúng file vừa sửa. Sửa thế nào?

- **A.** Bỏ hook, dặn Claude tự format file vừa sửa trong `CLAUDE.md`.
- **B.** Đổi matcher thành `*` để hook biết chính xác tool nào vừa chạy.
- **C.** Chuyển hook sang `Stop` và vẫn format cả repo, vì chỉ còn chạy một lần.
- **D.** Đọc `tool_input.file_path` từ stdin rồi chỉ format đúng file đó.

<details><summary>Đáp án</summary>

**D.** Hook nhận JSON mô tả lệnh gọi tool, trong đó có đường dẫn của file.

Bẫy: Dặn trong `CLAUDE.md` thì có lúc Claude quên. Đây là việc phải xảy ra mỗi lần.

**Ví dụ:**

```json
{
  "hooks": {
    "PostToolUse": [{
      "matcher": "Edit|Write",
      "hooks": [{
        "type": "command",
        "command": "jq -r '.tool_input.file_path' | xargs npx prettier --write"
      }]
    }]
  }
}
```

Chủ đề: Hook
</details>

### Câu 17

`SKILL.md` của quy trình khai thuế dài 1.900 dòng, gồm cả bảng thuế suất của 63 tỉnh. Mỗi lần gọi skill là tốn rất nhiều context, dù thường chỉ cần một tỉnh. Sửa thế nào?

- **A.** Chuyển toàn bộ nội dung sang `CLAUDE.md` để nó chỉ phải nạp một lần.
- **B.** Tách bảng ra các file đi kèm, và ghi trong `SKILL.md` khi nào mở file nào.
- **C.** Chia thành 63 skill, mỗi tỉnh một skill với mô tả riêng.
- **D.** Rút ngắn `description` để phần được nạp lúc gọi skill nhỏ đi.

<details><summary>Đáp án</summary>

**B.** File đi kèm chỉ được đọc khi cần. `SKILL.md` giữ phần quy trình và chỉ đường.

Bẫy: 63 mô tả luôn nằm trong context của mọi phiên, và Claude dễ chọn nhầm.

**Ví dụ:**

```text
.claude/skills/khai-thue/
├── SKILL.md              quy trình, dưới 500 dòng
└── thue_suat/
    ├── ha_noi.md         chỉ đọc khi hồ sơ ở Hà Nội
    └── da_nang.md

Trong SKILL.md:
  "Bước 3: mở thue_suat/<tinh>.md của tỉnh nơi đặt trụ sở. Không mở các tỉnh khác."
```

Chủ đề: Skill
</details>

## Phần 2: câu 18 đến 34

### Câu 18

Lan ghi mẹo chạy test vào `CLAUDE.local.md` và thấy Claude làm đúng. Hai tuần sau, đồng nghiệp vẫn bị Claude chạy test sai cách. Nên làm gì?

- **A.** Chuyển phần đó sang `CLAUDE.md` ở gốc repo và commit, để máy nào cũng có.
- **B.** Chuyển phần đó sang `~/.claude/CLAUDE.md` trên máy của Lan.
- **C.** Viết lại câu đó bằng chữ hoa trong `CLAUDE.local.md` để Claude chú ý hơn.
- **D.** Nhắc đồng nghiệp chạy `/compact` để Claude đọc lại các file chỉ dẫn.

<details><summary>Đáp án</summary>

**A.** `CLAUDE.local.md` là ghi chú cá nhân, không nằm trong Git, nên máy khác không có.

Bẫy: `~/.claude/CLAUDE.md` cũng chỉ nằm trên máy của Lan.

**Ví dụ:**

```text
CLAUDE.md            cả đội       commit
CLAUDE.local.md      riêng tôi    KHÔNG commit (cho vào .gitignore)
~/.claude/CLAUDE.md  riêng tôi, mọi dự án
```

Chủ đề: CLAUDE.md và AGENTS.md
</details>

### Câu 19

Skill `don-kho` có `allowed-tools: Bash(python kiem_kho.py)`. Đồng nghiệp nghĩ như vậy là skill **không thể** chạy lệnh nào khác. Điều gì thực sự đúng?

- **A.** Trường này không có tác dụng gì nếu settings của dự án không có luật `allow` giống hệt.
- **B.** Đúng như vậy: tool không có trong danh sách sẽ bị gỡ khỏi phiên khi skill chạy.
- **C.** Trường này cấm mọi tool khác, nhưng chỉ khi skill chạy với `context: fork`.
- **D.** Trường này chỉ duyệt sẵn lệnh đó. Lệnh khác vẫn gọi được, theo luật quyền bình thường.

<details><summary>Đáp án</summary>

**D.** Tên trường dễ gây nhầm. Muốn cấm thì dùng `disallowed-tools` của skill hoặc luật deny.

Bẫy: Cùng một kiểu nhầm với cờ `--allowedTools`: duyệt sẵn khác với giới hạn.

**Ví dụ:**

```markdown
---
name: don-kho
description: Kiểm kho và báo chênh lệch. Dùng khi có người nói "kiểm kho".
allowed-tools: Bash(python kiem_kho.py)
disallowed-tools: Edit, Write
---
Chạy `python kiem_kho.py`, rồi lập bảng các mặt hàng bị lệch.
```

`allowed-tools`: khỏi hỏi. `disallowed-tools`: cấm hẳn khi skill đang chạy.

Chủ đề: Skill
</details>

### Câu 20

Tối nay bạn tắt máy lúc 18 giờ. Bạn muốn Claude nâng cấp thư viện trong repo GitHub và chạy bộ test suốt đêm. Mọi thứ cần thiết đã nằm trong repo. Chọn gì?

- **A.** Bật Remote Control rồi gập laptop lại
- **B.** Chạy `claude -p` trong terminal rồi tắt máy
- **C.** `claude --cloud "Nâng cấp thư viện X, chạy test, mở PR"`
- **D.** Mở phiên trong worktree rồi tắt terminal

<details><summary>Đáp án</summary>

**C.** Phiên cloud chạy trên máy của Anthropic, không phụ thuộc máy bạn.

Bẫy: Ba cách còn lại đều chạy trên laptop. Tắt máy là dừng.

**Ví dụ:**

```bash
git push                                  # phiên cloud clone từ GitHub, nên push trước
claude --cloud "Nâng cấp thư viện X, chạy toàn bộ test, mở pull request"

# Sáng mai muốn làm tiếp trên máy:
claude --teleport
```

Chủ đề: Phiên song song và cloud
</details>

### Câu 21

Bạn thêm một luật `deny` vào `.claude/settings.json` nhưng Claude vẫn chạy được lệnh đó. Việc đầu tiên nên làm là gì?

- **A.** Chuyển sang chế độ `bypassPermissions` rồi chuyển lại để Claude Code đọc lại luật.
- **B.** Chạy `/status` xem file này có đang được nạp không, và kiểm tra JSON có hợp lệ không.
- **C.** Xoá mọi luật `allow` ở các file khác, vì allow cụ thể hơn sẽ thắng deny.
- **D.** Thêm câu cấm tương tự vào `CLAUDE.md` để Claude bị nhắc ở cả hai nơi.

<details><summary>Đáp án</summary>

**B.** Một dấu phẩy thừa hay một dòng `//` làm cả file không được dùng, và mọi luật trong đó mất tác dụng.

Bẫy: Deny luôn được xét trước allow. Không có allow nào "thắng" được nó.

**Ví dụ:**

```bash
# Dấu phẩy thừa hoặc ghi chú // làm hỏng cả file. Kiểm tra nhanh:
python -m json.tool .claude/settings.json

# Rồi mở phiên và xem những nguồn settings nào đang có hiệu lực:
#   > /status
#   > /permissions
```

Chủ đề: Settings và scope
</details>

### Câu 22

Repo của toà soạn có `AGENTS.md` dùng chung cho nhiều công cụ lập trình, và một `CLAUDE.md` riêng. Claude không biết các quy ước trong `AGENTS.md`. Cách sửa nào giữ được **một** bản quy ước duy nhất?

- **A.** Chép nội dung `AGENTS.md` vào `CLAUDE.md` và nhắc mọi người sửa cả hai nơi.
- **B.** Dặn trong `CLAUDE.md`: "Nếu cần thì hãy tìm đọc thêm `AGENTS.md`".
- **C.** Đổi tên `AGENTS.md` thành `CLAUDE.local.md` để Claude Code nhận ra nó.
- **D.** Thêm dòng `@AGENTS.md` vào `CLAUDE.md` rồi commit.

<details><summary>Đáp án</summary>

**D.** Đã có `CLAUDE.md` thì Claude không tự đọc `AGENTS.md`. Import kéo nguyên nội dung vào context lúc mở phiên.

Bẫy: Câu "hãy đọc thêm" trông chờ Claude tự mở file. Import thì chắc chắn nạp.

**Ví dụ:**

```markdown
<!-- CLAUDE.md, đã commit -->
@AGENTS.md

## Riêng cho Claude Code
- Chạy `npm run lint` trước khi báo xong.
```

Chủ đề: CLAUDE.md và AGENTS.md
</details>

### Câu 23

Bạn muốn một phiên Claude sửa trang thanh toán và một phiên khác nâng cấp thư viện biểu đồ, **cùng lúc**, trong một repo. Lần trước hai phiên ghi đè file của nhau. Làm thế nào?

- **A.** Dùng `--fork-session` để hai phiên có id khác nhau.
- **B.** Mở mỗi phiên bằng `claude --worktree <tên>`, mỗi phiên một bản checkout riêng.
- **C.** Mở hai phiên trong cùng thư mục và dặn mỗi phiên chỉ sửa phần của mình.
- **D.** Cho phiên thứ hai chạy ở chế độ `plan` tới khi phiên đầu xong.

<details><summary>Đáp án</summary>

**B.** Mỗi worktree là một bản checkout riêng trên nhánh riêng, nên không đụng file của nhau.

Bẫy: `--fork-session` tách **hội thoại**, không tách file trên đĩa.

**Ví dụ:**

```bash
# terminal 1
claude --worktree sua-thanh-toan      # .claude/worktrees/sua-thanh-toan
# terminal 2
claude --worktree nang-cap-bieu-do    # nhánh worktree-nang-cap-bieu-do

# xong thì merge hai nhánh như bình thường
```

Chủ đề: Phiên song song và cloud
</details>

### Câu 24

Công ty có 25 repo, repo nào cũng chép tay cùng năm skill và hai hook. Các bản đã lệch nhau. Muốn sửa một chỗ rồi mọi repo nhận bản mới, có số phiên bản. Dùng gì?

- **A.** Gộp nội dung của năm skill và hai hook vào managed `CLAUDE.md`.
- **B.** Chép lại một lần nữa bằng script, rồi hẹn mỗi quý chạy script đó.
- **C.** Đưa skill và hook vào `~/.claude/` trên máy của từng lập trình viên.
- **D.** Đóng gói thành plugin có phiên bản, phát qua marketplace nội bộ.

<details><summary>Đáp án</summary>

**D.** Plugin là đơn vị phân phối: gom nhiều thành phần, có phiên bản, cập nhật từ một nguồn.

Bẫy: Để ở `~/.claude/` thì CI không có, và mỗi máy lại lệch một kiểu.

**Ví dụ:**

```json
{
  "extraKnownMarketplaces": {
    "noi-bo": {"source": {"source": "github", "repo": "cong-ty/claude-plugins"}}
  },
  "enabledPlugins": {"bo-cong-cu-chung@noi-bo": true}
}
```

Đây là `.claude/settings.json` của mỗi repo. Marketplace bên thứ ba mặc định không tự cập nhật, nên nhớ bật auto-update. Phiên cloud của Anthropic **không** nạp marketplace khai trong repo: skill nào cần ở đó thì commit vào `.claude/skills/`.

Chủ đề: Plugin và subagent
</details>

### Câu 25

Script CI đọc kết quả của `claude -p` bằng cách tìm chữ "PASS" trong văn bản. Nó hỏng khi Claude viết "All checks passed". Script cần các trường `dat` và `ly_do`. Dùng gì?

- **A.** `--output-format json` rồi tìm chữ "PASS" trong trường `result`.
- **B.** `--output-format stream-json`, vì từng dòng là JSON nên có sẵn trường `dat`.
- **C.** Dặn trong prompt: "luôn viết đúng chữ PASS hoặc FAIL ở dòng đầu tiên".
- **D.** `--output-format json` kèm `--json-schema`, rồi đọc `structured_output`.

<details><summary>Đáp án</summary>

**D.** Schema buộc kết quả có đúng các trường cần, nên script chỉ việc đọc.

Bẫy: `json` không kèm schema chỉ bọc văn bản vào trường `result`. Văn bản bên trong vẫn tự do.

**Ví dụ:**

```bash
KQ=$(claude -p "Kiểm tra thay đổi có phá API công khai không" \
  --allowedTools "Read,Bash(git diff *)" \
  --output-format json \
  --json-schema '{"type":"object",
    "properties":{"dat":{"type":"boolean"},"ly_do":{"type":"string"}},
    "required":["dat","ly_do"]}')

echo "$KQ" | jq -r '.structured_output.ly_do'
[ "$(echo "$KQ" | jq '.structured_output.dat')" = "true" ]     # exit 1 nếu không đạt
```

Chủ đề: Headless và CI
</details>

### Câu 26

Phiên tương tác của bạn mở bằng `claude --add-dir ../hop-dong`. Hôm sau bạn chạy `claude --continue`, và Claude không còn sửa được file trong `../hop-dong`. Vì sao?

- **A.** `--continue` mở một phiên trắng, chỉ có tên giống phiên cũ.
- **B.** Quyền thêm thư mục đi theo cờ lúc mở, nên phải truyền lại `--add-dir`.
- **C.** Thư mục thêm vào hết hạn sau 24 giờ vì lý do bảo mật.
- **D.** Phải commit thư mục `../hop-dong` thì phiên sau mới thấy được nó.

<details><summary>Đáp án</summary>

**B.** Tiếp tục phiên thì lịch sử còn, nhưng một số cờ khi mở phiên phải truyền lại.

Bẫy: Claude vẫn nhớ hội thoại hôm trước, nên rất dễ tưởng là mọi thứ khác cũng còn.

**Ví dụ:**

```bash
claude --continue --add-dir ../hop-dong
```

Chủ đề: Phiên và context
</details>

### Câu 27

Bạn định chạy `claude -p` để tóm tắt một repo lạ vừa clone. Trong repo có thư mục `.claude/`. Hai nhận định nào đúng? (Chọn hai)

- **A.** Chạy với `--bare` thì hook và MCP server của repo không được nạp.
- **B.** Hook trong `.claude/settings.json` của repo đó có thể chạy trên máy bạn.
- **C.** `claude -p` hiện hộp thoại trust trước, nên chưa đồng ý thì không gì chạy.
- **D.** Luật `allow` của repo có hiệu lực ngay, còn hook thì bị giữ lại.
- **E.** Đặt `--output-format json` thì các hook của repo bị tắt.

<details><summary>Đáp án</summary>

**A và B.** Print mode không có hộp thoại trust. Với thư mục chưa trust, luật `allow` bị bỏ qua nhưng hook vẫn chạy.

Bẫy: Nhiều người nhớ ngược: tưởng hook bị giữ lại còn allow thì có tác dụng.

**Ví dụ:**

```bash
git clone https://git.example/ai-do/du-an-la && cd du-an-la
cat .claude/settings.json .mcp.json 2>/dev/null      # đọc trước xem repo định chạy gì

claude --bare -p "Tóm tắt repo này làm gì" --allowedTools "Read"
```

`--bare` không dùng đăng nhập claude.ai, nên cần `ANTHROPIC_API_KEY`. Khối `env` trong settings của repo vẫn được áp dụng. Muốn bỏ luôn settings của repo thì dùng `--setting-sources user`.

Chủ đề: Headless và CI
</details>

### Câu 28

Claude cần tìm xem 300 file log có dòng nào nói về lỗi thanh toán. Lần trước nó đọc trực tiếp và làm đầy context của phiên chính. Bạn chỉ cần danh sách các lỗi. Cách nào hợp nhất?

- **A.** Viết danh sách 300 file vào `CLAUDE.md` để Claude khỏi phải tìm.
- **B.** Để phiên chính đọc, rồi chạy `/compact` sau mỗi 50 file.
- **C.** Mở phiên với `--add-dir logs/` để file log không tính vào context.
- **D.** Giao cho subagent đọc log rồi chỉ trả về danh sách các lỗi.

<details><summary>Đáp án</summary>

**D.** Subagent có context riêng. Phiên chính chỉ nhận kết luận.

Bẫy: `--add-dir` cho quyền truy cập, còn nội dung đọc vào thì vẫn chiếm context.

**Ví dụ:**

```text
> Dùng một subagent đọc các file trong logs/2026-12/.
  Tìm lỗi thanh toán. Trả về bảng: file, dòng, mã lỗi, số lần. Không chép nguyên log.

Phiên chính:   nhận bảng khoảng 40 dòng
Subagent:      đọc 300 file, rồi context đó bị bỏ đi
```

Chủ đề: Plugin và subagent
</details>

### Câu 29

Dự án kế toán cho Claude đọc thư mục `so_cai/` nhưng không bao giờ được sửa. Hiện chỉ có một câu dặn trong `CLAUDE.md`, và nó đã bị vi phạm. Luật nào đúng cho các tool sửa file?

- **A.** `allow: ["Read(./so_cai/**)"]`
- **B.** `ask: ["Edit(./so_cai/**)"]`
- **C.** `deny: ["Read(./so_cai/**)"]`
- **D.** `deny: ["Edit(./so_cai/**)"]`

<details><summary>Đáp án</summary>

**D.** Luật `Edit(...)` áp cho các tool sửa file có sẵn, và vẫn để việc đọc hoạt động.

Bẫy: Chỉ `allow` việc đọc không hề cấm việc sửa. Danh sách allow là duyệt sẵn, không phải giới hạn.

**Ví dụ:**

```json
{
  "permissions": {
    "deny": ["Edit(./so_cai/**)"]
  }
}
```

Một script Python do Claude chạy vẫn có thể tự ghi file. Muốn chặn cả đường đó thì bật Bash sandbox.

Chủ đề: Quyền và permission mode
</details>

### Câu 30

Phòng khám có quy trình khoá sổ cuối tháng gồm mười bước, mỗi tháng làm một lần. Kế toán muốn gõ **một lệnh** trong Claude Code là chạy. Cả đội cùng dùng. Đặt ở đâu?

- **A.** File `.claude/rules/khoa-so.md` có `paths` trỏ vào thư mục `so_sach/`.
- **B.** Skill trong `.claude/skills/khoa-so/`, commit vào repo.
- **C.** Skill trong `~/.claude/skills/khoa-so/` trên máy của kế toán trưởng.
- **D.** Mười bước trong `CLAUDE.md`, kèm câu "khi được bảo khoá sổ thì làm theo".

<details><summary>Đáp án</summary>

**B.** Quy trình lặp lại, thỉnh thoảng mới dùng, gọi theo tên: đó là skill. Commit thì cả đội có.

Bẫy: Rules file nạp khi đụng tới file khớp mẫu. Nó không phải thứ để người ta gọi.

**Ví dụ:**

```markdown
---
name: khoa-so
description: Khoá sổ cuối tháng theo mười bước
disable-model-invocation: true
---
Khoá sổ tháng `$ARGUMENTS`:
1. Kiểm tra mọi hoá đơn của tháng đã được duyệt.
2. ...
```

Gõ `/khoa-so 12-2026` là chạy.

Chủ đề: Chọn cơ chế
</details>

### Câu 31

Job đêm chạy `claude -p --dangerously-skip-permissions` để cập nhật tài liệu. Đội an ninh yêu cầu job chỉ làm được đúng những việc nó cần, gặp việc khác thì **từ chối**, không treo chờ. Cấu hình nào khớp?

- **A.** `--permission-mode acceptEdits` để tự nhận việc sửa file, còn lệnh khác thì chờ người duyệt.
- **B.** `--permission-mode plan` để Claude chỉ đề xuất và không tự làm việc gì nguy hiểm.
- **C.** `--permission-mode dontAsk` kèm `--allowedTools` liệt kê đúng các lệnh và tool cần dùng.
- **D.** Giữ cờ cũ, thêm vào prompt danh sách những việc không được làm và lý do.

<details><summary>Đáp án</summary>

**C.** `dontAsk` tự từ chối mọi thứ đáng lẽ phải hỏi. Thứ đã liệt kê ở `allow` thì vẫn chạy.

Bẫy: `plan` thì tài liệu không bao giờ được cập nhật.

**Ví dụ:**

```bash
claude -p "Cập nhật docs/api.md theo thay đổi trong src/" \
  --permission-mode dontAsk \
  --allowedTools "Read" "Edit(./docs/**)" "Bash(git diff *)" \
  --max-turns 30 --output-format json
```

Chủ đề: Quyền và permission mode
</details>

### Câu 32

Claude chạy `python don_dep.py` qua Bash, script ghi đè 40 file CSV mà Claude chưa hề sửa bằng tool Edit. Bạn gõ `/rewind` nhưng các file CSV vẫn hỏng. Lấy lại bằng cách nào?

- **A.** Gõ `/rewind` lần nữa và chọn mốc xa hơn về trước.
- **B.** Mở lại phiên bằng `--resume` để nạp lại các bản chụp file.
- **C.** Gõ `/undo`, vì lệnh này xử lý riêng các thay đổi do Bash gây ra.
- **D.** Khôi phục từ Git hoặc từ bản sao lưu của dữ liệu.

<details><summary>Đáp án</summary>

**D.** Checkpoint theo dõi file do tool sửa file của Claude đụng tới. File chỉ bị lệnh Bash đổi thì không được theo dõi.

Bẫy: `/undo` chỉ là tên khác của `/rewind`.

**Ví dụ:**

```bash
git add -A && git commit -m "Mốc trước khi chạy script dọn dẹp"    # làm TRƯỚC khi chạy script

# Script làm hỏng dữ liệu thì quay lại mốc:
git restore du_lieu/*.csv
```

Chủ đề: Phiên và context
</details>

### Câu 33

Settings của dự án đặt `"model"` là một model cho cả đội. Riêng bạn muốn dùng model khác trong **đúng repo này**, và không làm ảnh hưởng ai. Đặt ở đâu?

- **A.** `.claude/settings.json`
- **B.** `.claude/settings.local.json`
- **C.** `~/.claude/settings.json`
- **D.** `CLAUDE.local.md`

<details><summary>Đáp án</summary>

**B.** File local đứng trên file dự án, và không được commit.

Bẫy: Settings cá nhân ở `~/.claude` đứng **dưới** settings dự án, nên giá trị của đội vẫn thắng.

**Ví dụ:**

```text
cao   managed
      cờ dòng lệnh
      .claude/settings.local.json   ← đặt ở đây: thắng file dự án, chỉ mình bạn có
      .claude/settings.json         ← của cả đội
thấp  ~/.claude/settings.json       ← đặt ở đây thì thua file dự án
```

Chủ đề: Settings và scope
</details>

### Câu 34

Bạn chạy `claude --add-dir ../thu-vien-ui`. Claude đọc và sửa được file bên đó, nhưng không theo quy ước ghi trong `../thu-vien-ui/CLAUDE.md`. Vì sao?

- **A.** `--add-dir` cấp quyền với file, còn `CLAUDE.md` của thư mục thêm vào mặc định không được nạp.
- **B.** File bên đó dài quá 200 dòng nên Claude Code tự bỏ qua mà không báo.
- **C.** Quy ước của hai thư mục mâu thuẫn, nên Claude Code giữ bản của thư mục chính.
- **D.** `CLAUDE.md` chỉ có tác dụng khi thư mục đó là một repo Git đã được trust.

<details><summary>Đáp án</summary>

**A.** Muốn nạp cả chỉ dẫn thì đặt biến `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1`.

Bẫy: 200 dòng là lời khuyên để Claude tuân theo tốt, không phải mức bị cắt.

**Ví dụ:**

```bash
# Chỉ có quyền với file
claude --add-dir ../thu-vien-ui

# Có quyền với file VÀ nạp CLAUDE.md của thư mục đó
CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1 claude --add-dir ../thu-vien-ui
```

Chủ đề: CLAUDE.md và AGENTS.md
</details>

## Phần 3: câu 35 đến 50

### Câu 35

Bạn viết skill `tao-man-hinh`. Người dùng gõ `/tao-man-hinh gio-hang` và bạn muốn chữ `gio-hang` xuất hiện đúng chỗ trong chỉ dẫn. Viết gì trong `SKILL.md`?

- **A.** `$ARGUMENTS`
- **B.** `{{input}}`
- **C.** `@args`
- **D.** `${CLAUDE_SKILL_DIR}`

<details><summary>Đáp án</summary>

**A.** Claude Code thay `$ARGUMENTS` bằng phần chữ gõ sau tên skill. Nhiều tham số thì dùng `$0`, `$1`.

Bẫy: `${CLAUDE_SKILL_DIR}` là có thật, nhưng nó là đường dẫn tới thư mục của skill.

**Ví dụ:**

```markdown
---
name: tao-man-hinh
description: Tạo một màn hình mới theo khuôn của dự án. Dùng khi cần thêm màn hình.
argument-hint: <ten-man-hinh>
---
Tạo màn hình `$ARGUMENTS`:
1. Chép khuôn trong `${CLAUDE_SKILL_DIR}/khuon/` sang `src/man_hinh/$ARGUMENTS/`.
2. Thêm đường dẫn vào `src/duong_dan.ts`.
```

Chủ đề: Skill
</details>

### Câu 36

Trong CI, bạn chạy `claude -p "Chạy test và tóm tắt"` mà không khai quyền gì. Claude báo không chạy được `npm test`. Thêm gì là **vừa đủ**?

- **A.** `--dangerously-skip-permissions`
- **B.** `--allowedTools "Bash(npm test)"`
- **C.** `--allowedTools "Bash"`
- **D.** `--permission-mode plan`

<details><summary>Đáp án</summary>

**B.** Không có ai trả lời câu hỏi quyền nên lệnh bị từ chối. Duyệt sẵn đúng một lệnh là đủ.

Bẫy: `Bash` trần duyệt sẵn **mọi** lệnh shell, rộng hơn nhu cầu rất nhiều.

**Ví dụ:**

```bash
claude -p "Chạy test và tóm tắt các lỗi" --allowedTools "Read" "Bash(npm test)"
```

Chủ đề: Headless và CI
</details>

### Câu 37

Bạn viết hook nhưng không thấy dấu hiệu gì là nó chạy. Hai bước nào giúp tìm ra nguyên nhân? (Chọn hai)

- **A.** Thêm `exit 2` vào cuối script để hook luôn để lại dấu vết.
- **B.** Gõ `/hooks` xem hook đã được đăng ký với đúng matcher chưa.
- **C.** Hỏi Claude "hook của tôi có chạy không" và tin câu trả lời.
- **D.** Chép hook sang cả ba file settings để chắc chắn có một bản chạy.
- **E.** Chạy `claude --debug-file hook.log` rồi đọc chi tiết trong file log.

<details><summary>Đáp án</summary>

**B và E.** Một bước xem cấu hình, một bước xem lúc chạy thật.

Bẫy: Claude không nhìn thấy hook nào đã được gọi, trừ khi hook gửi chữ vào context.

**Ví dụ:**

```bash
# Trong phiên:  > /hooks     → có hook không, nằm ở file nào, matcher là gì

claude --debug-file hook.log          # mở phiên và ghi log
grep -i hook hook.log | tail -20      # xem hook khớp chưa, exit code bao nhiêu

# Thử script riêng, không cần Claude:
echo '{"tool_input":{"command":"git push --force"}}' | .claude/hooks/chan.sh; echo "exit $?"
```

Chủ đề: Hook
</details>

### Câu 38

Plugin có subagent `don-dep` khai một hook `PreToolUse` ngay trong frontmatter. Cài plugin xong, hook không bao giờ chạy. Đặt hook ở đâu?

- **A.** Trong `hooks/hooks.json` của plugin.
- **B.** Trong `plugin.json`, ở trường `permissionMode`.
- **C.** Trong thân bài của subagent, dưới dạng chỉ dẫn từng bước.
- **D.** Giữ nguyên chỗ cũ và đổi tên trường thành `Hooks`.

<details><summary>Đáp án</summary>

**A.** Vì lý do an toàn, subagent đi kèm plugin bỏ qua `hooks`, `mcpServers` và `permissionMode`.

Bẫy: Subagent ở `.claude/agents/` của dự án thì khai hook trong frontmatter được, nên dễ tưởng plugin cũng vậy.

**Ví dụ:**

```text
my-plugin/
├── .claude-plugin/plugin.json
├── agents/don-dep.md          hooks: ở đây bị bỏ qua
└── hooks/hooks.json           ← đặt ở đây
```

Hook ở đây chạy cho **cả** phiên chính và mọi subagent. Chỉ muốn áp cho `don-dep` thì kiểm tra trường `agent_type` trong input của hook.

Chủ đề: Plugin và subagent
</details>

### Câu 39

Pipeline có hai bước: bước một `claude -p` đọc code và tìm lỗi, bước hai `claude -p` viết nhận xét. Bước hai không biết gì về bước một. Sửa thế nào cho đúng và ít thay đổi nhất?

- **A.** Chạy bước hai trong cùng thư mục, vì Claude tự nhớ lần chạy trước ở đó.
- **B.** Gộp hai prompt vào `CLAUDE.md` để bước nào cũng đọc được yêu cầu của bước kia.
- **C.** Lấy `session_id` ở bước một rồi chạy bước hai với `--resume <id>`.
- **D.** Bật auto memory để Claude tự ghi lại các lỗi đã tìm thấy giữa hai bước.

<details><summary>Đáp án</summary>

**C.** Mỗi lần `claude -p` là một phiên mới. `--resume` nối tiếp đúng phiên đó.

Bẫy: Cùng thư mục thì chỉ giúp Claude Code **tìm ra** phiên cũ khi bạn yêu cầu tiếp tục.

**Ví dụ:**

```bash
ID=$(claude -p "Tìm lỗi logic trong nhánh này" --allowedTools "Read,Bash(git diff *)" \
      --output-format json | jq -r '.session_id')

claude -p "Viết nhận xét ngắn cho từng lỗi vừa tìm" --resume "$ID"
```

Chủ đề: Headless và CI
</details>

### Câu 40

Đội có luật `ask` cho `Bash(terraform destroy *)`. Sáu tháng qua có hai lần người trực bấm đồng ý theo thói quen và xoá nhầm hạ tầng. Lệnh này **không bao giờ** cần chạy từ Claude Code. Sửa thế nào?

- **A.** Đổi luật từ `ask` sang `deny`, để lệnh bị chặn mà không cần ai bấm gì.
- **B.** Giữ `ask` và thêm một dòng cảnh báo in hoa vào `CLAUDE.md`.
- **C.** Thêm hook `PostToolUse` gửi tin nhắn cho cả đội mỗi khi lệnh chạy xong.
- **D.** Chuyển phiên sang `acceptEdits` để bớt số lần hỏi, người trực đỡ mỏi tay.

<details><summary>Đáp án</summary>

**A.** Việc không bao giờ được làm thì không cần hỏi. Hỏi mà người bấm không đọc thì lớp này không còn tác dụng.

Bẫy: `PostToolUse` chạy khi hạ tầng đã bị xoá rồi.

**Ví dụ:**

```json
{
  "permissions": {
    "ask":  ["Bash(terraform apply *)"],
    "deny": ["Bash(terraform destroy *)"]
  }
}
```

Chủ đề: Quyền và permission mode
</details>

### Câu 41

Subagent `kiem-toan` phải **chỉ đọc**. Nó khai `disallowedTools: Write, Edit`. Người ta phát hiện nó vẫn xoá được file bằng `rm`. Sửa thế nào chặt nhất?

- **A.** Thêm câu "bạn chỉ được đọc" vào đầu phần chỉ dẫn của subagent.
- **B.** Đổi `model` của subagent sang một model cẩn thận hơn.
- **C.** Thêm `MultiEdit` và `NotebookEdit` vào `disallowedTools`.
- **D.** Khai `tools: Read, Grep, Glob`, để mọi tool không có tên đều bị loại.

<details><summary>Đáp án</summary>

**D.** Danh sách cho phép thì mọi thứ không có tên đều không dùng được, gồm Bash và tool MCP.

Bẫy: Danh sách cấm luôn sót: ở đây sót Bash.

**Ví dụ:**

```markdown
---
name: kiem-toan
description: Soát mã nguồn tìm chỗ ghi log dữ liệu nhạy cảm. Dùng trước khi phát hành.
tools: Read, Grep, Glob
---
Báo từng chỗ theo dạng `file:dòng`, kèm dữ liệu nào bị ghi ra.
```

Chủ đề: Plugin và subagent
</details>

### Câu 42

Công ty bảo hiểm muốn **không ai** đọc được file `.env` bằng tool Read, và nhân viên không tự gỡ được luật này. Đặt ở đâu?

- **A.** Luật `deny` trong managed settings, phát tới mọi máy.
- **B.** Luật `ask` trong `~/.claude/settings.json` của từng nhân viên.
- **C.** Một dòng cấm trong managed `CLAUDE.md` áp cho cả công ty.
- **D.** Luật `deny` trong `.claude/settings.json` của từng repo.

<details><summary>Đáp án</summary>

**A.** Managed settings đứng cao nhất và không ai ghi đè được. Luật quyền trong đó là cưỡng chế.

Bẫy: Managed `CLAUDE.md` tới được mọi người, nhưng nội dung vẫn chỉ là chỉ dẫn.

**Ví dụ:**

```json
{
  "permissions": {
    "deny": ["Read(//**/.env)", "Read(//**/.env.*)"]
  }
}
```

Đây là nội dung `managed-settings.json`. Mẫu `//**/` khớp ở mọi thư mục trên máy, còn `Read(./.env)` chỉ khớp file ở đúng thư mục đang đứng. Lệnh shell tự mở file thì cần thêm sandbox, xem [bài 07](07_security_safety.md#khoá-claude-code-cho-cả-công-ty).

Chủ đề: Settings và scope
</details>

### Câu 43

Repo của hãng taxi có `CLAUDE.md` ở gốc, ở `ung_dung/` và ở `ung_dung/thanh_toan/`. Bạn đứng trong `ung_dung/` rồi gõ `claude`, chưa làm gì cả. Những file nào đã được nạp?

- **A.** File ở gốc và file ở `ung_dung/`. File ở `thanh_toan/` chờ tới khi Claude đụng vào đó.
- **B.** Chưa file nào, vì `CLAUDE.md` chỉ nạp khi Claude sửa một file cùng thư mục.
- **C.** Cả ba file, vì Claude Code quét toàn bộ repo lúc mở phiên.
- **D.** Chỉ file ở `ung_dung/`, vì file gần nhất thay thế các file ở trên nó.

<details><summary>Đáp án</summary>

**A.** Từ chỗ bạn đứng trở lên thì nạp ngay lúc mở phiên. Thư mục con bên dưới thì chờ tới khi Claude đụng file trong đó.

Bẫy: Các file được **nối lại**, không file nào thay file nào.

**Ví dụ:**

```text
taxi/
├── CLAUDE.md                     ✔ nạp ngay (ở trên chỗ đứng)
└── ung_dung/
    ├── CLAUDE.md                 ✔ nạp ngay (chỗ đứng)
    └── thanh_toan/CLAUDE.md      ✘ chờ tới khi Claude đọc hoặc sửa file trong đó

$ cd taxi/ung_dung && claude
> /context all                    ← xem phần "Memory files" để kiểm tra
```

Chủ đề: CLAUDE.md và AGENTS.md
</details>

### Câu 44

Trưởng nhóm commit `"defaultMode": "bypassPermissions"` vào `.claude/settings.json` để cả đội khỏi bị hỏi. Mọi người vẫn bị hỏi như cũ. Vì sao?

- **A.** `defaultMode` chỉ có tác dụng với chế độ headless `claude -p`.
- **B.** Claude Code bỏ qua giá trị này khi nó nằm trong settings của repo.
- **C.** Mọi thành viên phải tự chạy `/init` để nhận settings mới của dự án.
- **D.** Phải khởi động lại máy thì `defaultMode` mới được đọc lại.

<details><summary>Đáp án</summary>

**B.** Nếu repo tự nới quyền được thì clone một repo lạ về là mất kiểm soát. `auto` trong file dự án cũng bị bỏ qua.

Bẫy: Ai muốn dùng thì tự đặt ở settings cá nhân hoặc qua cờ, và chỉ nên dùng trong môi trường cô lập.

**Ví dụ:**

```bash
# Mỗi người tự chọn cho phiên của mình:
claude --permission-mode acceptEdits

# Bỏ qua quyền thì chỉ dùng trong container không có dữ liệu thật, mạng chỉ mở tới Claude API:
docker run --rm -it --user 1000:1000 --network chi-toi-claude-api moi-truong-thu \
  claude --permission-mode bypassPermissions
```

Chủ đề: Quyền và permission mode
</details>

### Câu 45

Settings cá nhân có `allow: ["Bash(docker *)"]`. Settings của dự án có `deny: ["Bash(docker push *)"]`. Bạn yêu cầu Claude chạy `docker push web:1.4`. Chuyện gì xảy ra?

- **A.** Được chạy, vì settings cá nhân nạp trước và quyết định luôn.
- **B.** Được chạy, vì luật allow ngắn hơn nên bao quát nhiều lệnh hơn.
- **C.** Bị chặn, vì danh sách được gộp và deny được xét trước.
- **D.** Bị hỏi, vì hai luật mâu thuẫn thì Claude Code chuyển cho bạn quyết.

<details><summary>Đáp án</summary>

**C.** Danh sách luật được gộp từ mọi file, rồi xét theo thứ tự deny → ask → allow.

Bẫy: Không có chuyện file này "thắng" file kia ở danh sách. Chỉ giá trị đơn như `model` mới theo thứ tự ưu tiên.

**Ví dụ:**

```text
Gộp:   allow = ["Bash(docker *)"]           từ ~/.claude/settings.json
       deny  = ["Bash(docker push *)"]      từ .claude/settings.json

docker build .          deny? không  → ask? không → allow? có   → chạy
docker push web:1.4     deny? CÓ     → chặn, không xét tiếp
```

Chủ đề: Settings và scope
</details>

### Câu 46

Sau vài lần tự compact, Claude quên quy ước "mọi số tiền lưu bằng đồng, kiểu số nguyên" mà bạn nói ở đầu phiên. Quy ước này áp cho cả dự án. Sửa thế nào cho bền?

- **A.** Nhắc lại quy ước trong chat sau mỗi lần thấy Claude quên.
- **B.** Gõ `/compact` bằng tay kèm lời dặn giữ quy ước, một lần là đủ.
- **C.** Ghi quy ước vào file `CLAUDE.md` ở gốc dự án rồi commit.
- **D.** Đổi sang model có context window lớn hơn để lâu bị compact hơn.

<details><summary>Đáp án</summary>

**C.** File ở gốc dự án được đọc lại từ đĩa sau mỗi lần compact. Câu chỉ nói trong chat thì có thể mất.

Bẫy: Lời dặn kèm `/compact` chỉ đi cùng lần đó. Lần tự compact sau không có gì bảo đảm.

**Ví dụ:**

```markdown
<!-- CLAUDE.md -->
## Quy ước dữ liệu
- Số tiền: số nguyên, đơn vị ĐỒNG. Không dùng float, không lưu "1.200.000đ".
```

Chủ đề: Phiên và context
</details>

### Câu 47

Bạn mở phiên ở gốc repo, gõ `/context` và không thấy `bao_cao/CLAUDE.md` trong danh sách. Bạn chưa làm gì với thư mục `bao_cao/`. Kết luận nào đúng?

- **A.** Bình thường: file ở thư mục con chỉ nạp khi Claude làm việc với file trong đó.
- **B.** Phải khai file này trong `.claude/settings.json` thì Claude Code mới tìm thấy.
- **C.** File bị lỗi cú pháp, vì `/context` luôn liệt kê mọi `CLAUDE.md` có trong repo.
- **D.** Phải chạy `/init` trong `bao_cao/` để đăng ký thư mục đó với Claude Code.

<details><summary>Đáp án</summary>

**A.** Nhờ Claude đọc một file trong `bao_cao/`. Khi đó terminal hiện dòng `Loaded` cho file này.

Bẫy: Luật cần cho cả repo thì đặt ở file gốc, đừng để trong thư mục con rồi chờ nó được nạp.

**Ví dụ:**

```text
> /context
  Memory files: CLAUDE.md           (không có bao_cao/CLAUDE.md, và như vậy là đúng)

> Đọc bao_cao/thang.py và cho biết nó làm gì
  Loaded bao_cao/CLAUDE.md          (dấu hiệu là file đã được nạp)
```

Chủ đề: CLAUDE.md và AGENTS.md
</details>

### Câu 48

Bạn đang cho Claude chạy một việc cần cơ sở dữ liệu thử **trên laptop** và nhiều file chưa commit. Bạn phải ra ngoài và muốn theo dõi, trả lời câu hỏi quyền từ điện thoại. Dùng gì?

- **A.** GitHub Actions có `@claude`, để nhắn từ ứng dụng GitHub.
- **B.** `claude --teleport`, để kéo phiên này về điện thoại.
- **C.** Remote Control, và giữ cho laptop không ngủ.
- **D.** `claude --cloud`, để chuyển phiên đang mở lên cloud.

<details><summary>Đáp án</summary>

**C.** Remote Control vẫn chạy trên máy bạn, nên thấy cơ sở dữ liệu và file chưa commit. Điện thoại chỉ là màn hình điều khiển.

Bẫy: `claude --cloud "việc"` tạo phiên **mới** trên máy khác. Nó không chuyển phiên đang mở.

**Ví dụ:**

```text
Trong phiên đang mở:
  > /remote-control          rồi mở phiên đó trên điện thoại

Laptop ngủ → Claude dừng, mở máy lại thì tự nối tiếp.
Việc phải chạy khi đã tắt máy → dùng phiên cloud, và push code lên trước.
```

Chủ đề: Phiên song song và cloud
</details>

### Câu 49

Một job `claude -p` tối qua lặp đi lặp lại việc sửa một test hỏng suốt ba giờ. Không có giới hạn nào được đặt. Thêm gì để chặn chuyện này một cách chắc chắn?

- **A.** Cờ `--continue`, để lần chạy sau nhớ là đã thử rồi.
- **B.** Cờ `--max-turns`, đặt trần cứng cho số lượt.
- **C.** Cờ `--output-format stream-json`, để thấy nó đang lặp.
- **D.** Câu "đừng thử quá mười lần" trong prompt.

<details><summary>Đáp án</summary>

**B.** Trong print mode, số lượt mặc định không có trần. Cờ này đặt trần cứng.

Bẫy: Nhìn thấy nó lặp thì chưa làm nó dừng.

**Ví dụ:**

```bash
claude -p "Sửa test đang hỏng trong tests/thanh_toan" \
  --allowedTools "Read,Edit,Bash(npm test)" \
  --max-turns 20 --output-format json > kq.json

jq '{loi: .is_error, luot: .num_turns, chi_phi: .total_cost_usd}' kq.json
```

Chủ đề: Headless và CI
</details>

### Câu 50

Hook kiểm tra chính sách chạy bằng `node kiem_tra.js`. Hôm nay ai đó đổi tên file, hook báo lỗi, và mọi lệnh **vẫn được cho qua**. Bạn muốn hook hỏng thì lệnh phải bị chặn. Thêm gì?

- **A.** `"onFailure": "block"` vào hook đó.
- **B.** `"async": true` để hook có thêm thời gian khởi động.
- **C.** Câu dặn trong `CLAUDE.md`: thấy hook lỗi thì dừng lại.
- **D.** Một hook `Stop` kiểm tra cuối phiên xem hook kia có chạy không.

<details><summary>Đáp án</summary>

**A.** Mặc định, hook hỏng hoặc quá hạn thì hành động vẫn tiếp tục. Trường này đổi hành vi đó.

Bẫy: Hook async chạy nền nên không chặn được gì, kể cả khi nó chạy đúng.

**Ví dụ:**

```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{
        "type": "command",
        "command": "node",
        "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/kiem_tra.js"],
        "onFailure": "block"
      }]
    }]
  }
}
```

Chủ đề: Hook
</details>

---

## Bảng đáp án

| Câu | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 | +10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1–10 | C | D | AD | A | A | C | C | B | A | CD |
| 11–20 | AC | C | D | B | C | D | B | A | D | C |
| 21–30 | B | D | B | D | D | B | AB | D | D | B |
| 31–40 | C | D | B | A | A | B | BE | A | C | A |
| 41–50 | D | A | A | B | C | C | A | C | B | A |

Hàng "11–20", cột "+3" là câu 13.

## Chấm theo chủ đề

Sai từ một phần ba số câu của một chủ đề trở lên thì đọc lại bài tương ứng trước khi làm đề khác.

| Chủ đề | Câu | Ôn lại |
|---|---|---|
| CLAUDE.md và AGENTS.md | 18, 22, 34, 43, 47 | [03_claude_code](03_claude_code.md), mục 2 |
| Settings và scope | 14, 21, 33, 42, 45 | [03_claude_code](03_claude_code.md), mục 3 |
| Quyền và permission mode | 3, 29, 31, 40, 44 | [03_claude_code](03_claude_code.md), mục 4 |
| Headless và CI | 25, 27, 36, 39, 49 | [03_claude_code](03_claude_code.md), mục 5 |
| Phiên và context | 2, 5, 26, 32, 46 | [03_claude_code](03_claude_code.md), mục 6 |
| Phiên song song và cloud | 8, 11, 20, 23, 48 | [03_claude_code](03_claude_code.md), mục 6, "Chạy nhiều phiên cùng lúc" và "Máy của tôi hay cloud?" |
| Hook | 1, 7, 16, 37, 50 | [03_claude_code](03_claude_code.md), mục 7, "Viết hook dạng lệnh cho đúng" |
| Skill | 4, 12, 17, 19, 35 | [03_claude_code](03_claude_code.md), mục 7, "Skill và slash command" và "Viết skill cho đúng" |
| Plugin và subagent | 9, 24, 28, 38, 41 | [03_claude_code](03_claude_code.md), mục 7, "Plugin", [01b_agent_sdk](01b_agent_sdk.md), mục 6 |
| Chọn cơ chế | 6, 10, 13, 15, 30 | [03_claude_code](03_claude_code.md), mục 7 |

Hay chọn đúng tính năng mà sai chỗ đặt? Đọc lại [mẹo riêng của mảng](dang_de.md#riêng-bộ-6-claude-code).

Luyện tiếp: [Đề mảng 1](de_mang_1.md) · [Đề mảng 2](de_mang_2.md) · [Đề mảng 4](de_mang_4.md) · [Đề mảng 5](de_mang_5.md) · [Đề mảng 6](de_mang_6.md) · [Đề mảng 7](de_mang_7.md) · [Đề mảng 8](de_mang_8.md) · [Đề trộn 60 câu](de_thi_thu.md) · [Dạng đề và mẹo chọn](dang_de.md) · [Từ điển](tu_dien.md)
