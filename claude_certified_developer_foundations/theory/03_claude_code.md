# Mảng 3: Claude Code

> Vận hành đúng trên các surface và scope, và chọn cơ chế mở rộng khớp với nhu cầu.

Thực hành: [lab bám đề 3.1–3.3](../lab_de_thi/huong_dan/mang_3.md), [lab hook thật](../lab_agents_workflows/04_claude_code_hooks/README.md) và các bài tập cuối trang.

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

### File nào được nạp khi bạn mở phiên ở một thư mục con?

Bạn đứng ở `repo/api/` rồi gõ `claude`:

```
repo/CLAUDE.md               nạp ngay      ở TRÊN chỗ bạn đứng
repo/api/CLAUDE.md           nạp ngay      chính chỗ bạn đứng
repo/api/thanh_toan/CLAUDE.md   chờ        ở DƯỚI: nạp khi Claude đụng tới file trong đó
repo/web/CLAUDE.md           không nạp     nhánh khác, nằm ngoài thư mục đang đứng
```

`/context all` liệt kê những file nạp **lúc mở phiên**. File ở thư mục con không hiện ở đó là bình thường: khi nào được nạp, terminal hiện dòng `Loaded`.

| Câu hỏi | Trả lời |
|---|---|
| Repo có sẵn `AGENTS.md` cho công cụ khác | Không có `CLAUDE.md` nào thì Claude tự đọc `AGENTS.md`. Đã có `CLAUDE.md` thì thêm dòng `@AGENTS.md` vào đó. Đừng chép ra hai bản |
| Tôi thêm `CLAUDE.local.md` thì `AGENTS.md` hết tác dụng | Đúng thiết kế: file này cũng tính là `CLAUDE.md`. Cách sửa cho cả đội vẫn là commit một `CLAUDE.md` có `@AGENTS.md` |
| `claude --add-dir ../chung` mà `CLAUDE.md` bên đó không được đọc | `--add-dir` chỉ cho **quyền đọc và sửa file**. Muốn nạp cả chỉ dẫn thì đặt `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` |
| Repo lớn, `CLAUDE.md` của đội khác cứ được nạp | `claudeMdExcludes` trong settings. Không loại được bản managed |
| Ghi chú riêng tôi muốn đồng đội cũng có | Chuyển từ `CLAUDE.local.md` sang `CLAUDE.md` rồi commit |

