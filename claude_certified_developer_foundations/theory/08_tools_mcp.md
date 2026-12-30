# Mảng 8: Tools and MCP

> Thiết kế tool để model gọi đúng, xây MCP server với transport phù hợp, và chọn đúng cơ chế capability.

Thực hành: [lab bám đề 8.1–8.4](../lab_de_thi/huong_dan/mang_8.md), [lab_offline bài 9](../lab_offline/README.md), [lab vòng lặp tool](../lab_messages_api/02_tool_use_loop.md)

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Tool definition** | `name` + `description` + `input_schema`. Đây là **tất cả** những gì model biết về tool |
| **`input_schema`** | JSON Schema mô tả tham số |
| **`strict: true`** | API ràng buộc tham số khớp schema |
| **`is_error`** | Cờ trên `tool_result` báo tool thất bại |
| **MCP** (Model Context Protocol) | Giao thức mở để ứng dụng AI nối với hệ thống ngoài theo một chuẩn chung |
| **Host / client / server** | Ứng dụng AI / phần kết nối bên trong nó / chương trình cung cấp khả năng |
| **Transport** | Cách vận chuyển thông điệp: stdio hoặc Streamable HTTP |
| **JSON-RPC** | Định dạng thông điệp: `method`, `params`, `id` → `result` hoặc `error` |
| **OAuth** | Chuẩn uỷ quyền: người dùng cấp quyền có phạm vi mà không đưa mật khẩu |

**MCP giải quyết điều gì?** N ứng dụng nối với M hệ thống cần viết N × M tích hợp. Có chuẩn chung thì còn N + M. Giống cổng USB: mỗi thiết bị làm một lần, cắm vào máy nào cũng được.

## 2. Thiết kế tool

Model chọn tool **chỉ** dựa vào tên, mô tả và schema. Gọi sai tool thì sửa mô tả trước tiên.

```python
{
    "name": "get_order_status",
    "description": (
        "Lấy trạng thái giao hàng hiện tại của MỘT đơn hàng. "
        "Dùng khi khách hỏi đơn của họ đang ở đâu và đã có mã đơn. "
        "KHÔNG dùng để tìm đơn theo tên hoặc số điện thoại: dùng search_orders. "
        "Trả về trạng thái, đơn vị vận chuyển, ngày dự kiến."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "order_id": {"type": "string",
                         "description": "Mã đơn, dạng 'DH-' và 6 chữ số, ví dụ 'DH-004213'"},
        },
        "required": ["order_id"],
        "additionalProperties": False,
    },
}
```

**Danh sách kiểm tra mô tả:** làm gì, khi nào dùng, **khi nào không dùng**, ý nghĩa và định dạng tham số có ví dụ, trả về gì.

| Vấn đề | Cách sửa |
|---|---|
| Hai tool na ná nhau (`search`, `find_orders`) | Gộp lại hoặc ghi rõ ranh giới |
| 60 tool cùng lúc | Chỉ nạp tool cho tác vụ, hoặc dùng tool search |
| Nhiều tool nhỏ trên cùng một đối tượng (`tao_ve`, `sua_ve`, `huy_ve`...) | Gộp thành một tool `ve` có tham số `action` kiểu `enum` |
| Tham số tự do cho giá trị hữu hạn | Dùng `enum` |

### Tool chạy ở đâu: ba nhóm

Trước khi chọn tool, hãy hỏi **ai chạy nó**. Nơi chạy quyết định nó với tới được gì.

| Nhóm | Ai viết schema | Ai chạy | Ví dụ | Với tới hệ thống nội bộ? |
|---|---|---|---|---|
| **Tool tự định nghĩa** | Bạn | **Code của bạn** | `get_order_status` | Có |
| **Tool có schema của Anthropic** | Anthropic | **Code của bạn** | `bash`, `text_editor`, `memory` | Có |
| **Server tool** | Anthropic | **Anthropic** | `web_search`, `web_fetch`, `code_execution`, tool search | **Không** |

Với hai nhóm đầu, response có block `tool_use`, bạn chạy rồi gửi lại `tool_result`. Với server tool, bạn chỉ khai báo và đọc kết quả.

**Cần sửa file trong repo trên máy bạn?** Dùng `text_editor`, đừng tự chế tool `apply_patch`. Claude đã được huấn luyện với đúng schema này nên gọi chắc tay hơn và tự gỡ lỗi tốt hơn. Bạn vẫn phải viết phần thực thi.

```python
tools = [
    {"type": "text_editor_20250728", "name": "str_replace_based_edit_tool"},
    {"type": "bash_20250124", "name": "bash"},
]
# Claude gửi tool_use → code của bạn sửa file, chạy lệnh → gửi lại tool_result
```

**Cần tính toán, vẽ biểu đồ từ file CSV?** Dùng `code_execution`: Anthropic chạy trong một sandbox. Đưa file vào bằng Files API và block `container_upload`.

| Hay chọn nhầm | Vì sao sai |
|---|---|
| `code_execution` để truy vấn database nội bộ | Sandbox **không có internet**, cũng không cài thêm thư viện được |
| `code_execution` để sửa repo trên máy bạn | Nó chỉ thấy file nằm trong container của nó |
| `web_fetch` để đọc wiki nội bộ | Chạy từ phía Anthropic, địa chỉ riêng tư bị chặn (`url_not_allowed`) |
| `bash` khi người lạ viết được nội dung mà agent đọc | Tool quá rộng. Danh sách lệnh cấm luôn sót. Thay bằng vài tool hẹp, như `doc_file_dinh_kem` |

