# Mảng 2: Applications and Integration

> Nắm đúng cơ chế Messages API, quyết định cái gì đi qua ranh giới ứng dụng, giữ cấu hình tái lập được, và xử lý từng loại lỗi theo bản chất của nó.

| Phần | Thực hành |
|---|---|
| A. Cơ chế Messages API | [lab_messages_api](../lab_messages_api/README.md), [lab bám đề 2.1–2.2](../lab_de_thi/huong_dan/mang_2.md) |
| B. Ranh giới ứng dụng | [lab_app_boundary](../lab_app_boundary/README.md) |
| C. Cấu hình và SDLC | Lý thuyết ở bài này |
| D. Khả năng chống chịu | [lab_offline bài 1 và 2](../lab_offline/README.md), [lab bám đề 2.3–2.4](../lab_de_thi/huong_dan/mang_2.md) |

---

## A. Cơ chế Messages API

### Bảng `stop_reason` đầy đủ
| Giá trị | Nghĩa | Ứng dụng làm gì |
|---|---|---|
| `end_turn` | Model nói xong | Dùng câu trả lời |
| `tool_use` | Model muốn chạy tool | Chạy mọi khối, trả `tool_result` ở user message **ngay sau** |
| `max_tokens` | Chạm trần, bị cắt cụt | Tăng trần hoặc gọi tiếp. `tool_use` bị cắt thì **bỏ**, gọi lại với trần cao hơn |
| `pause_turn` | Vòng lặp server tool tạm nghỉ | Gửi lại **nguyên** content assistant, không thêm user message |
| `refusal` | Từ chối vì an toàn, vẫn là **HTTP 200** | Xử lý riêng, đừng đọc content như câu trả lời |
| `stop_sequence` | Gặp chuỗi dừng bạn đặt | Đọc trường `stop_sequence` |
| `model_context_window_exceeded` | Đầy context window | Coi như bị cắt cụt. Chia nhỏ input, tăng `max_tokens` không giúp |
| `schema_enforcement_failed` | Model mới (sau thế hệ 5.5) không khớp được schema | Bỏ response, không chạy tool trong đó |

Năm giá trị đầu là phần cốt lõi của kỳ thi. Hãy luôn có nhánh mặc định cho giá trị lạ.

### Định nghĩa các mảnh ghép
- **Content block**: một phần tử của `content`, có `type`.
- **`tool_use_id`**: mã nối một `tool_result` với đúng `tool_use` của nó.
- **Thinking block**: phần model suy luận trước khi trả lời, có **chữ ký** (signature). Trong vòng lặp tool phải gửi lại nguyên vẹn, sửa là hỏng chữ ký.
- **Prefill**: để sẵn phần đầu câu trả lời trong lượt assistant cuối. Model từ 4.6 trở đi trả 400. Thay bằng structured outputs.
- **Streaming**: nhận response theo từng mẩu qua **SSE** (server-sent events) thay vì chờ trọn vẹn.
- **Batch**: gửi nhiều request bất đồng bộ, rẻ hơn 50%, hầu hết xong trong 1 giờ, tối đa 24 giờ. Kết quả **không theo thứ tự**, ghép bằng `custom_id`.
- **Client tool / server tool**: code của bạn chạy / hạ tầng Anthropic chạy (ví dụ web search).

### API không tự làm hộ bạn
Nhiều đáp án sai trong đề gán cho API một khả năng nó không có.

| Dễ tưởng rằng | Thực tế |
|---|---|
| API nhớ hội thoại theo API key, `metadata` hay mã phiên | Messages API **không giữ trạng thái**: gửi lại đủ các lượt user và assistant mỗi lần |
| `metadata.user_id` để nối các request | Chỉ giúp Anthropic phát hiện lạm dụng. Dùng mã băm hoặc UUID, không dùng tên hay email |
| Model sẽ gọi được API nếu mô tả tool có URL | Client tool do **code của bạn** chạy. Model chỉ xin gọi |
| `idempotentHint` chặn gọi trùng | Đó chỉ là gợi ý mô tả tool trong MCP. Chống trùng là việc của backend |
| Kết quả batch trả về đúng thứ tự gửi | Không. Ghép bằng `custom_id` |

Ngoại lệ đang ở bản beta là *message threads*: API giữ hội thoại trong **thời gian ngắn**, nên backend vẫn phải lưu bản của mình. Ba luật ở request nối tiếp:

- Chỉ gửi **tin mới**. Gửi lại tin cũ thì nó có thể xuất hiện hai lần hoặc gây lỗi.
- `system` và `tools` chỉ gửi ở request **tạo** thread. Gửi lại, kể cả `null`, là 400.
- `model`, `thinking`, `output_config`, `tool_choice` và header beta phải gửi mỗi lần và **giữ nguyên**, nếu không là 400. Muốn đổi thì tạo thread mới với trọn hội thoại. Gặp `thread_not_found` cũng làm như vậy.

### Thêm chỉ dẫn giữa hội thoại
Nhân viên bật chế độ "khách VIP" ở lượt 30. Sửa `system` ở đầu thì mất cache của cả hội thoại. Thay vào đó, chèn một message `role: "system"` vào **cuối** `messages`: phần trước giữ nguyên nên vẫn đọc từ cache, và chỉ dẫn vẫn có uy lực của system prompt.

```python
messages.append({"role": "system", "content": "Khách này là VIP: được đổi vé miễn phí một lần."})
```

- Phải đứng ngay sau một lượt `user`, không chen giữa `tool_use` và `tool_result`.
- Sonnet 5.5 và Haiku 5.5 có thể **bỏ qua** nó khi nó đứng ngay sau `tool_result`, vì coi đó là chữ không đáng tin.
- **Đừng dán chữ lạ vào đây** (email, trang web, kết quả tool): Claude sẽ coi đó là lệnh của bạn.
- Cần model hỗ trợ: Opus 4.8 trở lên, Sonnet 5.5 và 5.6, Haiku 5.5, dòng Fable 5. Sonnet 5 thì không.

### Dùng SDK hay gọi HTTP thẳng

SDK **không làm Claude trả lời khác đi**. Nó chỉ lo phần vận chuyển. Hai bên ra kết quả khác nhau thì bật log của SDK, so từng trường của hai request.

| SDK lo sẵn | Gọi HTTP thẳng thì tự làm |
|---|---|
| Header xác thực, `anthropic-version`, `content-type` | Gửi đủ cả ba. Thiếu `anthropic-version` là 400 |
| Retry lỗi tạm thời | Tự viết backoff và jitter |
| Đọc luồng SSE, kiểu dữ liệu, phân trang | Tự parse |

Gọi HTTP thẳng hợp với thiết bị nhúng hoặc ngôn ngữ không có SDK.

