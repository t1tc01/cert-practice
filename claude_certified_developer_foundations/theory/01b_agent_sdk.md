# Mảng 1b: Claude Agent SDK

> Biết mỗi luật nên đặt ở đâu (quyền, hook, prompt), hội thoại được giữ thế nào giữa các lần gọi, và subagent thực sự nhận được gì.

Đọc [bài 01](01_agents_workflows.md) trước: bài đó dạy chọn kiến trúc, bài này đi vào cách cấu hình. Permission mode của Claude Code nằm ở [mảng 3](03_claude_code.md).

Tên tuỳ chọn viết theo Python. TypeScript dùng camelCase: `allowed_tools` → `allowedTools`, `can_use_tool` → `canUseTool`, `on_failure` → `onFailure`.

Thực hành: [lab bám đề 1.1–1.3](../lab_de_thi/huong_dan/mang_1.md)

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa | Đừng nhầm với |
|---|---|---|
| **`query()`** | Chạy một agent tới khi xong. Mặc định **mỗi lần gọi là một session mới** | Một lần gọi Messages API |
| **`ClaudeSDKClient`** | Client Python giữ một session mở, gửi nhiều tin, ngắt được giữa chừng | `query()` gọi nhiều lần |
| **`allowed_tools`** | Danh sách **duyệt sẵn**, không phải hỏi | Danh sách tool duy nhất được dùng |
| **`disallowed_tools`** | Danh sách **cấm**, đúng ở mọi permission mode | Bỏ tool khỏi `allowed_tools` |
| **`tools`** | Những tool có sẵn mà Claude nhìn thấy | `allowed_tools` |
| **`can_use_tool`** | Callback hỏi app của bạn khi chưa bước nào quyết định | Hook, thứ chạy ở **mọi** lệnh gọi khớp |
| **Matcher** | Mẫu so với **tên tool** để chọn hook nào chạy | Bộ lọc đường dẫn hay nội dung lệnh |
| **Session** | Lịch sử hội thoại, lưu thành file trên máy chạy agent | Trạng thái của file trong dự án |
| **`AgentDefinition`** | Khai báo một subagent: mô tả, prompt, tool, model | Prompt giao việc |

## 2. Quyền: sáu bước xét một lệnh gọi

```
1. Hook PreToolUse   deny thì chặn; allow thì vẫn phải qua bước 2 và 3
2. Luật deny         disallowed_tools, settings. Khớp là chặn, kể cả bypassPermissions
3. Luật ask          khớp thì nhảy tới bước 6
4. Permission mode   bypassPermissions duyệt gần hết; acceptEdits duyệt sửa file
5. Luật allow        allowed_tools, settings. Khớp là chạy luôn
6. can_use_tool      chỉ tới đây khi chưa bước nào quyết định
```

Ba hệ quả cần thuộc:

- **Tool ghi tên trần trong `allowed_tools` không tới `can_use_tool`.** Nó được duyệt ở bước 5. Kiểm tra đặt trong callback sẽ không bao giờ chạy cho tool đó.
- **`allowed_tools` không giới hạn gì.** `allowed_tools=["Read"]` cộng với `bypassPermissions` vẫn cho chạy `Bash`, `Write`, `Edit`. Muốn cấm thì dùng `disallowed_tools`.
- **Kiểm tra bắt buộc đặt ở bước 1.** Hook chạy trước mọi bước duyệt, nên không bị mode hay luật allow nào bỏ qua.

### Bẫy dấu `*`: duyệt sẵn luôn cả tool nguy hiểm
Lễ tân phải xác nhận trước mỗi lần huỷ lịch, nhưng lệnh huỷ cứ chạy và callback không được gọi. Lý do: `mcp__lichkham__*` khớp **mọi** tool của server, gồm cả `huy_lich`.

```python
# SAI: huy_lich được duyệt ở bước 5, không bao giờ tới can_use_tool
allowed_tools=["mcp__lichkham__*"]

# ĐÚNG: chỉ duyệt sẵn tool đọc. huy_lich vẫn dùng được, nhưng phải qua callback
allowed_tools=["mcp__lichkham__tim_gio_trong", "mcp__lichkham__xem_lich"]
can_use_tool=hoi_le_tan
```