Nguồn: [How tool use works, mục "Where tools run"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works#where-tools-run) · [Code execution, mục "Networking and security"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/code-execution-tool#networking-and-security) · [Text editor](https://platform.claude.com/docs/en/agents-and-tools/tool-use/text-editor-tool) · [Bash](https://platform.claude.com/docs/en/agents-and-tools/tool-use/bash-tool)

### Đừng cắt mô tả để tiết kiệm token
Agent kho có `kiem_ton_kho` và `tao_don_nhap`. Tên nghe đã rõ, nhưng agent từng **đặt hàng khi chỉ được hỏi tồn kho**. Mô tả dài bốn câu là đúng mức: tài liệu khuyên **ít nhất 3–4 câu** cho mỗi tool, và coi mô tả là yếu tố quan trọng nhất để dùng tool đúng.

Mỗi phần của định nghĩa trả lời một câu hỏi khác nhau, không thay cho nhau được:

| Phần | Trả lời | Không trả lời |
|---|---|---|
| Tên | Tool nói về cái gì | Điều kiện, ranh giới với tool gần giống |
| **Mô tả** | Khi nào dùng, khi nào không, giới hạn | – |
| `input_schema` | Tham số kiểu gì, bắt buộc hay không | Có nên gọi tool này không |
| `input_examples` | Tham số phức tạp trông ra sao | Có nên gọi tool này không |

Ghi mô tả vào sổ tay nội bộ thì vô ích với Claude: nó chỉ đọc những gì có trong request.

Muốn giảm tiền thì cache phần `tools`, hoặc chỉ nạp tool cần dùng. Còn việc đặt hàng nhầm gây hậu quả lớn thì thêm bước người duyệt, vì mô tả chỉ làm model chọn đúng **thường xuyên hơn**.

Nguồn: [Define tools, mục "Best practices for tool definitions"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools#best-practices-for-tool-definitions) và ["Providing tool use examples"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools#providing-tool-use-examples)

### Thêm ví dụ tham số bằng `input_examples`

Tool đặt lịch giao hàng có địa chỉ lồng nhau và ngày giờ viết theo kiểu riêng. Schema hợp lệ mà Claude vẫn điền sai định dạng. Cho nó xem vài input mẫu:

```python
{
    "name": "tao_lich_giao",
    "description": "Tạo lịch giao cho một đơn. ...",
    "input_schema": {...},
    "input_examples": [
        {"ma_don": "DH-004213", "khung_gio": "2027-01-05/SANG",
         "dia_chi": {"quan": "Q7", "duong": "12 Nguyễn Thị Thập"}},
        {"ma_don": "DH-004214", "khung_gio": "2027-01-05/CHIEU"},   # địa chỉ không bắt buộc
    ],
}
```

| Triệu chứng | Thứ cần thêm |
|---|---|
| Chọn **nhầm tool** | Mô tả rõ hơn |
| Đúng tool, tham số **sai kiểu hoặc thiếu trường** | `strict: true` |
| Đúng kiểu, nhưng **sai định dạng hay sai cách kết hợp** các trường | `input_examples` |
| Tham số hợp lệ nhưng **vượt quyền, vượt hạn mức** | Kiểm tra trong code của tool |

- Mỗi ví dụ phải **đúng** theo `input_schema`. Ví dụ sai thường bị trả 400, nên đừng đưa "ví dụ sai để tránh".
- Chỉ dùng cho client tool, **không** dùng cho server tool như web search.
- Mỗi ví dụ tốn khoảng 100–200 token ở mọi request.

Nguồn: [Define tools, mục "Providing tool use examples"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools#providing-tool-use-examples)

### Tham số: chọn kiểu đúng, và đừng hỏi thứ code đã biết

Tool chuyển tiền khai `so_tien` là chuỗi. Claude lúc gửi `"1.500.000đ"`, lúc gửi `"1.5 triệu"`. `strict` không giúp được, vì cả hai **đều là chuỗi hợp lệ**. Phải đổi kiểu:

```python
"so_tien": {"type": "integer", "description": "Số tiền, đơn vị ĐỒNG. Ví dụ 1500000"}
```

| Việc cần chặn | Đặt ở đâu |
|---|---|
| Phải là số nguyên, không phải chữ | Schema: `integer`, kèm `strict: true` |
| Đơn vị gì (đồng hay nghìn đồng) | Mô tả tham số |
| Phải lớn hơn 0, không quá tồn kho | **Code của tool**. `strict` không hỗ trợ `minimum`, `maximum` |
| Mức hoàn tối đa mà nhân viên được duyệt | **Code của tool**, không phải câu dặn trong mô tả |

**Thứ code tra được thì đừng để model điền.** Tool hoàn tiền chỉ cần `ma_don`. Số tiền hoàn lấy từ bản ghi đơn hàng, mã khách lấy từ phiên đăng nhập. Model không điền thì không điền sai được.

Nguồn: [Strict tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use) · [Handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls)

### Quá nhiều tool: gộp, đặt tiền tố, rồi mới tới tool search

Khả năng chọn đúng giảm khi có quá 30–50 tool. Làm theo thứ tự:

1. **Gộp.** Bảy mươi tool `tra_gia_ao`, `tra_gia_quan`… thật ra là một tool `tra_gia(loai_hang)`.
2. **Đặt tiền tố theo dịch vụ.** Hai hệ thống cùng có `search` thì đổi thành `jira_search` và `wiki_search`.
3. **Tool search.** Vẫn còn nhiều thì để Claude tự tìm tool khi cần:

```python
tools = [
    {"type": "tool_search_tool_regex_20251119", "name": "tool_search_tool_regex"},
    {"name": "wiki_search", "description": "...", "input_schema": {...}},      # hay dùng: nạp luôn
    {"name": "kho_kiem_ke", "description": "...", "input_schema": {...},
     "defer_loading": True},                                                  # ít dùng: tìm mới nạp
]
```

- Đáng dùng khi có từ 10 tool, hoặc định nghĩa tốn hơn 10.000 token. Giữ 3–5 tool hay dùng nhất ở dạng nạp sẵn.
- Phải còn **ít nhất một** tool không `defer_loading`, thường là chính tool tìm kiếm.
- Tool có `defer_loading` không được kèm `cache_control`: API trả 400.
- Claude tìm theo tên và mô tả, nên mô tả sơ sài thì tìm không ra.

**`defer_loading` không phải là khoá.** Claude vẫn tìm thấy và gọi được tool đó. Muốn cấm thì bỏ tool khỏi request, hoặc đặt `enabled: false` nếu tool tới từ MCP connector.

**Cache không giúp chọn đúng.** Nó làm định nghĩa tool rẻ hơn, nhưng model vẫn phải đọc đủ cả đống.

Nguồn: [Tool search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool) · [Define tools, mục "Best practices"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools#best-practices-for-tool-definitions)

### Để Claude gọi tool bằng code

Câu hỏi "cửa hàng nào lỗ trong quý?" cần gọi `lay_doanh_thu` cho 50 cửa hàng. Gọi kiểu thường thì có tới 50 kết quả chui vào context. **Programmatic tool calling** cho Claude viết một đoạn Python gọi tool trong vòng lặp, và chỉ kết quả cuối vào context:

```python
tools = [
    {"type": "code_execution_20260120", "name": "code_execution"},
    {"name": "lay_doanh_thu", "description": "... Trả về JSON: ma_ch, thu, chi",
     "input_schema": {...}, "allowed_callers": ["code_execution_20260120"]},
]
```

Tool vẫn do **code của bạn** chạy. Đoạn Python tạm dừng, API trả `tool_use`, bạn gửi kết quả kèm `container` ID cũ, rồi nó chạy tiếp.

| Hợp | Không hợp |
|---|---|
| Lặp trên nhiều mục | Chỉ vài lần gọi, kết quả ngắn |
| Kết quả lớn, chỉ cần lọc hoặc cộng dồn | Mỗi bước phải suy nghĩ trên kết quả bước trước |
| Ít cần người xen vào giữa | Tool cần người duyệt từng lần |

Giới hạn: không dùng chung với `strict: true`, không gọi được tool của **MCP connector**. `allowed_callers` chỉ là hướng dẫn, không phải hàng rào bảo mật.

Nguồn: [Programmatic tool calling](https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling)

### Claude có tool mà không chịu gọi

`tool_choice` mặc định là `auto`: Claude tự quyết. Hỏi tồn kho mà nó trả lời theo trí nhớ thì viết vào system prompt: *"Câu hỏi về tồn kho thì luôn tra `kiem_ton_kho` trước khi trả lời."* Đây là một trong ít ca mà **sửa prompt là đúng**.

Ép bằng `tool_choice` kiểu `any` hoặc `tool` thì chắc hơn, nhưng Opus và Sonnet từ 5.5, cùng Fable từ 5.1, trả **400** ([mảng 2](02_applications_integration.md#tool_choice)).

Nguồn: [Tool use overview, mục "When Claude uses tools"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview#when-claude-uses-tools) · [Define tools, mục "Alternatives to forced tool use"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools#alternatives-to-forced-tool-use)

### Định hình kết quả
Trả về **kết quả nhỏ nhất có thể hành động được**: đúng trường cần, có bộ lọc, có phân trang, nói rõ còn bao nhiêu.

```json
{"orders": [{"id": "DH-004213", "status": "đang giao"}], "shown": 20, "total": 312, "next_page": 2}
```

**Trả luôn mã mà bước sau cần.** Tool tìm khách chỉ trả "Nguyễn An, quận 3" thì model sẽ **tự bịa** mã khách cho tool tạo phiếu. Trả `{"ma_khach": "KH-5521", "ten": "Nguyễn An"}` là hết lỗi, không cần dặn "đừng bịa mã".

**Lọc ngay ở tool, đừng đổ hết rồi nhờ model chọn.** Tool xem lịch trả 200 dòng thô của bốn tuần, kèm mã phòng và mã nhân viên. Trả lời dài lê thê, và model lấy nhầm `slot_id` của dòng khác khi đặt lịch. Hai lỗi chung một gốc: **quá nhiều dòng**.

```python
# Tham số: ngay, buoi ("sang" | "chieu" | "toi")
{"slots": [{"slot_id": "S-8841", "gio": "09:00", "nguoi_kham": "Lan"},
           {"slot_id": "S-8847", "gio": "10:30", "nguoi_kham": "Minh"}], "con_nua": True}
```

| Cách sửa khác | Vì sao chưa đủ |
|---|---|
| Dặn "chỉ nêu ba giờ, chép đúng mã" | 200 dòng vẫn nằm trong context, vẫn dễ chép nhầm |
| `strict: true` ở tool đặt lịch | Chỉ ép **kiểu** của `slot_id`. Mã của dòng khác vẫn đúng kiểu |
| Chỉ trả số chỗ trống mỗi ngày | Ngắn, nhưng mất `slot_id` nên không đặt được |

Nguồn: [Define tools, mục "Best practices for tool definitions"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools#best-practices-for-tool-definitions) (chỉ trả thông tin cần cho bước sau) · [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents), mục "Optimizing tool responses for token efficiency"

### Tên dễ hiểu, và hai mức chi tiết

Tool trả `{"nguoi_phu_trach": "8f3a-11c9"}` thì Claude không biết đó là ai, và dễ chép sai. Hãy tra sẵn ra tên, và giữ lại mã nếu tool sau cần:

```json
{"ma_ve": "VE-120", "nguoi_phu_trach": {"ten": "Trần Lan", "ma": "8f3a-11c9"}}
```

Có lúc chỉ cần ngắn, có lúc cần đủ? Thêm tham số `response_format` là `enum`: `"concise"` trả tên và trạng thái, `"detailed"` trả thêm các mã. Claude tự chọn theo việc.

Nguồn: [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)

### Lỗi có thể hành động
```python
# SAI:  Traceback (most recent call last): File "/srv/app/db.py", line 88 ...
{"type": "tool_result", "tool_use_id": id, "is_error": True,
 "content": "Không có đơn DH-4213. Mã phải đủ 6 chữ số, ví dụ DH-004213. "
            "Nếu không chắc mã, dùng search_orders."}
```
Stack trace vừa vô ích cho model, vừa lộ chi tiết nội bộ.

### An toàn
- Tool chạm hệ thống riêng tư: chạy ở **phía bạn**.
- Tool không đảo ngược được: **người duyệt**.
- **Đối số do model sinh ra là input không tin cậy**: kiểm tra kiểu, phạm vi, và quyền của **người dùng hiện tại**. Schema đúng không có nghĩa là được phép.

## 3. MCP

### Một host, mỗi server một client
```
┌─ Claude Desktop (HOST) ─┐
│  client 1 ──────────────┼── stdio ──► server file (process riêng, cùng máy)
│  client 2 ──────────────┼── HTTP ───► server từ xa A
│  client 3 ──────────────┼── HTTP ───► server từ xa B
└─────────────────────────┘
```

Host tạo **một client cho mỗi server**, và mỗi client giữ kết nối riêng với server của nó. Ba server là ba client, dù server chạy local hay từ xa.

| Dễ nhầm | Thực tế |
|---|---|
| Server stdio chạy **bên trong** host nên không cần client | Nó là **process riêng** do host khởi động, vẫn cần client nói chuyện qua stdin và stdout |
| Một client dùng chung cho mọi server | Mỗi client chỉ nối với một server |
| Server là bên mở kết nối | Client mở kết nối, server trả lời |

Một server stdio thường phục vụ một client. Một server HTTP từ xa phục vụ được nhiều client, từ nhiều host.

Nguồn: [MCP Architecture, mục "Participants"](https://modelcontextprotocol.io/docs/learn/architecture#participants)

### Ba primitive: phân biệt bằng "ai điều khiển"
| Primitive | Ai kích hoạt | Là gì | Ví dụ |
|---|---|---|---|
| **Tools** | **Model** | Hành động | `create_ticket` |
| **Resources** | **Ứng dụng / người dùng** đính kèm | Dữ liệu đọc làm context, có URI | `file:///docs/policy.md` |
| **Prompts** | **Người dùng** chọn | Template có tham số | `/review-pr 123` |

### Resource: dữ liệu có địa chỉ

Mỗi resource có một URI. Có thể khai mẫu để điền tham số:

| Cách khai | Ví dụ | Dùng khi |
|---|---|---|
| Resource cố định | `policy://hoan-tien/2027` | Biết trước danh sách |
| **Resource template** | `policy://{ten}/{nam}` | Nhiều bản cùng kiểu |

**Đọc và ghi tách nhau.** Kho chính sách: *đọc* một phiên bản là resource, *tính điểm rủi ro* từ hồ sơ là tool, *tạo phiên bản mới* cũng là tool, và host hỏi người dùng trước khi chạy.

**Dữ liệu đổi trong lúc đang dùng?** Server có thể khai `subscribe`. Client đăng ký theo URI, và server gửi `notifications/resources/updated` khi nội dung đổi, khỏi phải hỏi đi hỏi lại. Danh sách resource thay đổi thì có thông báo riêng, `list_changed`.

Trong Claude Code, gõ `@server:giao_thuc://duong/dan` để đính kèm resource vào tin nhắn.

Nguồn: [Đặc tả MCP, Resources](https://modelcontextprotocol.io/specification/2026-07-28/server/resources) · [Claude Code, mục "Use MCP resources"](https://code.claude.com/docs/en/mcp#use-mcp-resources)

### Elicitation: server hỏi lại người dùng giữa chừng

Tool đặt phòng thiếu ngày trả phòng. Server không phải báo lỗi hay đoán: nó xin client **hiện câu hỏi cho người dùng**. Có hai kiểu:

| | **Form** | **URL** |
|---|---|---|
| Người dùng làm gì | Điền ngay trong client | Mở trang web của server |
| Dữ liệu có đi qua client không | **Có** | **Không** |
| Dùng cho | Ngày, số lượng, lựa chọn | Mật khẩu, API key, thanh toán, đăng nhập OAuth |

```json
{
  "mode": "form",
  "message": "Bạn trả phòng ngày nào?",
  "requestedSchema": {
    "type": "object",
    "properties": {"ngay_tra": {"type": "string", "format": "date"}},
    "required": ["ngay_tra"]
  }
}
```

- Đặc tả **cấm** dùng form để xin mật khẩu, API key, token hay thông tin thanh toán. Những thứ đó phải dùng URL.
- Form chỉ nhận object phẳng: chuỗi, số, đúng/sai, danh sách lựa chọn.
- Người dùng có ba cách trả lời: `accept`, `decline`, `cancel`. Server phải xử lý cả ba.
- Client phải khai là có hỗ trợ thì server mới được hỏi.

Nguồn: [Đặc tả MCP, Elicitation](https://modelcontextprotocol.io/specification/2026-07-28/client/elicitation)

### Claude tự chạy việc mà chỉ người mới nên bắt đầu
Server của hệ thống sự cố có tool `start_postmortem`. Kỹ sư chỉ hỏi thăm một sự cố, Claude đã tự tạo bản nháp postmortem. Gốc lỗi là **chọn sai primitive**: tool thì model được quyền tự gọi. Đổi nó thành **prompt** có tham số mã sự cố, và gỡ tool đi.

| Cách sửa | Kết quả |
|---|---|
| **MCP prompt**, tham số `incident_id` | Kỹ sư tự chọn lúc nào chạy và cho sự cố nào. Viết một lần ở server, mọi client hỗ trợ prompt đều dùng được |
| Giữ tool, dặn trong system prompt từng client | Model vẫn gọi được, và phải sửa ở mọi client |
| Skill trong `.claude/skills` | Chỉ Claude Code dùng được, app chat khác thì không. Mặc định Claude vẫn tự nạp skill |
| Resource theo mã sự cố | Chỉ để **đọc** làm context, không khởi động quy trình nào |

Trong Claude Code, prompt hiện ra khi gõ `/` và chạy bằng `/mcp__<server>__<prompt> <tham số>`, ví dụ `/mcp__incidents__start_postmortem INC-204`. Client khác có thể hiện nó thành nút bấm hoặc menu.

**Khi nào skill mới đúng?** Khi chỉ dùng trong Claude Code: skill có `disable-model-invocation: true` cũng chỉ chạy khi người dùng gọi ([mảng 3](03_claude_code.md)).

Nguồn: [Đặc tả MCP, Prompts, mục "User Interaction Model"](https://modelcontextprotocol.io/specification/2026-07-28/server/prompts#user-interaction-model) · [Server concepts](https://modelcontextprotocol.io/docs/learn/server-concepts) (bảng ai điều khiển primitive nào) · [Claude Code, mục "Use MCP prompts as commands"](https://code.claude.com/docs/en/mcp#use-mcp-prompts-as-commands)

### Chọn transport
| | **stdio** | **Streamable HTTP** |
|---|---|---|
| Server chạy ở | Máy của client, là subprocess | Từ xa |
| Số client | Một | Nhiều |
| Credential | **Biến môi trường** do cấu hình client đặt | **OAuth**; phần authorization của MCP dành cho transport HTTP |
| Hợp với | Tool local, file trên máy | Dịch vụ dùng chung cho đội |

### Bẫy stdio
`stdout` **chỉ** mang thông điệp giao thức, mỗi thông điệp một dòng. Một lệnh `print("đang chạy...")` là làm hỏng luồng. Log phải ra **stderr**:

```python
print("đang chạy", file=sys.stderr)
```

### MCP server từ xa: phần bảo mật phải tự làm

Server chạy trên máy thì tin người đang ngồi trước máy. Server HTTP cho nhiều người dùng thì phải biết **ai đang gọi**.

| Việc | Vì sao |
|---|---|
| Đăng nhập OAuth **từng người**, không dùng chung một API key | Có key chung thì ai cũng thấy dữ liệu của mọi người, và log không biết ai đã làm |
| Công bố *protected resource metadata*, trả 401 khi thiếu token | Client dựa vào đó để biết đăng nhập ở đâu |
| Kiểm tra token được cấp **cho chính server này** (audience) | Token của dịch vụ khác thì phải từ chối |
| **Không chuyển tiếp** token của client sang API phía sau (*token passthrough*) | Server cần gọi API khác thì xin token riêng cho API đó |
| Kiểm tra header `Origin`, sai thì trả 403 | Chặn trang web lạ mượn trình duyệt để gọi vào server (DNS rebinding) |
| Chạy local thì chỉ lắng nghe `127.0.0.1` | `0.0.0.0` mở cửa cho cả mạng |

Trong OAuth, MCP server là **resource server**: nó *kiểm tra* token. Việc *cấp* token là của authorization server, có thể là hệ thống đăng nhập sẵn có của công ty.

Streamable HTTP chỉ cần **một** địa chỉ, ví dụ `https://mcp.example.com/mcp`. Mỗi thông điệp là một POST tới đó, không phải mỗi tool một đường dẫn.

Nguồn: [Đặc tả MCP, Authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) · [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http) · [Security best practices](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices)

### Kết quả MCP quá lớn trong Claude Code
Tool `danh_sach_lo_hang` không có tham số và trả mọi cột của mọi lô hàng. Claude Code lưu kết quả ra file, chỉ đưa Claude đường dẫn, và Claude phải đọc file từng phần qua nhiều lượt.

**Gốc lỗi là tool trả thừa.** Thêm bộ lọc theo khách, tham số trang, và chỉ trả các cột cần dùng. Nâng giới hạn thì hết phải đọc file, nhưng toàn bộ dữ liệu thừa lại tràn vào context.

| Núm chỉnh | Ai đặt | Tác dụng |
|---|---|---|
| `_meta["anthropic/maxResultSizeChars"]` | Người viết server, cho từng tool | Nâng mốc 50.000 ký tự, tối đa 500.000. Dành cho kết quả lớn mà **cần đủ**, như schema database |
| `MAX_MCP_OUTPUT_TOKENS` | Người dùng, trên từng máy | Nâng giới hạn token, mặc định 25.000. **Không đổi** mốc 50.000 ký tự |
| Đổi transport sang HTTP | Người viết server | Không giúp gì: transport chỉ đổi cách truyền |

Hỏi một câu để chọn: *Claude có cần toàn bộ kết quả không?* Không thì lọc ở tool. Có thì mới nâng giới hạn.

**Thấy đường dẫn file không có nghĩa là mất dữ liệu.** Bản đầy đủ nằm trong file đó và Claude đọc được khi cần. Ví dụ log kiểm toán 40.000 token, agent cần đọc trọn:

- Để nguyên cũng được: agent đọc file từng phần, không mất gì.
- Muốn nằm thẳng trong hội thoại: server đặt `maxResultSizeChars` cho tool đó.

```json
{"name": "lay_log_kiem_toan", "_meta": {"anthropic/maxResultSizeChars": 300000}}
```

- Chỉ nâng `MAX_MCP_OUTPUT_TOKENS` lên trên 40.000 thì **chưa đủ**: 40.000 token thường dài hơn 50.000 ký tự nhiều, nên vẫn bị lưu ra file vì mốc ký tự.

Nguồn: [Claude Code, mục "MCP output limits and warnings"](https://code.claude.com/docs/en/mcp#mcp-output-limits-and-warnings) · [Agent SDK, Connect to external tools with MCP](https://code.claude.com/docs/en/agent-sdk/mcp) (SDK dùng cùng giới hạn)

### Kiểm thử server trước khi nối vào client
Dùng **MCP Inspector**, công cụ chính thức để thử MCP server mà không cần Claude hay client thật. Server local thì để Inspector tự chạy nó qua stdio, không cần đưa lên HTTP trước.

```powershell
npx @modelcontextprotocol/inspector python servers/tai_lieu.py
npx @modelcontextprotocol/inspector --cli python servers/tai_lieu.py --method tools/list
```

Lệnh đầu mở giao diện web. Lệnh sau chạy trong terminal, hợp với CI: tool trả `isError: true` thì mã thoát là `5`.

| Kiểm tra | Cách làm |
|---|---|
| Khai báo đủ chưa | `resources/list`, `tools/list`: đúng tên, mô tả, schema |
| Tài liệu đọc được không | `resources/read` với một URI thật |
| Tool chạy đúng không | `tools/call` với input hợp lệ |
| Input xấu | Thiếu tham số, sai kiểu, file không tồn tại: phải ra lỗi có thể hành động, server không được sập |

Đạt hết rồi mới nối vào client của đội. Thứ tự: **Inspector → client thử nghiệm → production**.

Cả ba primitive đều khám phá được qua `*/list` (`tools/list`, `resources/list`, `prompts/list`), không riêng prompts.

Nguồn: [MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector) và [bản CLI](https://modelcontextprotocol.io/docs/tools/inspector/cli) · [Debugging, mục "Debugging workflow"](https://modelcontextprotocol.io/docs/tools/debugging#debugging-workflow) · [Architecture, phần "Primitives"](https://modelcontextprotocol.io/docs/learn/architecture#primitives)

### Cấu hình trong Claude Code
```json
{
  "mcpServers": {
    "orders": {
      "command": "python",
      "args": ["servers/orders.py"],
      "env": {"ORDERS_API_TOKEN": "${ORDERS_API_TOKEN}"}
    },
    "company-wiki": {"type": "http", "url": "https://mcp.example.com/wiki"}
  }
}
```
Đặt trong `.mcp.json` và commit, để đồng đội và CI cùng có. Token là tham chiếu tới biến môi trường, không ghi giá trị thật.

**Cài cho ai?** Có ba phạm vi:

| Phạm vi | Nạp ở đâu | Đồng đội có không | Lưu ở |
|---|---|---|---|
| `local` (mặc định) | Chỉ dự án này | Không | `~/.claude.json` |
| `project` | Chỉ dự án này | **Có**, qua git | `.mcp.json` |
| `user` | Mọi dự án của bạn | Không | `~/.claude.json` |

```bash
claude mcp add --transport http --scope project deploy https://mcp.example.com/deploy
```

Cả đội cùng cần thì dùng `project`, và mỗi người tự đăng nhập hoặc tự đặt biến môi trường. `${TEN_BIEN}` dùng được trong `command`, `args`, `env`, `url` và `headers`; `${TEN_BIEN:-mac_dinh}` có giá trị dự phòng.

Nguồn: [Claude Code, mục "MCP installation scopes"](https://code.claude.com/docs/en/mcp#mcp-installation-scopes) và ["Environment variable expansion"](https://code.claude.com/docs/en/mcp#environment-variable-expansion-in-mcp-json)

### MCP connector: gọi MCP server thẳng từ Messages API

Không phải viết MCP client: khai báo server trong request, Anthropic kết nối hộ (beta).

```python
response = client.beta.messages.create(
    model=MODEL, max_tokens=2000, messages=messages,
    betas=["mcp-client-2025-11-20"],
    mcp_servers=[{
        "type": "url", "name": "lich", "url": "https://mcp.example.com/lich",
        "authorization_token": token_cua_nguoi_dung,        # app của bạn tự lấy qua OAuth
    }],
    tools=[{
        "type": "mcp_toolset", "mcp_server_name": "lich",
        "default_config": {"enabled": False},               # tắt hết...
        "configs": {"tim_lich": {"enabled": True}},         # ...rồi mở đúng tool cần
    }],
)
```

- Server phải vào được qua **HTTPS từ internet**. Server stdio hoặc nằm trong mạng nội bộ thì không dùng được cách này.
- Chỉ hỗ trợ **tools**, không có resources và prompts.
- Mỗi server trong `mcp_servers` cần đúng một `mcp_toolset` trỏ tới nó.

**Mở theo danh sách cho phép.** Để `default_config.enabled` là `false` rồi bật từng tool. Nhà cung cấp thêm tool mới thì nó tự động bị tắt. Liệt kê tool cấm thì ngược lại: tool mới tự động được bật.

**Tool cần người bấm duyệt thì đừng để trong connector.** Anthropic gọi thẳng tới server, nên khi bạn thấy block `mcp_tool_use` thì tool **đã chạy** xong. Tắt tool đặt hàng trong connector, rồi khai nó thành client tool: `tool_use` dừng lại ở app, app hiện nút Xác nhận, khách bấm thì mới chạy.

**Token sẽ hết hạn.** App tự đăng nhập OAuth và tự làm mới `authorization_token` **trước khi** hết hạn. API không làm hộ. Đừng xử lý bằng cách gửi lại cả request khi lỗi: tool đặt lịch có thể đã chạy, gửi lại là đặt hai lần.

**Nhà cung cấp đã có MCP server?** Nối vào đó, đừng chép schema của họ về tự khai. Họ đổi tool thì bản chép của bạn sai.

Nguồn: [MCP connector](https://platform.claude.com/docs/en/agents-and-tools/mcp-connector)

### Server nằm trong mạng nội bộ thì nối thế nào

Connector gọi từ phía Anthropic, nên không thấy `localhost` hay `10.0.0.5`. Thêm token cũng không giúp: vấn đề là **không tới được**, không phải thiếu quyền.

| Cách | Hợp khi |
|---|---|
| **App tự làm MCP client**, đưa tool của server vào request dưới dạng client tool | Server stdio, server nội bộ, hoặc cần cả resource và prompt |
| **MCP tunnel**: chương trình trong mạng của bạn mở kết nối **đi ra** | Muốn vẫn dùng connector mà không mở cổng vào. Đang ở *research preview* trên Claude Platform, phải xin quyền |
| Đưa server ra internet, có OAuth | Server vốn để nhiều bên dùng |

SDK có sẵn hàm chuyển đổi cho cách thứ nhất:

```python
from anthropic.lib.tools.mcp import async_mcp_tool
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

async with stdio_client(StdioServerParameters(command="kho-mcp")) as (doc, ghi):
    async with ClientSession(doc, ghi) as phien:
        await phien.initialize()
        ds = await phien.list_tools()
        runner = client.beta.messages.tool_runner(       # client = AsyncAnthropic()
            model=MODEL, max_tokens=2000, messages=messages,
            tools=[async_mcp_tool(t, phien) for t in ds.tools],
        )
        cuoi = await runner.until_done()
```

Nguồn: [MCP connector, mục "Client-side MCP helpers"](https://platform.claude.com/docs/en/agents-and-tools/mcp-connector#client-side-mcp-helpers) · [MCP tunnels](https://platform.claude.com/docs/en/agents-and-tools/mcp-tunnels/overview)

### Quyền kiểm tra ở server

MCP server phải tự kiểm tra **người đang đăng nhập** được làm gì, dựa trên token của phiên. Tham số `user_id` do model điền thì không đáng tin. Ẩn tool ở phía client cũng chưa đủ, vì client khác vẫn gọi được.

### Hai loại lỗi
| Loại | Khi nào | Dạng |
|---|---|---|
| **Lỗi thực thi tool** | Ngày sai, không tìm thấy, API ngoài hỏng | `result` có `isError: true`. **Model đọc và tự sửa được** |
| **Lỗi giao thức** | Tool không tồn tại, thông điệp hỏng | `error` của JSON-RPC |

Validate hỏng thì trả loại thứ nhất. Chú ý chính tả: Messages API viết `is_error`, MCP viết `isError`.

**Đừng trả lỗi thành kết quả rỗng.** Database giấy phép đỗ xe sập, tool lại trả "không có giấy phép", và Claude báo với nhân viên là xe không có giấy phép. "Không tìm thấy" và "không tra được" là hai chuyện khác nhau:

| Chuyện xảy ra | Trả về |
|---|---|
| Tra được, không có bản ghi | Kết quả bình thường: "Xe 51A-123.45 không có giấy phép" |
| Database sập | `isError: true`: "Không kết nối được cơ sở dữ liệu giấy phép. CHƯA tra được" |

### Annotation: khai tool chỉ đọc để chạy song song
Claude gọi năm lệnh tra cứu trong một lượt, nhưng Claude Code chạy **lần lượt**. Tool MCP không khai gì thì bị coi là có thể thay đổi dữ liệu. Tool chỉ đọc thì khai `readOnlyHint`:

```json
{"name": "tra_giay_phep", "annotations": {"readOnlyHint": true}}
```

| Annotation | Nói lên điều gì | Mặc định |
|---|---|---|
| `readOnlyHint` | Không thay đổi gì. Claude Code và Agent SDK chạy song song với các lệnh chỉ đọc khác | `false` |
| `destructiveHint` | Có thể xoá hoặc ghi đè | `true` |
| `idempotentHint` | Gọi lại cùng tham số thì không có thêm tác dụng nào | `false` |
| `openWorldHint` | Có tương tác với thế giới bên ngoài | `true` |

Trong Claude Code, `idempotentHint` hoặc `readOnlyHint` còn cho phép gọi lại **một lần** lệnh đang chờ khi **kết nối tới server HTTP bị đóng**. Database phía sau sập mà server vẫn trả lời thì không thuộc ca này.

`destructiveHint` và `idempotentHint` chỉ có nghĩa khi `readOnlyHint` là `false`. Tất cả chỉ là **lời khai, không cưỡng chế**: khai chỉ đọc mà code vẫn ghi thì vẫn ghi. Vì vậy phải khai đúng, và đừng tin annotation của server lạ.

Nguồn: [Agent SDK, mục "Parallel tool execution"](https://code.claude.com/docs/en/agent-sdk/agent-loop#parallel-tool-execution) và ["Add tool annotations"](https://code.claude.com/docs/en/agent-sdk/custom-tools#add-tool-annotations) · [Claude Code, mục "Mark tools that are safe to call twice"](https://code.claude.com/docs/en/mcp#mark-tools-that-are-safe-to-call-twice) · [Đặc tả MCP, ToolAnnotations](https://modelcontextprotocol.io/specification/2026-07-28/schema#toolannotations)

> **Ngoài phạm vi ghi chú gốc:** đặc tả MCP `2026-07-28` là *stateless*, bỏ bắt tay `initialize`, mỗi request tự mang phiên bản trong `_meta`. Nhiều tài liệu và server hiện có vẫn theo bản cũ có `initialize`. Khi làm thật hãy dùng SDK MCP chính thức để nó lo phần tương thích.

## 4. Chọn cơ chế capability

Hỏi ba câu: capability **nằm ở đâu**, **ai bảo trì**, Claude **khám phá bằng cách nào**?

| Cơ chế | Bản chất | Bảo trì | Chọn khi |
|---|---|---|---|
| **Built-in tool** | Có sẵn (web search, đọc file, Bash) | Anthropic | Nhu cầu chung |
| **Custom tool** | Hàm trong ứng dụng của bạn | Đội ứng dụng | Chức năng riêng của **một** ứng dụng |
| **MCP server** | Tích hợp chuẩn, chạy riêng | Đội sở hữu hệ thống | **Nhiều** client cần cùng hệ thống |
| **Skill** | Chỉ dẫn + script | Đội sở hữu quy trình | **How-to** lặp lại |

**Phân biệt MCP và Skill:** MCP cho Claude **khả năng kết nối**, Skill cho Claude **biết cách làm**. Hai thứ hay đi cùng nhau: Skill "đóng sổ cuối tháng" dùng các tool từ MCP server kế toán.

### Đọc yêu cầu, chọn cơ chế

| Yêu cầu | Chọn | Vì sao không phải thứ khác |
|---|---|---|
| Quy trình review 12 bước, thỉnh thoảng dùng | **Skill** | Để trong system prompt thì request nào cũng tốn token |
| Tra trạng thái đơn, chỉ một app dùng | **Custom tool** | Dựng MCP server là thêm một thứ phải vận hành |
| Tra hệ thống kho, năm app dùng | **MCP server** | Chép tool vào năm app thì sửa năm chỗ |
| Agent cần sửa state trong bộ nhớ của app | **Tool ngay trong process** (`create_sdk_mcp_server`, [mảng 1b](01b_agent_sdk.md#tool-tự-viết-mcp-server-ngay-trong-process)) | Process khác không thấy bộ nhớ đó |
| Tìm tin trên web, không yêu cầu gì đặc biệt | **Web search có sẵn** | Tự viết crawler là tự nuôi thêm code |
| Quy trình **và** dữ liệu sống | **Skill + MCP** | Mỗi thứ chỉ lo một nửa |
| Cả bộ skill, hook, MCP cho nhiều repo | **Plugin** | Chép tay thì mỗi repo một phiên bản |

**Dùng sẵn, mở rộng hay tự viết?** Viết ra **đủ** yêu cầu rồi so tool có sẵn với từng dòng. Thiếu một phần nhỏ thì bọc thêm. Thiếu phần chính, như quyền theo từng người hoặc nhật ký kiểm toán, mới tự viết. Nhớ tính cả công bảo trì.

### Skill chạy trên API khác gì trong Claude Code

```python
from anthropic.lib import files_from_dir

skill = client.skills.create(files=files_from_dir("bao_cao_thuong_hieu"))   # tải lên một lần

response = client.messages.create(
    model=MODEL, max_tokens=4096, messages=messages,
    container={"skills": [{"type": "custom", "skill_id": skill.id, "version": "latest"}]},
    tools=[{"type": "code_execution_20250825", "name": "code_execution"}],    # bắt buộc
)
```

| | Claude Code | API |
|---|---|---|
| Đặt ở đâu | `.claude/skills/` | Tải lên bằng Skills API |
| Chạy ở đâu | Máy của bạn | Container của code execution |
| Gọi mạng | Được | **Không** |
| Cài thêm thư viện | Được | Không, chỉ có thư viện cài sẵn |

- Skill trên API **không đồng bộ** với claude.ai hay Claude Code: phải tải lên riêng. Trang Agent Skills ghi là cả ba nơi đều tách rời, và đề thi có thể theo ý đó. Bản Claude Code mới thì có [tự tải skill từ claude.ai về](https://code.claude.com/docs/en/skills) khi bạn đăng nhập bằng tài khoản claude.ai.
- Skill cần tỷ giá hôm nay hay gọi API đặt lịch? Script trong container không gọi ra ngoài được. Lấy dữ liệu bằng **tool**, còn skill lo phần cách làm.
- Skill trong API là chung cho cả workspace.

Nguồn: [Agent Skills, mục "Limitations and constraints"](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#limitations-and-constraints) · [Skills guide](https://platform.claude.com/docs/en/build-with-claude/skills-guide)

## 5. Ví dụ giải đề

> *Ba đội có ba agent khác nhau, đều cần tra hệ thống kho. Mỗi đội đang tự viết một bản tool. Cách tốt hơn?*

<details><summary>Lời giải</summary>

**Một MCP server** cho hệ thống kho, Streamable HTTP + OAuth, do đội kho bảo trì. Skill sai vì không có kết nối trực tiếp tới hệ thống. Thư viện custom tool dùng chung vẫn buộc cả ba phải cùng ngôn ngữ và phát hành lại khi có thay đổi.
</details>

## Tự kiểm tra
1. MCP server local chạy tay thì ổn, nối vào client thì "invalid JSON". Nghi ngờ gì đầu tiên?
2. Người dùng muốn tự chọn "Mẫu báo cáo sự cố" từ menu. Tool, resource hay prompt?
3. Model hay gọi `search_docs` khi đáng lẽ phải gọi `search_tickets`. Sửa gì trước?
4. MCP server cần API key của người dùng. Hỏi bằng form được không?
5. Đặt `defer_loading: true` cho `xoa_du_lieu` có ngăn được Claude gọi nó không?
6. Backend dùng MCP connector, server ở `http://10.0.0.5`. Thêm `authorization_token` có chạy được không?

<details><summary>Đáp án</summary>

1. Có thứ gì đó in log ra stdout.
2. Prompt: do người dùng chọn, là template có tham số.
3. Mô tả hai tool: ghi rõ khi nào dùng và khi nào không dùng từng cái.
4. Không. Bí mật phải đi qua elicitation kiểu URL, để không lọt qua client.
5. Không. Nó chỉ được nạp muộn hơn. Muốn cấm thì bỏ khỏi request.
6. Không. Anthropic không tới được địa chỉ nội bộ. Tự làm MCP client trong backend, hoặc dùng tunnel.
</details>

Luyện: [Đề mảng 8](de_mang_8.md) · [Mẹo riêng mảng 8](dang_de.md#riêng-bộ-5-tool-và-mcp)

Ôn lại: [Cây kiến thức](00_cay_kien_thuc.md) · [Luyện tập](luyen_tap.md) · [Từ điển](tu_dien.md)