| Tình huống trong đề | Cách làm |
|---|---|
| Xử lý mỗi loại lỗi một kiểu | Bắt đúng lớp lỗi: `RateLimitError`, `BadRequestError`... |
| Danh sách luôn chỉ có 20 dòng | `.data` là **một trang**. Lặp thẳng trên kết quả để SDK tự lật trang |
| App async bị đứng khi chờ Claude | `AsyncAnthropic` và `await` |
| Tham số mới, SDK đang ghim chưa có | `extra_body` ở môi trường thử, nâng SDK xong thì chuyển về tham số thường |
| Phân biệt trường `null` với trường không có | Kiểm tra tên trường trong `model_fields_set` |
| Xem request thật sự gửi đi | `ANTHROPIC_LOG=debug`. Log chứa cả prompt, đừng bật bừa ở production |
| TypeScript đi qua proxy công ty | `fetchOptions`: Node.js dùng `dispatcher` với `ProxyAgent` của `undici`, Bun dùng `proxy` |
| Nâng SDK làm CI báo lỗi kiểu | Bản **minor** có thể đổi kiểu dữ liệu. Ghim đúng phiên bản trong lockfile, nâng định kỳ qua pull request |

```python
import anthropic

client = anthropic.Anthropic(timeout=60.0)          # giây; đặt rõ thay vì để mặc định 10 phút

try:
    response = client.messages.create(model=MODEL, max_tokens=1000, messages=messages)
except anthropic.RateLimitError:                    # 429: lỗi tạm thời
    dua_lai_hang_cho(messages)
except anthropic.BadRequestError as loi:            # 400: gửi lại cũng hỏng
    ghi_log_va_bo(messages, loi)

for batch in client.messages.batches.list(limit=20):    # tự lật hết các trang
    print(batch.id, batch.processing_status)
```

**Hiện chữ dần trên trình duyệt:** backend mở streaming với Claude rồi chuyển tiếp cho trình duyệt qua SSE hoặc WebSocket. Phía Claude chỉ là SSE trên HTTP thường, không cần WebSocket. API key luôn ở lại backend.

### Batch: huỷ, hết hạn và lưu kết quả

- **Huỷ không có nghĩa là mất hết.** Trạng thái `canceling` chưa phải kết thúc. Đợi `processing_status` thành `ended` rồi đọc kết quả: request nào xong trước lúc huỷ vẫn có, và vẫn tính tiền.
- **Kết quả tải được trong 29 ngày** kể từ lúc tạo batch. Sau đó batch vẫn hiện trong danh sách nhưng kết quả không còn. Cần lâu hơn thì lưu về kho của mình ngay khi batch xong.
- **Giới hạn mỗi batch:** 100.000 request hoặc 256 MB, chạm mốc nào trước thì dừng ở đó. Nhiều hơn thì chia thành nhiều batch. Khối dùng chung nằm trong mọi request nên bị tính lặp lại: 20 KB × 100.000 request đã là 2 GB.
- **Gửi lại batch cũ không lấy được kết quả cũ.** API không nhớ câu trả lời trước. Nó chạy lại từ đầu, tính tiền lần nữa, và chữ có thể khác.
- Request `errored`, `canceled` và `expired` không bị tính tiền.

### Đọc luồng streaming

```
message_start
  content_block_start → content_block_delta (nhiều lần) → content_block_stop    lặp cho từng khối
message_delta
message_stop
```

| Event | Chứa gì | Cần nhớ |
|---|---|---|
| `message_start` | Vỏ message, `content` rỗng | `stop_reason` còn là `null`, `output_tokens` gần 0. Đừng đọc hai giá trị này ở đây |
| `content_block_start` | Loại khối, `id` và `name` của tool | `input` của tool lúc này **rỗng** |
| `content_block_delta` | `text_delta`, `input_json_delta`, `thinking_delta`, `signature_delta` | Gom theo `index`. Khối thinking phải lưu cả **chữ ký** thì lượt sau mới gửi lại được |
| `content_block_stop` | Khối đã đóng | Lúc này mới parse JSON của tool |
| `message_delta` | `stop_reason` và `usage` | `usage` là số **cộng dồn**, đừng cộng thêm lần nữa |
| `message_stop` | Hết luồng | Dấu hiệu **duy nhất** cho biết câu trả lời đã về đủ |
| `ping` | Không có nội dung | Bỏ qua, có thể đến bất cứ lúc nào |
| `error` | Lỗi, dù HTTP đã là 200 | Coi là thất bại, phần đã nhận là dở dang |
| Tên lạ | Event mới thêm sau này | Bỏ qua, không ném lỗi |

Dùng SDK thì để SDK gom hộ:

```python
with client.messages.stream(model=MODEL, max_tokens=64000, messages=messages) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
    msg = stream.get_final_message()      # đủ content, stop_reason, usage
```

Tự đọc event thì phải theo đúng các luật trong bảng:

```python
def read_stream(events):
    text, tools, stop_reason, done = "", {}, None, False
    for ev in events:
        kind = ev["type"]
        if kind == "content_block_start" and ev["content_block"]["type"] == "tool_use":
            tools[ev["index"]] = {**ev["content_block"], "json": ""}
        elif kind == "content_block_delta":
            d = ev["delta"]
            if d["type"] == "text_delta":
                text += d["text"]
            elif d["type"] == "input_json_delta":
                tools[ev["index"]]["json"] += d["partial_json"]     # chỉ gom, chưa parse
        elif kind == "content_block_stop" and ev["index"] in tools:
            tools[ev["index"]]["closed"] = True
        elif kind == "message_delta":
            stop_reason = ev["delta"]["stop_reason"]
        elif kind == "message_stop":
            done = True
        elif kind == "error":
            raise RuntimeError(ev["error"]["type"])
        # ping và event lạ: bỏ qua

    if not done:
        raise RuntimeError("luồng đứt giữa chừng, câu trả lời chưa đủ")
    calls = []
    if stop_reason == "tool_use":                                   # lý do khác thì không chạy tool
        calls = [{"id": t["id"], "name": t["name"], "input": json.loads(t["json"] or "{}")}
                 for t in tools.values() if t.get("closed")]
    return text, calls, stop_reason
```

**Hai kiểu "câu trả lời bị cụt", hai cách sửa:**

| Dấu hiệu trong trace | Nghĩa | Sửa |
|---|---|---|
| Có `message_stop`, `stop_reason` là `max_tokens` | Chạm trần output | Tăng `max_tokens` hoặc xin viết tiếp |
| **Không có** `message_delta` và `message_stop` | Kết nối đứt | Đánh dấu chưa đủ, rồi gửi lại hoặc xin viết tiếp |