Nguồn: [Memory, mục "How CLAUDE.md files load"](https://code.claude.com/docs/en/memory#how-claude-md-files-load) và ["AGENTS.md"](https://code.claude.com/docs/en/memory#agents-md) (đọc thẳng `AGENTS.md` cần v2.1.277 trở lên)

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
    "deny":  ["Read(.env)", "Read(./secrets/**)"]
  }
}
```

Dấu cách trước `*` có nghĩa: `Bash(git commit *)` không khớp `git commit-tree`, còn `Bash(git commit*)` thì có.

**`.env` ở thư mục con:** `Read(.env)` và `Read(**/.env)` khớp ở mọi độ sâu. Tài liệu chỉ hứa `Read(./.env)` khớp file ở thư mục hiện tại, còn `Read(/.env)` thì gắn cứng vào một chỗ. Nguồn: [Permissions](https://code.claude.com/docs/en/permissions).

**Giới hạn của deny rule:** `Read(.env)` chặn tool đọc file và các lệnh Bash quen thuộc mà Claude Code nhận ra (`cat`, `head`...), nhưng không chặn được một script Python tự mở file. Cần chắc chắn thì thêm sandbox. Đây là lý do phải xếp lớp ([mảng 7](07_security_safety.md)).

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

### Bốn chỗ hay nhầm về quyền

| Tình huống | Vì sao | Làm |
|---|---|---|
| Đặt `"defaultMode": "bypassPermissions"` trong `.claude/settings.json` mà không có tác dụng | Repo không được tự nới quyền cho mình. `auto` cũng vậy | Đặt ở settings cá nhân, managed, hoặc cờ `--permission-mode` |
| Luật `ask` cho `git push --force`, nhưng ai cũng bấm đồng ý | Hỏi mà không ai đọc thì như không hỏi | Việc **không bao giờ** được làm thì dùng `deny` |
| CI đang chạy `--dangerously-skip-permissions` | Mọi lệnh đều chạy được, kể cả lệnh bị dụ | `--permission-mode dontAsk` và liệt kê đúng lệnh cần ở `--allowedTools` |
| Không cho sửa `migrations/`, nhưng vẫn cần đọc | | `"deny": ["Edit(./migrations/**)"]`. Luật này áp cho mọi tool sửa file. Lệnh shell tự ghi file thì cần thêm [sandbox](07_security_safety.md#khoá-claude-code-cho-cả-công-ty) |

Công ty muốn cấm hẳn chế độ bỏ qua quyền thì đặt `permissions.disableBypassPermissionsMode: "disable"` trong managed settings.

Nguồn: [Permission modes](https://code.claude.com/docs/en/permission-modes) · [Permissions](https://code.claude.com/docs/en/permissions)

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
| `--resume <id>` / `--continue` | Tiếp phiên cụ thể / phiên gần nhất trong thư mục này |
| `--fork-session` | Dùng kèm cờ trên: mở **bản sao** có id mới, phiên gốc giữ nguyên |
| `--max-turns 20` | Trần số lượt, chỉ có trong `-p`. Mặc định **không có trần** |
| `--permission-prompts none` | Không có ai trả lời câu hỏi quyền thì từ chối luôn, không treo |
| `--bare` | Không nạp hook, skill, MCP, CLAUDE.md. Khởi động nhanh, nhưng **hook cũng không chạy** |

Trong script, kiểm tra trường `is_error` trước khi tin `result`.

Hai bước nối nhau trong CI, bước sau cần nhớ bước trước:

```bash
claude -p "Đọc thay đổi trong nhánh này, tìm lỗi logic" --add-dir ../thu-vien-chung
claude -p --continue "Viết nhận xét cho từng lỗi" --add-dir ../thu-vien-chung   # lặp lại --add-dir
```

`--continue` khi mở phiên tương tác thì **bỏ qua** các phiên tạo bằng `-p`. Muốn chắc chắn đúng phiên thì lấy `session_id` từ JSON của bước đầu rồi dùng `--resume`.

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

### Thử hướng khác, hoặc quay lại

| Bạn muốn | Dùng |
|---|---|
| Thử một hướng khác mà **giữ nguyên** cuộc trò chuyện này | `/branch` trong phiên, hoặc `claude --resume <id> --fork-session` |
| Bỏ những sửa đổi vừa rồi, quay về lúc trước một câu lệnh | `/rewind` (hoặc bấm `Esc` hai lần khi ô nhập trống) |
| Lấy lại file bị một lệnh Bash xoá hoặc ghi đè | **Git**. `/rewind` theo dõi file do tool sửa file đụng tới, file chỉ bị Bash đổi thì không |

Vì dòng cuối, hãy commit trước khi cho Claude chạy script sửa hàng loạt.

### Chạy nhiều phiên cùng lúc

Hai phiên cùng sửa một thư mục thì ghi đè lên nhau. Cho mỗi phiên một **worktree**: một bản checkout riêng, nhánh riêng, chung lịch sử Git.

```bash
claude --worktree sua-dang-nhap     # tạo .claude/worktrees/sua-dang-nhap, nhánh worktree-sua-dang-nhap
claude --worktree them-bao-cao      # mở ở terminal thứ hai
```

**Vừa mở worktree thì app báo thiếu biến môi trường?** Worktree chỉ có file Git quản lý, nên không có `.env`. Tạo file `.worktreeinclude` ở gốc repo, ghi theo cú pháp `.gitignore`:

```text
.env
.env.local
config/secrets.json
```

Các file bị Git bỏ qua mà khớp mẫu sẽ được tự chép vào worktree mới. Không cần commit `.env`.

### Máy của tôi hay cloud?

| | Remote Control | Phiên cloud (`claude --cloud "việc"`) |
|---|---|---|
| Chạy ở đâu | **Máy bạn**. Điện thoại chỉ là màn hình | Máy của Anthropic, thường trên bản clone mới từ GitHub |
| Thấy file chưa commit, `~/.claude`, server nội bộ | Có | **Không**. Hãy push trước |
| Gập laptop lại | Dừng, mở máy thì nối lại | Vẫn chạy |
| Chọn khi | Việc cần môi trường của máy mình | Việc tự đủ trong repo, chạy qua đêm |

- `claude --teleport` kéo phiên cloud **về** terminal. Không có chiều ngược lại cho phiên terminal đang mở: `--cloud "việc"` tạo phiên mới.
- **Hook chạy ở máy tôi mà không chạy ở phiên cloud?** Nó nằm ở `~/.claude/settings.json`. Chuyển vào `.claude/settings.json` của repo rồi **commit**. Skill và lệnh cá nhân cũng vậy.

Nguồn: [Worktrees](https://code.claude.com/docs/en/worktrees) · [Checkpointing](https://code.claude.com/docs/en/checkpointing#bash-command-changes-not-tracked) · [Sessions, mục "Branch a session"](https://code.claude.com/docs/en/sessions#branch-a-session) · [Claude Code trên web](https://code.claude.com/docs/en/claude-code-on-the-web) · [Remote Control](https://code.claude.com/docs/en/remote-control) · [Settings, mục "Settings in cloud sessions"](https://code.claude.com/docs/en/settings#settings-in-cloud-sessions)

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

**Ví dụ phân biệt:** đội có quy trình phát hành 12 bước, muốn gõ **một lệnh** là chạy. Đó là **skill**, đặt trong `.claude/skills/` và commit. Rules file có `paths` thì sai chỗ: nó nạp khi đụng tới một loại file, không phải khi bạn gọi, và nó là luật chứ không phải quy trình. `CLAUDE.md` thì tốn context ở mọi phiên, kể cả phiên không phát hành gì.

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

### Viết hook dạng lệnh cho đúng

Hook nhận JSON qua stdin. Nó trả lời bằng **exit code**:

| Exit code | Nghĩa | Ở `PreToolUse` |
|---|---|---|
| `0` | Ổn | Cho qua luồng quyền bình thường |
| `2` | **Chặn** | Lệnh bị chặn, chữ ở **stderr** gửi cho Claude |
| Số khác, ví dụ `1` | Hook bị lỗi | Lệnh **vẫn chạy** |

```bash
#!/bin/bash
# .claude/hooks/chan-force-push.sh, gắn vào PreToolUse, matcher "Bash"
LENH=$(jq -r '.tool_input.command')
if echo "$LENH" | grep -qE 'git push.* (--force|-f)( |$)'; then
  echo "Không được force push. Hãy tạo nhánh mới rồi mở pull request." >&2
  exit 2