| Viết trong `allowed_tools` | Duyệt sẵn cái gì |
|---|---|
| `mcp__lichkham__*` | Mọi tool của server, kể cả tool thêm sau này |
| `mcp__lichkham__xem_*` | Các tool có tên bắt đầu bằng `xem_` |
| `mcp__*` hoặc `*` | **Không gì cả**: bị bỏ qua. Trong `disallowed_tools` thì lại có tác dụng |

Bỏ khỏi danh sách rồi mà callback vẫn im thì xem có luật allow nào trong file settings, hoặc mode đang là `bypassPermissions`.

**Đừng nhờ model tự xác nhận.** Tham số `da_xac_nhan: true` do model điền, nên nó có thể điền `true` mà chưa hỏi ai.

Nguồn: [Agent SDK, Configure permissions](https://code.claude.com/docs/en/agent-sdk/permissions), mục "How permissions are evaluated" và "Allow and deny rules"

### Chọn cơ chế

| Yêu cầu trong đề | Dùng |
|---|---|
| Người dùng bấm duyệt từng lệnh | Mode `default`, **không** liệt kê tool đó trong `allowed_tools`, có `can_use_tool` |
| Chạy không người trông, cấm hẳn vài tool | `disallowed_tools` |
| Chạy không người trông, chỉ cho vài tool | `allowed_tools` + `dontAsk` |
| Được dùng tool, nhưng chỉ với một số tham số | Hook `PreToolUse` |
| Người duyệt mất hàng giờ, không giữ process | Hook `PreToolUse` trả `defer`, sau đó `resume` |
| Xem kế hoạch trước, duyệt xong thì sửa luôn | Mode `plan`, rồi `set_permission_mode("acceptEdits")` trong cùng session |

- Mode `default` mà không có `can_use_tool`: lệnh cần duyệt sẽ bị **từ chối**, không phải treo chờ.
- `dontAsk` biến mọi câu hỏi thành từ chối và **không** gọi `can_use_tool`. Vì vậy nó không hợp khi cần hộp thoại duyệt.
- `dontAsk` vẫn cho chạy những thứ vốn không cần duyệt, như đọc file trong thư mục làm việc.
- `disallowed_tools=["Bash"]` gỡ hẳn tool khỏi context. `["Bash(rm *)"]` giữ tool và chỉ chặn lệnh viết đúng mẫu, nên `/bin/rm` vẫn lọt.

### Tool tự viết: MCP server ngay trong process

Hàm Python của bạn thành tool qua hai bước: `@tool`, rồi `create_sdk_mcp_server`. Server này chạy **trong app của bạn**, không cần process hay cổng mạng riêng. SDK lo vòng lặp, lịch sử và việc gửi `tool_result`.

```python
from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, tool

@tool("tra_don", "Tra trạng thái giao của MỘT đơn theo mã DH-xxxxxx", {"ma_don": str})
async def tra_don(args):
    don = await kho.lay(args["ma_don"])
    if don is None:
        return {"content": [{"type": "text", "text": "Không có mã này."}], "is_error": True}
    return {"content": [{"type": "text", "text": don.trang_thai}]}

options = ClaudeAgentOptions(
    mcp_servers={"donhang": create_sdk_mcp_server(name="donhang", tools=[tra_don])},
    allowed_tools=["mcp__donhang__tra_don"],        # mcp__<khoá>__<tên tool>
)
```

Dùng cách này khi app **đã chạy trên Agent SDK** và cần thêm vài hàm riêng. Nếu app chỉ cần vòng lặp cho vài hàm, không cần đọc file hay session, thì Tool Runner gọn hơn ([bài 01](01_agents_workflows.md#3-chọn-runtime)). Viết MCP server chạy riêng chỉ đáng khi **nhiều app** cùng dùng.

**Skill và danh sách `tools`:** khi tự liệt kê `tools`, phải có `"Skill"` trong đó, nếu không Claude không gọi được skill nào dù file skill vẫn nằm đúng chỗ.

## 3. Hook trong SDK

Hook ở đây là hàm trong app của bạn, khác hook dạng lệnh shell ở bài 01. Nó trả về object thay vì exit code.

### Chọn sự kiện

| Cần gì | Sự kiện | Trả về |
|---|---|---|
| **Ngăn** hành động | `PreToolUse` | `permissionDecision: "deny"` |
| **Ép tham số** theo người đăng nhập | `PreToolUse` | `"allow"` + `updatedInput` |
| Ghi lại việc **đã thành công** | `PostToolUse` | `{}` |
| Ghi lại việc **thất bại** | `PostToolUseFailure` | `{}` |
| Không cho kết thúc khi chưa test | `Stop` | `decision: "block"` + `reason` |
| Nạp dữ liệu mới nhất vào mỗi lượt | `UserPromptSubmit` | `additionalContext` |
| Lưu bản đầy đủ trước khi tóm tắt | `PreCompact` | `{}` |

**`PostToolUse` không ngăn được gì**, vì tool đã chạy xong. Thấy "ngăn", "không bao giờ được" hoặc "giới hạn cứng" thì loại nó. Ngược lại, thấy "ghi mỗi email **đã gửi**" thì `PreToolUse` lại sai: nó ghi cả lần gửi hỏng.

### Ví dụ: mỗi quản lý chỉ xem cửa hàng của mình

```python
from claude_agent_sdk import ClaudeAgentOptions, HookMatcher

def build_options(signed_in_store: str) -> ClaudeAgentOptions:
    async def force_store(input_data, tool_use_id, context):
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "allow",
                # updatedInput thay TOÀN BỘ input, nên phải chép lại các trường cũ
                "updatedInput": {**input_data["tool_input"], "store_id": signed_in_store},
            }
        }

    return ClaudeAgentOptions(
        hooks={
            "PreToolUse": [
                HookMatcher(
                    matcher="mcp__stock__lookup",  # tên đầy đủ, không phải "lookup"
                    hooks=[force_store],
                    on_failure="block",            # hook hỏng thì chặn
                )
            ]
        },
    )
```

`store_id` lấy từ phiên đăng nhập, không lấy từ prompt. Model có truyền số nào thì cũng bị ghi đè. Vì `allow` duyệt luôn lệnh gọi, chỉ gắn hook này cho tool **đọc**, đừng gắn cho tool cần người duyệt.

### Năm bẫy của hook

1. **Matcher so tên tool.** Hook gắn vào `Write|Edit` không thấy lệnh `sed` chạy qua `Bash`. Muốn chặn ghi vào một thư mục bằng mọi đường thì thêm sandbox với `denyWrite`.
2. **Tool MCP có tên dài.** Tool tự viết cũng vậy: `mcp__<khoá trong mcp_servers>__<tên tool>`. Matcher chỉ gồm chữ, số, `_`, `-`, dấu cách, `,` và `|` được so **đúng nguyên tên**, nên `issue_refund` không khớp `mcp__payments__issue_refund`. Muốn khớp **mọi tool của một server** thì viết `mcp__payments__.*`: có `.*` thì matcher được hiểu là regex.
3. **Trả `{}` là không có ý kiến**, không phải từ chối. Ghi cảnh báo rồi trả `{}` thì lệnh vẫn đi tiếp.
4. **Hook ném lỗi thì hành động vẫn tiếp tục.** Log có cảnh báo `hook_callback_failed`. Hook dùng để gác cổng cần `on_failure="block"`. Riêng `PreToolUse` chạy quá thời gian thì mặc định đã chặn.
5. **Thứ tự đăng ký không có nghĩa.** Các hook khớp chạy song song, kết quả chặt nhất thắng: **deny > defer > ask > allow**.

> Ngoài phạm vi ghi chú gốc: `Stop` bỏ qua `on_failure`, và Claude Code cho dừng sau tám lần chặn liên tiếp mà không có tool nào được gọi. Nếu "chưa test thì không được mở pull request" là luật cứng, hãy kiểm tra thêm ở harness, ngay trước bước mở.

## 4. Kết thúc một lần chạy

Tin cuối cùng là `ResultMessage`. Đọc `subtype` **trước khi** dùng `result`.

| `subtype` | Nghĩa | Harness nên làm |
|---|---|---|
| `success` | Vòng lặp kết thúc | Kiểm tra tiếp `is_error`, rồi mới dùng `result` |
| `error_max_turns` | Chạm `max_turns`, **chưa xong** | Đánh dấu dở dang, hoặc `resume` với giới hạn cao hơn |
| `error_max_budget_usd` | Chạm trần chi phí | Như trên |
| `error_during_execution` | Lỗi giữa chừng | Báo lỗi, xem log |
| `error_max_structured_output_retries` | Không ra được JSON đúng schema | Coi là thất bại |

**Dùng schema (`output_format`) thì kiểm tra ba điều:** `subtype` là `success`, `is_error` không phải `True`, và `structured_output` **có mặt**. `success` chỉ nói vòng lặp đã dừng: lượt cuối bị từ chối vẫn có thể là `success`. Đừng đọc input của tool `StructuredOutput` trong stream, vì đó có thể là lần thử **đã trượt**. ([Structured outputs trong SDK](https://code.claude.com/docs/en/agent-sdk/structured-outputs#error-handling))

Chỉ `success` có `result`. Lấy đoạn text cuối cùng trong stream làm câu trả lời là sai: khi chạm giới hạn, đó chỉ là ghi chú giữa đường. Với lỗi kiểu này, tăng `max_turns` không sửa được gốc, vì harness vẫn không biết lần chạy nào dở dang.

`query()` gọi một phát sẽ ném exception **sau khi** trả kết quả lỗi, nên cần `try`.

## 5. Session: giữ hội thoại

| Cần gì | Dùng |
|---|---|
| Một việc, không hỏi tiếp | Một lần `query()` |
| Chat nhiều lượt trong một process, ngắt được | `ClaudeSDKClient` |
| App nhiều người dùng, khách quay lại sau | Lưu `session_id` theo từng khách, truyền `resume` |
| Chỉ có một cuộc hội thoại, process khởi động lại | `continue_conversation=True` |
| Thử hướng khác mà giữ hướng cũ | `resume` + `fork_session=True`, lưu cả hai ID |
| Container bị thay, nhiều máy | `session_store` ghi transcript ra kho ngoài, rồi `resume` |

```python
from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

async def reply(claim_id: str, text: str, db) -> str | None:
    options = ClaudeAgentOptions(resume=db.get_session(claim_id), max_turns=20)
    answer = None
    try:
        async for message in query(prompt=text, options=options):
            if isinstance(message, ResultMessage):
                db.save_session(claim_id, message.session_id)
                if message.subtype == "success" and not message.is_error:
                    answer = message.result
    except Exception as error:
        db.log_error(claim_id, error)
    return answer  # None nghĩa là chưa có câu trả lời dùng được
```

Bốn điểm hay bị hỏi:

- **`continue_conversation` lấy session gần nhất trong thư mục.** Với nhiều khách, session đó thường là của người khác.
- **Session giữ hội thoại, không giữ file.** Fork cũng không tách file: hai nhánh cùng thư mục vẫn thấy file của nhau.
- **Job chạy song song cần `cwd` riêng.** Mặc định mọi session dùng chung thư mục của app, nên các file `results.csv` ghi đè nhau. `session_store` không sửa lỗi này.
- **Việc độc lập thì tách session.** Dồn 200 hồ sơ vào một session làm nội dung hồ sơ trước lây sang quyết định sau. Tóm tắt bớt vẫn còn lây.

### Khi context bị tóm tắt

Gần đầy context, SDK tự **compact** và phát `compact_boundary`. Chi tiết ở đầu hội thoại có thể mất. Hỏi "thông tin này phải sống bao lâu?" để chọn chỗ đặt:

| Thông tin | Đặt ở | Vì sao |
|---|---|---|
| Luật đúng suốt phiên | `CLAUDE.md`, nạp qua `setting_sources` | Có mặt lại ở mọi request |
| Điều phải giữ khi tóm tắt | Mục hướng dẫn tóm tắt trong `CLAUDE.md` | Bộ tóm tắt đọc file này |
| Tiến độ: file nào đã xong | Checklist trên đĩa, cập nhật sau mỗi bước, đọc trước bước kế | Compact đổi hội thoại, không đổi đĩa |
| Danh sách hàng trăm việc | Code điều phối. TypeScript SDK có tool `Workflow` | Danh sách không phụ thuộc context |

`PreCompact` lưu transcript để **người** xem lại. Bản lưu nằm ngoài context, nên nó không giúp agent nhớ luật hay biết việc nào đã làm.

**Dự án kéo dài nhiều session:** phiên đầu tạo nhật ký tiến độ, danh sách tính năng và cách khởi động dự án. Các phiên sau đọc những file đó trước. Chỉ đánh dấu một tính năng là xong sau khi kiểm tra end-to-end, vì "unit test qua" chưa phải là chạy được. Lưu nguyên transcript để đọc lại thì tốn context mà vẫn khó tìm.

## 6. Subagent

### Nó nhận được gì

| Nhận | Không nhận |
|---|---|
| `prompt` trong `AgentDefinition`, làm system prompt | Hội thoại của agent chính |
| Prompt giao việc mà agent chính viết | System prompt của agent chính |
| `CLAUDE.md` của dự án | Kết quả tool agent chính đã đọc |

Agent chính chỉ nhận **báo cáo cuối**, không thấy các bước bên trong. Vì vậy có hai chỗ hay thiếu thông tin: lúc giao việc và lúc báo cáo.

> Ngoài phạm vi ghi chú gốc: bản mới có loại subagent `fork` chép cả hội thoại của agent chính. Trong đề, trừ khi nhắc tới fork, hãy coi subagent bắt đầu với context trống.

### Đặt đúng thứ vào đúng trường

| Trường | Trả lời câu hỏi | Dấu hiệu đặt sai |
|---|---|---|
| `description` | **Khi nào** giao việc cho nó? | Agent chính tự làm hết, hoặc giao nhầm |
| `prompt` | Nó **luôn** phải làm thế nào? | Báo cáo thiếu nguồn, sai định dạng |
| Prompt giao việc | **Lần này** cần biết gì? | Nó tìm lại từ đầu, sửa nhầm file |
| `tools` | Nó **được phép** làm gì? | "Chỉ đọc" mà vẫn sửa file |
| `model` | Chạy trên hạng model nào? | Việc tra cứu đơn giản bị tính giá model lớn |
| `maxTurns` | Dừng cứng ở đâu? | Lặp hàng giờ |

```python
from claude_agent_sdk import AgentDefinition

contract_reader = AgentDefinition(
    description="Đọc MỘT hợp đồng và trích rủi ro. Dùng khi cần xem xét nội dung hợp đồng.",
    prompt="Trích rủi ro tài chính. Mỗi con số phải kèm tên tài liệu và số trang.",
    tools=["Read", "Grep", "Glob"],
    model="haiku",
    maxTurns=15,
)
```

- **Bỏ trống `tools` là thừa hưởng tool của agent chính**, gồm cả `Edit` và `Bash`. Câu "đừng sửa file" trong prompt không chặn được.
- Danh sách chỉ đọc là `Read`, `Grep`, `Glob`. Có `Bash` thì không còn là chỉ đọc.
- Đưa `Edit` vào `disallowed_tools` ở cấp ngoài cùng sẽ cấm luôn agent chính. Muốn giới hạn riêng subagent thì sửa `tools` của nó.
- Trong Python, các trường nhiều từ của `AgentDefinition` vẫn viết camelCase: `maxTurns`, `disallowedTools`.
- Chạm `maxTurns`, subagent trả kết quả đánh dấu là chưa trọn vẹn. "Dừng sau ba lần thử" viết trong prompt thì chính model đang lặp phải tự đếm.

**Subagent chạy trên model nào?** Lấy giá trị đầu tiên tìm thấy:

1. `model` mà agent chính truyền lúc giao việc.
2. Trường `model` trong định nghĩa subagent.
3. Biến môi trường `CLAUDE_CODE_SUBAGENT_MODEL`, áp cho subagent chưa khai báo model, trừ hai con có sẵn là Explore và Plan.
4. Model của agent chính.

Vì vậy muốn **một** subagent rẻ hơn thì đặt `model` ở đúng định nghĩa của nó. Đặt biến môi trường sẽ kéo theo cả những subagent khác.

### Khi nào nên và không nên dùng

| Nên | Không nên |
|---|---|
| Đọc nhiều, trả ít: log, test, hợp đồng dài | Sửa một dòng, tra một file |
| Các phần **độc lập**, chạy song song được | Phần sau cần quyết định của phần trước |
| Cần tập tool hẹp hơn | Việc nhỏ gọn trong một context |
| Cần người kiểm tra độc lập với bản gốc | Chỉ để "chia vai" cho giống tổ chức |

Các phần của một kết quả mâu thuẫn nhau vì phụ thuộc nhau: gộp về một agent làm tuần tự, đừng thêm một subagent đi tìm mâu thuẫn.

### Điều phối nhiều subagent

- **Giao việc:** mỗi subagent có mục tiêu riêng, nguồn, định dạng trả về và ranh giới. Đề bài một dòng khiến chúng tìm trùng nhau.
- **Mức công sức:** ghi rõ trong prompt của agent chính: câu hỏi đơn giản một agent, so sánh thì vài agent, nghiên cứu rộng mới dùng nhiều.
- **Kết quả dài phải giữ nguyên:** subagent lưu ra file và trả đường dẫn kèm tóm tắt. Để agent chính chép lại bảng số liệu thì dễ rơi dòng.
- **Sửa file song song:** subagent khai báo bằng file `.claude/agents/*.md` đặt `isolation: worktree` để mỗi bản có thư mục riêng.
- **Chặn bùng nổ:** giới hạn độ sâu và số lượng chạy cùng lúc qua `env` (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`, `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`), thêm `max_budget_usd` cho cả cây agent.
- **Làm tiếp việc cũ:** `resume` đúng session và nêu ID của subagent. Tạo subagent mới cùng loại thì nó không nhớ gì.

## 7. Đọc triệu chứng, tìm chỗ sửa

| Trace cho thấy | Nguyên nhân | Sửa ở | Đáp án sai hay gặp |
|---|---|---|---|
| Callback duyệt không có log nào | Tool đã nằm trong `allowed_tools` | Hook `PreToolUse` | Viết lại callback |
| Hook không có log nào | Matcher sai tên, hoặc đi qua `Bash` | Tên `mcp__…`, sandbox | `on_failure` |
| Hook báo lỗi rồi lệnh vẫn chạy | Mặc định là cho qua | `on_failure="block"` | Cảnh báo bằng `PostToolUse` |
| Mỗi tin nhắn một session ID | `query()` tạo session mới | Lưu ID, `resume` | Dặn "nhớ kỹ" trong `CLAUDE.md` |
| Quên luật sau `compact_boundary` | Luật nằm ở tin nhắn đầu | `CLAUDE.md` | Lưu transcript bằng `PreCompact` |
| Làm lại việc đã xong | Tiến độ chỉ có trong hội thoại | Checklist trên đĩa | Hạ ngưỡng compact |
| Báo cáo rỗng nhưng job "hoàn thành" | Không đọc `subtype` | Harness | Tăng `max_turns` |
| Subagent báo cáo thiếu nguồn | Luật chỉ có ở agent chính | `prompt` của subagent | Sửa `description` |

Hai dạng đáp án sai gặp nhiều nhất là nhờ model cố hơn và ghi nhận khi sự việc đã rồi. Câu hỏi dùng để lọc: **"Nếu model làm sai ở đúng lượt này, thứ gì chặn nó lại?"** Không trả lời được thì đó chưa phải cách sửa.

## Nguồn
Đối chiếu với tài liệu chính thức ngày 28/12/2026. Các ví dụ là đoạn rút gọn, chưa chạy với API thật.

- [Permissions](https://code.claude.com/docs/en/agent-sdk/permissions)
- [Hooks](https://code.claude.com/docs/en/agent-sdk/hooks)
- [Agent loop và result](https://code.claude.com/docs/en/agent-sdk/agent-loop)
- [Sessions](https://code.claude.com/docs/en/agent-sdk/sessions) và [session storage](https://code.claude.com/docs/en/agent-sdk/session-storage)
- [Subagents](https://code.claude.com/docs/en/agent-sdk/subagents)
- [Custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools) và [skills](https://code.claude.com/docs/en/agent-sdk/skills)

Tiếp theo: [Mảng 2: Applications and Integration](02_applications_integration.md) · Luyện: [Đề ôn mảng 1](de_mang_1.md) · Cách chọn đáp án: [Dạng đề](dang_de.md)