**Xin viết tiếp thế nào?** Từ Claude 4.6: giữ phần chữ đã nhận, gửi **user message** mới yêu cầu viết tiếp từ đó. Khối `tool_use` và thinking dở dang không nối tiếp được. Nếu request dùng structured outputs hoặc `strict` thì bỏ phần dở và gửi lại từ đầu.

**`strict: true` không chữa lỗi parse khi streaming.** JSON vẫn đến từng mảnh, `strict` chỉ lo cho input **hoàn chỉnh** khớp schema.

### Vòng lặp tool: bốn luật hay sai
1. `stop_reason` là `tool_use` thì **code của bạn** chạy tool. Chỉ hiện chữ "Để tôi kiểm tra..." rồi chờ người dùng là quên bước này.
2. Kết quả gửi về bằng khối `tool_result` trong **user message**, không phải assistant message, và phải ở message **ngay sau** lượt có `tool_use`.
3. Một lượt có nhiều `tool_use` thì chạy hết, trả **tất cả** `tool_result` trong **một** user message. Chữ thêm vào phải đứng **sau** các `tool_result`.
4. Lưu lượt assistant **nguyên vẹn** (cả `tool_use` và thinking) trước khi gửi kết quả. Thiếu nó, `tool_use_id` không trỏ vào đâu và API trả 400.

Tool lỗi thì vẫn trả `tool_result`, kèm `is_error: true` và lý do ([mảng 8](08_tools_mcp.md)).

```python
messages.append({"role": "assistant", "content": r.content})          # luật 4
messages.append({"role": "user", "content": [                         # luật 2 và 3
    {"type": "tool_result", "tool_use_id": "toolu_A", "content": "Còn 12 cái"},
    {"type": "tool_result", "tool_use_id": "toolu_B", "is_error": True,
     "content": "Kho Đà Nẵng không phản hồi sau 10 giây. Thử lại sau."},
]})
```

**Messages API không có `role: "tool"`.** Đó là cách của một số API khác. Ở đây kết quả tool là một khối nằm trong user message.

**Tool chạy lâu** có cách trả kết quả thật ở message sau (*async tools*, dùng trường `status`). Nhưng mỗi `tool_use` vẫn phải có một `tool_result` đầu tiên ngay ở message kế tiếp.