fi
exit 0
```

Regex này chỉ để minh hoạ: nó bỏ lọt `git push -uf` và `git push origin +main`. Muốn chắc thì bật bảo vệ nhánh trên GitHub.

| Triệu chứng | Nguyên nhân | Sửa |
|---|---|---|
| Hook chạy, in cảnh báo, mà lệnh vẫn chạy | Dùng `exit 1` | `exit 2` |
| Bị chặn nhưng Claude thử lại y như cũ | Lý do in ra stdout | In ra **stderr**, nói luôn cách làm đúng |
| Script hỏng hoặc quá hạn thì lệnh lọt qua | Mặc định hook hỏng không chặn | `"onFailure": "block"` (cần Claude Code 2.1.295 trở lên) |
| Kiểm tra xong mà file đã bị ghi | Gắn ở `PostToolUse` | Muốn chặn thì phải là `PreToolUse` |
| Hook `Stop` bắt Claude làm mãi không dừng | Lần sau vẫn chặn tiếp | Thấy `stop_hook_active` là `true` thì `exit 0`. Claude Code cũng tự cho dừng sau 8 lần chặn liên tiếp, nhưng chỉ khi Claude không gọi tool nào xen giữa |
| Trả `permissionDecision` mà không có tác dụng | Đặt ở cấp ngoài cùng của JSON | Đặt trong `hookSpecificOutput`, thoát với mã 0 |
| Không biết hook có chạy không | | `/hooks` xem đã đăng ký chưa, rồi `claude --debug-file hook.log` đọc log |

**Hook format sau khi sửa** đọc đường dẫn file từ chính `tool_input`, đừng format cả repo:

```json
{
  "hooks": {
    "PostToolUse": [{
      "matcher": "Edit|Write",
      "hooks": [{"type": "command", "command": "jq -r '.tool_input.file_path' | xargs npx prettier --write"}]
    }]
  }
}
```

Nguồn: [Hooks](https://code.claude.com/docs/en/hooks) · [Hooks guide, mục "Stop hook hits the block cap"](https://code.claude.com/docs/en/hooks-guide#stop-hook-hits-the-block-cap)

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

Ở sự kiện `Stop`, `ok: false` làm Claude **làm tiếp** với `reason` làm chỉ dẫn. Để khỏi lặp mãi, Claude vẫn được dừng khi model trả thêm `impossible: true`, hoặc sau 8 lần bị chặn liên tiếp mà không gọi tool nào xen giữa. Việc kiểm tra được bằng code, như "test phải đạt", thì vẫn nên dùng hook dạng lệnh.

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

**Truyền tham số và duyệt sẵn tool:**

```markdown
---
name: sua-issue
description: Sửa một issue GitHub theo số. Dùng khi có người nói "sửa issue" kèm một con số.
allowed-tools: Bash(gh issue view *), Bash(npm test)
---
Sửa issue số $ARGUMENTS: đọc bằng `gh issue view`, viết test tái hiện, sửa, rồi chạy `npm test`.
```

Gõ `/sua-issue 482` thì `$ARGUMENTS` thành `482`. Cần nhiều tham số thì dùng `$0`, `$1`.

`allowed-tools` là **duyệt sẵn** cho lượt đang chạy skill, **không phải giới hạn**: tool không có tên vẫn gọi được, chỉ là theo luật quyền bình thường. Muốn cấm thì dùng `disallowed-tools` hoặc deny rule. Skill của repo lạ cũng có thể tự duyệt sẵn cho mình, nên hãy đọc trường này trước khi chạy.

Nguồn: [Skills, mục "Pre-approve tools for a skill"](https://code.claude.com/docs/en/skills#pre-approve-tools-for-a-skill)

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

**Cấu trúc thư mục hay bị sai:** chỉ `plugin.json` nằm trong `.claude-plugin/`. Mọi thứ khác nằm ở **gốc** plugin.

```text
my-plugin/
├── .claude-plugin/plugin.json      chỉ file này ở đây
├── skills/review/SKILL.md
├── agents/reviewer.md
├── hooks/hooks.json
└── .mcp.json
```

Đặt `skills/` vào trong `.claude-plugin/` thì Claude Code không tìm thấy skill. `claude plugin validate` kiểm tra manifest và nội dung plugin.

**Subagent đi kèm plugin bỏ qua ba trường** `hooks`, `mcpServers`, `permissionMode`. Cần hook thì đặt ở `hooks/hooks.json` của plugin. Hook ở đó chạy cho cả phiên chính, nên muốn áp riêng một subagent thì xét trường `agent_type`.

**Subagent "chỉ đọc" vẫn chạy được lệnh ghi?** Khai `disallowedTools: Write, Edit` vẫn để lại Bash và mọi tool MCP. Khai `tools: Read, Grep, Glob` thì chỉ còn đúng ba tool đó.

Nguồn: [Plugins](https://code.claude.com/docs/en/plugins) · [Subagents](https://code.claude.com/docs/en/sub-agents)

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
4. Hook `PreToolUse` in "cấm" rồi `exit 1`. Lệnh có chạy không?
5. Hook format chạy tốt trên máy bạn nhưng không chạy ở phiên cloud. Vì sao?

<details><summary>Đáp án</summary>

1. Hook `PostToolUse` với matcher `Edit|Write`. "Mỗi lần" là tín hiệu của hook.
2. Deny thắng: deny luôn được xét trước allow, và managed nằm trên user.
3. Plugin, phân phối qua marketplace, để cập nhật có phiên bản thay vì chép tay 20 lần.
4. Có. Chỉ `exit 2` mới chặn.
5. Hook nằm ở `~/.claude/settings.json`, phiên cloud không thấy. Chuyển sang `.claude/settings.json` rồi commit.
</details>

## Nguồn
Các mục bổ sung ở phần 2, 3, 5 và 7 đối chiếu với tài liệu chính thức ngày 29 và 30/12/2026: [Settings](https://code.claude.com/docs/en/settings) · [Memory](https://code.claude.com/docs/en/memory) · [Model](https://code.claude.com/docs/en/model-config) · [Server-managed settings](https://code.claude.com/docs/en/server-managed-settings) · [Headless](https://code.claude.com/docs/en/headless) · [GitHub Actions](https://code.claude.com/docs/en/github-actions) · [Skills](https://code.claude.com/docs/en/skills) · [Plugins](https://code.claude.com/docs/en/discover-plugins)

Luyện: [Đề mảng 3](de_mang_3.md) · [Mẹo riêng mảng 3](dang_de.md#riêng-bộ-6-claude-code)

Tiếp theo: [Mảng 4: Eval, Testing, Debugging](04_eval_testing_debugging.md)