Nguồn: [Handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls) · [Make tool calls async](https://platform.claude.com/docs/en/agents-and-tools/tool-use/make-tool-calls-async)

### `tool_use` bị cắt ngang: đừng chạy
Tool `luu_trang` nhận cả nội dung trang. Trang dài thì chạm `max_tokens`, input bị cắt, mà app vẫn chạy nên lưu trang cụt. Xét `stop_reason` **trước** khi chạy tool:

```python
if r.stop_reason == "max_tokens" and r.content and r.content[-1].type == "tool_use":
    r = goi_claude(messages, max_tokens=TRAN_CAO_HON)      # gửi lại request cũ, bỏ response cụt
```

- **Có `strict` thì gửi lại ở mọi lần dừng vì `max_tokens`.** Response có thể thiếu hẳn lệnh gọi bị cắt, nên không thấy `tool_use` cũng chưa chắc là đủ. Đoạn code trên dành cho tool không có `strict`.
- **Đừng chạy rồi mới báo `is_error`.** `is_error` dành cho tool đã được gọi **đúng** mà thất bại. Ở đây trang cụt đã bị lưu mất rồi, và trần cũ vẫn làm lần sau bị cắt tiếp.
- **Đừng tự điền phần thiếu.** Lỗi biến thành dữ liệu trông hợp lý.
- Trang dài hơn cả trần tối đa của model thì cho tool nhận **từng phần**.

Nguồn: [Handling stop reasons, mục `max_tokens`](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons#max-tokens), phần "Incomplete tool use blocks"

### Gọi server tool và client tool trong cùng một lượt
Request khai báo cả `web_search` lẫn `get_inventory`, và Claude gọi cả hai. **Chỉ chạy `get_inventory`.** Nhìn `type` của khối để biết việc của ai:

| Khối | Ai chạy | Bạn làm gì |
|---|---|---|
| `tool_use` (id `toolu_...`) | Code của bạn | Chạy, trả `tool_result` |
| `server_tool_use` (id `srvtoolu_...`) | Anthropic | Không chạy, không trả `tool_result` |

Khi hai loại được gọi **song song**, API dừng lại chờ bạn trước:

1. `stop_reason` là `tool_use`, không phải `pause_turn`. Khối `server_tool_use` **chưa có kết quả** đi kèm: đó là bình thường, không phải lỗi.
2. Gửi lại lượt assistant nguyên vẹn, rồi một user message **chỉ gồm** các `tool_result`. Giữ nguyên `tools`.
3. API chạy nốt server tool. Kết quả của nó nằm ở đầu response **kế tiếp**.

**Ngoại lệ của luật 3 ở trên:** trong trường hợp này không được thêm chữ sau `tool_result`. API sẽ hiểu là lượt đã kết thúc và trả 400, vì server tool còn dang dở.

Nguồn: [Server tools, mục "Mixing server tools and client tools in one turn"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/server-tools#mixing-server-tools-and-client-tools-in-one-turn)

### `tool_choice`

| Giá trị | Model được làm gì |
|---|---|
| `auto` | Tự quyết định gọi tool hay trả lời. Mặc định khi có tool |
| `any` | Phải gọi một tool nào đó |
| `tool` + `name` | Phải gọi đúng tool này |
| `none` | Không được gọi tool |

- **Ép tool thì mất phần chữ.** Cần lời nhắn cho người dùng **và** bản ghi có cấu trúc trong cùng một lượt thì để `auto`, dặn viết lời nhắn trước rồi gọi tool.
- **Model mới không cho ép.** Opus 5.5 và 5.6, Sonnet 5.5 và 5.6, Fable 5.1 và 5.2 trả **400** với `any` và `tool`. Thay bằng `auto` kèm lời dặn nêu tên tool, rồi kiểm tra response có `tool_use` không. Nếu chỉ cần JSON thì dùng structured outputs.
- **Mỗi lượt tối đa một tool:** đặt `disable_parallel_tool_use: true` **bên trong** `tool_choice`. Dùng khi tool sau cần kết quả của tool trước.

```python
tool_choice={"type": "auto", "disable_parallel_tool_use": True}
```

Đừng dùng `none` để chặn gọi song song: nó tắt luôn việc gọi tool.

### Tool có tác dụng phụ: idempotency key
Tiền đã trừ nhưng phản hồi bị mất, code gọi lại, khách bị trừ hai lần. Cách chống:

1. **Backend** tạo một key cho mỗi *ý định* mua, ví dụ lúc khách bấm xác nhận.
2. Lưu key kèm kết quả vào nơi bền vững.
3. Mọi lần thử lại dùng **cùng key** đó. Đã có kết quả thì trả lại kết quả cũ.

**Đừng để model điền key.** Mỗi lần gọi lại nó có thể sinh key khác, và hệ thống coi đó là đơn mới.

### Ép schema: hai chỗ khác nhau

| Muốn ép cái gì | Dùng |
|---|---|
| **Câu trả lời cuối** là JSON | `output_config.format` với JSON schema |
| **Tham số tool** đúng kiểu, đủ trường | `strict: true` trên từng tool |
| Cả hai | Bật cả hai trong một request |

Dặn trong prompt, đưa `input_examples` hay mô tả trường chỉ làm model đúng **thường xuyên hơn**. Đề hỏi "most reliably" thì chọn một trong hai cách trên. Với `claude -p`, `--output-format json` chỉ bọc kết quả vào JSON; muốn ép nội dung thì thêm `--json-schema` và đọc `structured_output`.

**Schema không nhận gì?**

| Viết trong schema | API làm gì | Thay bằng |
|---|---|---|
| `minimum`, `maximum`, `multipleOf` | Trả **400** | Kiểm tra trong code |
| `minLength`, `maxLength` | Nhận nhưng **không ép** | Kiểm tra trong code |
| `additionalProperties` khác `false` | Trả **400** | Đặt `false` ở mọi object |
| `oneOf`, schema đệ quy | Trả **400** | `anyOf`; danh sách phẳng có id cha |
| Regex có lookahead, backreference | Không hỗ trợ | Regex đơn giản, phần còn lại kiểm tra trong code |
| `dict` không khai báo khoá | Luôn trả về `{}`, **không báo lỗi** | Biết trước khoá: model lồng nhau. Không biết: mảng các cặp `ten`, `gia_tri` |

Dùng được: `enum`, `const`, `anyOf`, `format` như `email` và `date`, `minItems` bằng 0 hoặc 1.

> **Khác biệt với đề luyện:** có câu coi `minLength`, `maxLength` cũng gây lỗi 400. Tài liệu hiện tại ghi là nhận nhưng không ép. Cách xử lý như nhau: bỏ khỏi schema, kiểm tra trong code.

SDK Python và TypeScript, khi nhận Pydantic hoặc Zod, tự gỡ các ràng buộc này trước khi gửi rồi kiểm tra lại ở phía bạn. Schema viết tay thì được gửi nguyên.

**Từng schema đều đúng mà request vẫn bị 400 vì quá phức tạp?** Giới hạn tính trên **tổng mọi schema `strict`** trong request. Với Claude 5.5 trở về trước: tối đa 20 tool `strict`, **24 tham số không bắt buộc**, 16 tham số kiểu `anyOf` hoặc cho phép `null`. Model mới hơn bỏ các con số này nhưng vẫn từ chối schema quá phức tạp. Cách sửa: tham số có giá trị mặc định thì chuyển thành bắt buộc, và chỉ bật `strict` cho tool quan trọng.

**Ba bẫy khi thiết kế schema:**
- **Trường bắt buộc mà dữ liệu có thể thiếu** → model bịa. Cho phép `null`, giữ `required`, và dặn trả `null` khi không thấy.
- **Không có chỗ để nói "không tìm thấy"** → thêm trường trạng thái, ví dụ `"answered"` và `"not_found"`.
- **Cần trích dẫn nguồn:** citations và `output_config.format` không đi cùng nhau, API trả 400. Cần JSON thì đặt đoạn trích vào một trường trong schema. Cần citations thật thì xem mục "Vừa cần trích dẫn, vừa cần từng trường" bên dưới.

**Bốn chi tiết khi đọc kết quả:**
- **Đọc theo tên trường, không theo vị trí.** Trường không bắt buộc có thể vắng mặt, và từ Claude 5.6 còn có thể nằm ở chỗ bất kỳ. Ghi CSV theo thứ tự nhận được là lệch cột.
- **So `enum` không phân biệt hoa thường.** Claude 5.5 trở về trước có thể trả `needs Review` thay cho `needs review` mà không báo lỗi, kể cả với tool `strict`.
- **Trường không bắt buộc có thể bị bỏ qua** dù dữ liệu có. An toàn nhất là để mọi trường bắt buộc và cho phép `null`.
- **Mỗi request một schema khác nhau thì chậm.** Schema mới phải biên dịch trước khi Claude chạy, và gửi quá nhiều schema khác nhau có thể bị 429. Dùng một schema cố định, trường thiếu để `null`.

Nguồn: [Schema rules](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules) · [Claude 5.5 trở về trước](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/earlier-models)

Schema đúng không có nghĩa là nội dung đúng. Mã đơn hàng vẫn phải đối chiếu với hệ thống thật.

**Mỗi báo cáo phải đủ năm mục cố định?** Đừng dùng mảng `sections`, vì schema không ép được số phần tử. Khai báo năm trường bắt buộc: `tom_tat`, `nguyen_nhan`, `anh_huong`... Thiếu mục nào là sai schema ngay.

### Vừa cần trích dẫn, vừa cần từng trường
Trích ba trường từ hợp đồng, và kiểm toán phải thấy đoạn gốc của mỗi giá trị. Lỗi 400 nằm ở việc **bật hai tính năng cùng lúc**, nên đổi PDF sang văn bản thuần hay sang `search_result` vẫn 400.

| Thứ bắt buộc phải có | Giữ | Bỏ |
|---|---|---|
| JSON chắc chắn đúng hình dạng | `output_config.format`, thêm trường chứa đoạn trích | Citations. Code tự kiểm tra đoạn trích có thật trong tài liệu |
| Trích dẫn do API gắn vào từng giá trị | Citations | `output_config.format`. Xin **mỗi trường một dòng** `tên: giá trị`, rồi code tách dòng |

Đừng bỏ schema rồi dặn "chỉ trả về một object JSON": làm vậy citations có thể rất ít hoặc không có. Tách dòng xong vẫn phải kiểm tra mỗi trường có giá trị **và** có ít nhất một citation, vì API không đảm bảo cả hai.

Nguồn: [Citations, mục "Get structured data with citations"](https://platform.claude.com/docs/en/build-with-claude/citations#get-structured-data-with-citations)

### Web search: chỉ cho đọc các trang được phép
Trợ lý tra cứu quy định chỉ được dùng trang của cơ quan quản lý, nhưng câu trả lời lại dẫn blog và báo. Giới hạn ngay ở tool, đừng dặn trong prompt:

```python
tools=[{
    "type": "web_search_20260318", "name": "web_search",
    "allowed_domains": ["sbv.gov.vn", "ssc.gov.vn"],     # chỉ kết quả từ các trang này
}]
```

Trang ngoài danh sách không xuất hiện trong kết quả, nên cũng không thể bị trích dẫn. Citations của web search **luôn bật**, còn của web fetch thì **mặc định tắt**.

| Quy tắc | Ví dụ |
|---|---|
| Không ghi `https://` | `example.com` |
| Tự gồm tên miền con. Ghi tên miền con thì chỉ lấy đúng nó | `example.com` gồm cả `docs.example.com` |
| Dùng `allowed_domains` **hoặc** `blocked_domains` | Có cả hai là 400 |
| `*` chỉ được nằm ở phần đường dẫn | `example.com/*` được, `*.example.com` là 400 |
| Đường dẫn chỉ dùng được với web search | Với web fetch, mục có đường dẫn **không bao giờ khớp**: chỉ ghi tên miền |
| Phải nằm trong danh sách mà tổ chức cho phép ở Console | Ngoài danh sách đó là lỗi |

**Cần "chỉ các nguồn này" thì dùng `allowed_domains`.** `blocked_domains` chỉ chặn được những trang bạn đã nghĩ tới.

Nguồn: [Server tools, mục "Domain filtering"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/server-tools#domain-filtering) · [Web search tool, mục "Citations"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool#citations) · [Web fetch tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool)

### Web fetch: URL phải có sẵn trong hội thoại
Tool `web_fetch` chỉ mở URL đã xuất hiện trong **user message**, kết quả client tool, hoặc kết quả tìm kiếm trước đó. URL chỉ nằm trong **system prompt** hoặc do model tự viết ra thì bị từ chối, thử lại cũng vô ích.

- Trang quá dài: đặt `max_content_tokens`.
- `web_fetch` chạy ở máy chủ của Anthropic nên **không vào được mạng nội bộ**. Trang wiki sau VPN thì viết client tool để backend của bạn tải.
- Hai mã lỗi dễ lẫn: `url_not_in_prior_context` là URL chưa có trong hội thoại, sửa bằng cách đưa nó vào user message. `url_not_allowed` là URL bị **chặn** bởi bộ lọc tên miền, địa chỉ nội bộ hoặc `robots.txt`. Đề luyện dùng `url_not_allowed` cho cả trường hợp đầu. Nguồn: [Web fetch tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool).

### Gửi nhiều ảnh
Phần này lab chưa có. Mỗi ảnh là **một khối `image` riêng** trong cùng một user message, đặt **trước** câu hỏi và có nhãn chữ xen giữa để nhắc tới được:

```python
content = [
    {"type": "text", "text": "Ảnh 1 (phía trước):"},
    {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": front}},
    {"type": "text", "text": "Ảnh 2 (bên hông):"},
    {"type": "image", "source": {"type": "url", "url": "https://.../side.jpg"}},
    {"type": "text", "text": "Ảnh 3 (cận cảnh):"},
    {"type": "image", "source": {"type": "file", "file_id": closeup_file_id}},
    {"type": "text", "text": "So sánh mức hư hại giữa các ảnh, nêu rõ ảnh số mấy."},
]
```

- Nguồn ảnh: `base64`, `url` hoặc `file` (Files API). Định dạng: JPEG, PNG, GIF, WebP.
- Muốn **so sánh** thì các ảnh phải nằm trong **cùng một request**. Ba request riêng thì không lần nào model thấy cả ba.
- Dán chuỗi base64 vào khối `text` là sai: model thấy chữ vô nghĩa, không thấy ảnh.
- **Toạ độ lệch chỗ?** Ảnh lớn bị thu nhỏ trước khi model xem, và toạ độ trả về tính theo **ảnh đã thu nhỏ**. Tự thu nhỏ ảnh trước khi gửi, hoặc nhân toạ độ với (chiều rộng gốc ÷ chiều rộng sau khi thu nhỏ). Dặn "hãy chính xác hơn" không giúp gì.
- **Chữ nhỏ trong ảnh lớn bị đọc sai:** cắt vùng cần đọc thành ảnh riêng, gắn nhãn, gửi kèm ảnh toàn cảnh.

### Gửi PDF

| Tình huống | Cách làm |
|---|---|
| Hỏi về một PDF | Khối `document` đặt **trước** câu hỏi |
| So sánh nhiều PDF | Mỗi file một khối `document` có `title` riêng, cùng một request. Đừng ghép thành một file |
| Cần chỉ ra trang nguồn | Bật `citations`. Câu trả lời kèm số trang |
| Nhắc tới một trang | Dùng số trang mà **trình xem PDF** hiện, không phải số in ở chân trang |
| Quá dài | Tối đa **600 trang** mỗi request (100 trang nếu cửa sổ dưới 1 triệu token). Chia theo chương, rồi gộp kết quả |

PDF nhiều biểu đồ có thể đầy context **trước khi** chạm 600 trang, vì mỗi trang được xử lý cả chữ lẫn ảnh. Files API không nâng giới hạn này.

---

## B. Ranh giới ứng dụng

**Ranh giới tin cậy (trust boundary)** là đường mà dữ liệu đi qua thì mức tin cậy thay đổi. Có hai ranh giới: trình duyệt → backend, và backend → Claude.

| Khái niệm | Định nghĩa | Quy tắc |
|---|---|---|
| **Projection** | Chọn ra đúng các trường cần, phía server | Dùng allowlist, không dùng danh sách cấm |
| **PII** | Dữ liệu nhận diện cá nhân | Không cần thì không gửi |
| **Untrusted content** | Chữ không do bạn viết | Đặt ở user content, trong delimiter, coi là dữ liệu |
| **Server-side state** | Lịch sử chat lưu ở backend | Client chỉ gửi tin mới kèm session id |
| **Nullable** | Trường được phép là `null` | "Không có" phải biểu diễn được, nếu không model sẽ bịa |

Viết nullable bằng JSON Schema chuẩn: `{"type": ["string", "null"]}`. Từ khoá `nullable: true` là của OpenAPI, model mới sẽ trả 400.

Lưu ý phân biệt: *required* và *nullable* là hai chuyện. Trường **bắt buộc có mặt nhưng được phép null** là thiết kế tốt, vì model phải nói rõ "không có".

### Thứ gì đặt ở đâu trong request

| Thứ | Đặt ở | Sai lầm hay gặp |
|---|---|---|
| Chính sách, giọng văn, ngôn ngữ trả lời | `system` | Để chính sách trong kết quả tool: model coi đó là dữ liệu không đáng tin và có thể bỏ qua |
| Khi nào dùng tool, tham số nghĩa là gì | Mô tả tool | Dồn hết vào `system` |
| Ai được xem gì, hạn mức, chống trùng | **Code của bạn** | Dặn trong prompt |
| Gói cước, tên thành phố của khách | Chữ trong prompt | Để trong `metadata`: model **không nhìn thấy** trường này |
| Email, đánh giá, trang web | Tốt nhất là `tool_result` ([mảng 7](07_security_safety.md#đặt-nội-dung-lạ-vào-tool_result)). Không có tool thì user content, có thẻ bao | Nối vào `system`, kể cả khi đã bọc thẻ XML |

Người dùng chọn tiếng Nhật trong app thì ghi thẳng vào `system`: "Luôn trả lời bằng tiếng Nhật". Để model tự đoán theo tin nhắn thì tin có lẫn tiếng Anh sẽ làm nó đổi giọng.

### Dữ liệu của ai thì người đó thấy

- **Lịch sử chat:** lưu theo từng người dùng. Trước khi nạp, kiểm tra cuộc hội thoại đó **thuộc về** người đang đăng nhập. Mã hội thoại khó đoán chưa phải là kiểm tra quyền.
- **Tra cứu:** backend lấy mã khách từ phiên đăng nhập rồi mới truy vấn. Đừng để model điền mã khách, và đừng nạp dữ liệu nhiều khách rồi dặn "chỉ nói về khách này".
- **Memory tool** (`memory_20250818`) là client tool: Claude chỉ xin đọc và ghi đường dẫn `/memories/...`. Hàm xử lý của bạn đổi nó thành thư mục riêng của từng người, và từ chối đường dẫn thoát ra ngoài như `/memories/../`.

### Việc cần người bấm duyệt

**Đặt hàng, trả tiền:** Claude soạn bản nháp, app hiện nút Xác nhận, và **backend** đặt hàng khi khách bấm. Hỏi "bạn chắc chứ?" trong chat rồi để model tự hiểu câu trả lời là chưa đủ.

**Người duyệt ngày mai mới xem:** mỗi `tool_use` vẫn cần một `tool_result` ở message ngay sau. Trả luôn trạng thái chờ, để hội thoại đi tiếp:

```python
{"type": "tool_result", "tool_use_id": goi.id,
 "content": "CHƯA chạy. Yêu cầu YC-88 đang chờ quản lý duyệt. Đừng nói là đã xong."}
```

### Từ claude.ai sang API

Một project trên claude.ai chạy tốt, gọi API thì kém hẳn: chỉ dẫn của project, file đính kèm và tool **không đi theo**. App phải tự gửi `system`, tài liệu và `tools`. Cũng đừng lấy `CLAUDE.md` làm system prompt cho bot chăm sóc khách: file đó viết cho lập trình viên, đầy lệnh build và quy ước code.

---

## C. Cấu hình và tích hợp SDLC

### Định nghĩa gốc
- **SDLC**: vòng đời phát triển phần mềm: viết → review → kiểm thử → phát hành → vận hành.
- **CI**: máy tự động chạy kiểm tra mỗi khi có thay đổi.
- **Gate (cổng)**: điều kiện phải đạt mới được đi tiếp.
- **Artifact có phiên bản**: thứ được lưu với số phiên bản rõ ràng, truy lại được.
- **Pin**: ghi cứng một phiên bản cụ thể.
- **Alias trôi**: tên tự trỏ sang bản mới nhất, hành vi đổi mà bạn không làm gì.
- **Regression**: thứ trước đây đúng nay sai sau một thay đổi.

### Vòng đời một ứng dụng AI

| Giai đoạn | Việc chính | Ra được gì |
|---|---|---|
| **Yêu cầu** | Biến mong muốn mơ hồ thành con số | Tiêu chí nghiệm thu |
| **Thiết kế** | Chọn kiến trúc, model, ranh giới dữ liệu | Sơ đồ, danh sách rủi ro |
| **Xây dựng** | Prompt, tool, code, bộ eval | Bản đạt ngưỡng eval |
| **Vận hành** | Theo dõi, sửa, nâng model | Số đo hằng ngày |
| **Ngừng** | Thu hồi quyền, xoá hoặc lưu dữ liệu | Không còn gì chạy ngầm |

**Ba loại yêu cầu, đừng lẫn:**

| Loại | Ví dụ |
|---|---|
| Nghiệp vụ: vì sao làm | Giảm 30% thời gian xử lý khiếu nại |
| Chức năng: hệ thống làm gì | Phân loại đơn, soạn thư trả lời |
| Hạ tầng: chạy trong điều kiện nào | Chữ đầu tiên dưới 1,5 giây ở p95, chịu 200 người cùng lúc |

"Phải nhanh" chưa dùng được. Hỏi ra ba số: thời gian tới **chữ đầu**, thời gian xong ở **p95**, và **tải lúc cao điểm**. Với lĩnh vực nhạy cảm như luật hay y tế, hỏi sớm: câu trả lời có cần **dẫn nguồn** không, và **ai chịu trách nhiệm** khi nó sai? Hai câu đó đổi cả thiết kế.

### Phát hành và theo dõi prompt

- **Bản mẫu chưa có tài liệu:** trước khi viết lại, chạy nó trên một bộ ca mẫu để có **baseline**. Không có mốc này thì không biết bản mới tốt hơn hay kém hơn.
- **Đổi định dạng output:** liệt kê mọi nơi đang đọc output đó (code parse, dashboard, đội khác) và kiểm tra từng nơi **trước** khi phát hành.
- **Phiên bản prompt là bất biến.** Sửa thì tạo bản mới. Một con trỏ "đang phát hành" trỏ tới một bản, nên quay lui chỉ là đổi con trỏ. Bản đã qua staging là đúng bản lên production, không gõ lại.

| Kiểu phát hành | Người dùng thấy bản mới? | Chọn khi |
|---|---|---|
| **Shadow** | Không. Chạy song song, chỉ ghi lại | Chưa dám cho khách thấy kết quả |
| **Canary** | 2% người dùng, có **ngưỡng tự quay lui** định trước | Cần số liệu thật với rủi ro nhỏ |
| **Đổi hết một lần** | Tất cả | Gần như không bao giờ là đáp án đúng |

**Sau khi phát hành:** mỗi ngày lấy ngẫu nhiên một mẫu hội thoại thật, chấm theo cùng rubric và so với baseline. HTTP 200 và độ trễ đẹp không cho biết câu trả lời đúng hay sai.

**Khi ngừng một ứng dụng:** chuyển người dùng sang nơi mới, lưu những gì luật bắt giữ, liệt kê và xoá file trên Files API, rồi thu hồi API key. Tắt giao diện thôi thì key và file vẫn còn đó.

### Năm nguyên tắc
1. **Pin phiên bản model.** Chỉ đổi sau khi regression eval đạt.
2. **Prompt là code.** Nằm trong git, có phiên bản, qua review.
3. **Ghi log mỗi request**: phiên bản prompt, model, `stop_reason`, usage, request id. Thiếu chúng thì không trả lời được "hôm qua đổi gì mà hỏng?".
4. **CI chạy eval** khi prompt, model hoặc tool đổi; không đạt ngưỡng thì chặn merge.
5. **Cùng một cấu hình đi qua mọi môi trường.** Chỉ secret và endpoint khác nhau, lấy từ biến môi trường hoặc secret manager.

```python
PROMPT_VERSION = "refund-reply@7"
MODEL = "claude-opus-5-5"          # pin, không dùng "mới nhất"

log.info("llm_call", extra={
    "prompt_version": PROMPT_VERSION, "model": r.model, "stop_reason": r.stop_reason,
    "input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens,
})
```

### Cấu hình Claude Code cho cả đội
| Đặt gì | Ở đâu | Commit? |
|---|---|---|
| Deny rule, hook, plugin dùng chung | `.claude/settings.json` | Có |
| Ghi đè cá nhân | `.claude/settings.local.json` | Không |
| MCP server của dự án | `.mcp.json` | Có, secret để trong biến môi trường |
| Chính sách công ty | Managed settings | IT triển khai, không scope nào thấp hơn ghi đè được |

**Bẫy CI:** bản checkout mới chưa được *trust*. Với `claude -p`, **allow rule** trong `.claude/settings.json` bị bỏ qua, còn **deny rule và hook vẫn áp dụng**. Hãy truyền quyền qua `--allowedTools` hoặc managed settings.

**Triệu chứng "chạy trên máy tôi mà CI thì không":** thường do plugin hoặc MCP server chỉ khai báo ở scope user của một người.

---

## D. Khả năng chống chịu

### Định nghĩa gốc
- **Lỗi tạm thời (transient)**: thử lại y nguyên có thể thành công.
- **Lỗi vĩnh viễn**: thử lại y nguyên chắc chắn hỏng tiếp.
- **Exponential backoff**: mỗi lần chờ lâu gấp đôi: 1s, 2s, 4s...
- **Jitter**: cộng thêm ngẫu nhiên để hàng nghìn client không cùng thử lại một lúc.
- **`retry-after`**: header máy chủ gửi kèm, cho biết phải chờ bao lâu. Có nó thì theo nó.
- **Idempotent**: làm hai lần cũng như một lần. Retry một tool gửi tiền mà không idempotent là gửi hai lần.

### Bảng lỗi
| Mã | `error.type` | Retry? | Làm gì |
|---|---|---|---|
| 400 | `invalid_request_error` | **Không** | Sửa request |
| 401 | `authentication_error` | **Không** | Kiểm tra credential |
| 403 | `permission_error` | **Không** | Kiểm tra quyền workspace, tổ chức |
| 404 | `not_found_error` | **Không** | Sai model ID hoặc đường dẫn |
| 413 | `request_too_large` | **Không** | Chia nhỏ, nén ảnh |
| 429 | `rate_limit_error` | Có, trừ khi hết trần chi tiêu tháng | Theo `retry-after` |
| 500 | `api_error` | Có | Backoff + jitter |
| 504 | `timeout_error` | Có | Backoff; output dài thì chuyển sang streaming |
| 529 | `overloaded_error` | Có | Backoff + jitter |

- Prompt vượt **context window** là lỗi **400**, còn 413 là **thân request quá nặng**. Hai chuyện khác nhau.
- Rẽ nhánh theo status hoặc `error.type`, không so khớp chuỗi thông báo.

### Bẫy nhân số lần thử
SDK mặc định đã retry **2 lần**, tức tối đa **3 lần thử** mỗi lệnh. Bọc thêm vòng lặp 5 lần bên ngoài thành 5 × 3 = **15 lần**. Chọn một nơi: dùng `max_retries` của SDK, hoặc đặt `max_retries=0` rồi tự làm.

### Streaming: 200 chưa phải là thành công
- HTTP 200 chỉ nói luồng đã **mở**. Giữa chừng vẫn có thể có `event: error`, ví dụ `overloaded_error`. SDK **không tự retry** lỗi này, code của bạn phải làm.
- Chỉ lưu câu trả lời là hoàn chỉnh khi đã thấy `message_stop`.
- Vẫn phải xem `stop_reason`: nếu là `max_tokens` thì JSON có thể dở dang dù khối đã đóng.

Chi tiết từng event ở phần A, mục "Đọc luồng streaming".

### Lần sinh dài
Một lệnh gọi blocking kéo dài nhiều phút dễ bị timeout ở proxy hoặc client. Có người chờ thì **streaming**, không ai chờ thì **batch**.

Báo cáo mất nhiều phút mà người dùng không cần giữ trang mở: endpoint trả **202 kèm mã công việc** ngay, một worker nền gọi Claude bằng streaming, client hỏi trạng thái qua endpoint khác. Retry khi client timeout chỉ làm chạy lại từ đầu, tốn tiền thêm.

### Rate limit và trần chi tiêu

Có ba giới hạn, tính cho **cả tổ chức** và riêng từng nhóm model: số request mỗi phút (RPM), token vào mỗi phút (ITPM), token ra mỗi phút (OTPM).

- **Tạo thêm API key không thêm hạn mức.**
- Token **đọc từ cache không tính** vào ITPM. Cache tốt là cách tăng thông lượng mà không cần xin thêm.
- OTPM tính số token **thật sự sinh ra**, nên hạ `max_tokens` không giúp gì.
- Header `anthropic-ratelimit-*` cho biết còn bao nhiêu. Đọc nó để giảm tốc trước khi bị chặn.

Cùng là 429 nhưng có ba bệnh khác nhau:

| Dấu hiệu | Bệnh | Sửa |
|---|---|---|
| Có `retry-after` | Hết hạn mức phút này | Chờ đúng thời gian đó, có jitter |
| Chưa chạm hạn mức mà vẫn 429, `error_code` là `ramp_limit_exceeded` | **Ramp limit**: tăng tải quá nhanh | Chờ theo `retry-after`, giữ mức đang chạy được, rồi mỗi phút tăng một nấc. Batch không bị giới hạn này |
| Không có `retry-after`, `error_code` là `enforced_spend_limit_reached` | Hết **trần chi tiêu tháng** | **Ngừng retry**, tạm dừng hàng đợi, báo người phụ trách |

Trần do **chính bạn đặt** trong Console thì trả **400**, không phải 429. Thông báo bắt đầu bằng "You have reached your specified API usage limits". Cách xử lý như nhau: dừng và báo người.

Hàng nghìn việc cùng lúc thì giới hạn số request đang bay:

```python
cong = asyncio.Semaphore(20)                 # tối đa 20 request cùng lúc

async def xu_ly(viec):
    async with cong:
        return await client.messages.create(model=MODEL, max_tokens=1000, messages=viec)

ket_qua = await asyncio.gather(*(xu_ly(v) for v in cac_viec))
```

**Ghi log để hỏi hỗ trợ được:** `response._request_id`, model, phiên bản prompt. Khi lỗi, mã nằm ở `loi.request_id`. SDK cũng **từ chối gửi** request không streaming mà nó ước tính chạy quá 10 phút: chuyển sang streaming.

Tám dịch vụ mỗi nơi một hàm gọi Claude thì retry, log và timeout sẽ mỗi nơi một kiểu. Gom vào **một module dùng chung** bọc quanh SDK.

### Files API
Tải file lên một lần, dùng lại bằng `file_id`. Cách này giảm dung lượng gửi đi, **không giảm token**: nội dung file vẫn tính là input ở mỗi request.

| Loại file | Khối dùng |
|---|---|
| PDF, văn bản thuần | `document` |
| JPEG, PNG, GIF, WebP | `image` |
| Dataset để code execution phân tích | `container_upload` |
| `.docx`, `.xlsx` | **Chuyển đổi trước** (sang text hoặc PDF) |
| `.csv`, `.md` | Gửi như text, hoặc tải lên với kiểu `text/plain` |

`file_id` dùng chung trong cả workspace, nên **không bao giờ nhận `file_id` từ người dùng cuối**.

| Tình huống | Vì sao, làm gì |
|---|---|
| `file_id` báo 404 dù vừa tải lên | API key thuộc **workspace khác** |
| Tải xuống file mình đã tải lên: 400 | Chỉ tải được file do Claude **tạo ra** (code execution, skill). Bản gốc thì giữ ở kho của mình |
| File cũ đầy dần | File sống tới khi bạn xoá. Đặt `expires_in_seconds` (1 giờ tới 90 ngày) lúc tải lên |
| 413 vì base64 quá nặng | Tải lên Files API rồi gửi `file_id` |

Hết hạn rồi thì nội dung không đọc được nữa, nhưng tên file và metadata còn hiện tới 30 ngày. Cần xoá sớm hơn thì gọi lệnh xoá, đừng chờ hết hạn.

### Dữ liệu ở nước nào, chạy trên nền nào

**Bắt buộc xử lý tại Mỹ:** đặt `inference_geo: "us"` ở request, và giới hạn `allowed_inference_geos` của workspace còn `us` để request đặt sai bị trả 400. Chỉ đặt giá trị **mặc định** cho workspace thì request vẫn ghi đè được. Cần model từ 4.6, giá cao hơn 10%. Bằng chứng cho kiểm toán là `response.usage.inference_geo` lưu trong log của từng request. Dặn trong prompt không có tác dụng gì.

**Chuyển sang Amazon Bedrock:** phần Messages gần như giữ nguyên, nhưng phải đổi client (`AnthropicBedrockMantle`), cách xác thực (AWS) và model ID (`anthropic.claude-...`). Kiểm tra cả **model** có ở đó chưa: bảng model của client này có Opus 5.5 nhưng chưa có Opus 5.6. Một số tính năng **không có** ở đó:

| Không có trên Bedrock | Thay bằng |
|---|---|
| Files API, ảnh và tài liệu theo URL | Gửi base64 |
| Message Batches | Hàng đợi của bạn |
| Web search, web fetch, code execution | Client tool |
| MCP connector | Tự chạy MCP client |
| Agent Skills | Đưa chỉ dẫn vào prompt, tự chạy script |
| Models API | Tự ghi thông số model trong cấu hình |

Trình tự: liệt kê tính năng đang dùng → đối chiếu [bảng hỗ trợ](https://platform.claude.com/docs/en/build-with-claude/claude-in-amazon-bedrock#feature-support) → làm phần thay thế → chạy lại eval → mới chuyển.

> **Khác biệt với đề luyện:** có câu xếp structured outputs vào nhóm Bedrock không có. Tài liệu hiện tại ghi là có.

**Không ghi cứng thông số model.** Models API (`client.models.retrieve(id)`) trả về cửa sổ context, `max_tokens` tối đa và các khả năng. Dùng nó khi app chạy trên Claude API và cho chọn nhiều model.

## Tự kiểm tra
1. Ứng dụng gặp 400 và retry 5 lần có backoff. Sai ở đâu?
2. Vì sao backoff không có jitter vẫn có thể làm sập hệ thống?
3. CI báo Claude không được phép chạy `npm test`, dù `.claude/settings.json` đã có allow rule. Vì sao?
4. Khi streaming, thẻ xác nhận đặt lịch luôn trống ngày giờ. Code đọc `input` ở `content_block_start`. Bật `strict` có sửa được không?
5. Trace không có `message_stop`, và danh sách hàng dừng giữa chừng. Tăng `max_tokens` có đúng không?
6. Schema có `"age": {"type": "integer", "minimum": 18}` và mọi request đều 400. Sửa thế nào mà vẫn đảm bảo đủ 18 tuổi?
7. Phòng khám ép `tool_choice` để luôn có bản ghi, nhưng chủ thú cưng nhận tin nhắn trống. Vì sao?

<details><summary>Đáp án</summary>

1. 400 là lỗi vĩnh viễn, request y nguyên sẽ hỏng cả 5 lần. Sửa request.
2. Mọi client hỏng cùng lúc sẽ cùng chờ 1s, 2s, 4s rồi cùng đổ vào đúng thời điểm đó. Jitter trải chúng ra.
3. Workspace mới chưa được trust nên allow rule của project bị bỏ qua. Truyền `--allowedTools "Bash(npm test)"`.
4. Không. Ở event đó `input` luôn rỗng. Gom `partial_json` rồi parse sau `content_block_stop`.
5. Không. Kết nối đứt chứ không phải chạm trần. Đánh dấu chưa đủ và gửi lại.
6. Bỏ `minimum` khỏi schema, kiểm tra tuổi trong code sau khi parse.
7. Ép tool thì response chỉ có `tool_use`, không có chữ. Để `auto` và dặn viết lời nhắn trước khi gọi tool.
</details>

Luyện: [Đề ôn mảng 2](de_mang_2.md) (60 câu có ví dụ code), và 8 câu trong [luyen_tap.md](luyen_tap.md). Tiếp theo: [Mảng 3: Claude Code](03_claude_code.md)
