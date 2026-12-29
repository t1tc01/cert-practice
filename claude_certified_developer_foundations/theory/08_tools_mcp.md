# Mảng 8: Tools and MCP

> Thiết kế tool để model gọi đúng, xây MCP server với transport phù hợp, và chọn đúng cơ chế capability.

Thực hành: [lab_offline bài 9](../lab_offline/README.md), [lab vòng lặp tool](../lab_messages_api/02_tool_use_loop.md)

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

### Định hình kết quả
Trả về **kết quả nhỏ nhất có thể hành động được**: đúng trường cần, có bộ lọc, có phân trang, nói rõ còn bao nhiêu.

```json
{"orders": [{"id": "DH-004213", "status": "đang giao"}], "shown": 20, "total": 312, "next_page": 2}
```

**Trả luôn mã mà bước sau cần.** Tool tìm khách chỉ trả "Nguyễn An, quận 3" thì model sẽ **tự bịa** mã khách cho tool tạo phiếu. Trả `{"ma_khach": "KH-5521", "ten": "Nguyễn An"}` là hết lỗi, không cần dặn "đừng bịa mã".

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

### Ba primitive: phân biệt bằng "ai điều khiển"
| Primitive | Ai kích hoạt | Là gì | Ví dụ |
|---|---|---|---|
| **Tools** | **Model** | Hành động | `create_ticket` |
| **Resources** | **Ứng dụng / người dùng** đính kèm | Dữ liệu đọc làm context, có URI | `file:///docs/policy.md` |
| **Prompts** | **Người dùng** chọn | Template có tham số | `/review-pr 123` |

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

### Quyền kiểm tra ở server

MCP server phải tự kiểm tra **người đang đăng nhập** được làm gì, dựa trên token của phiên. Tham số `user_id` do model điền thì không đáng tin. Ẩn tool ở phía client cũng chưa đủ, vì client khác vẫn gọi được.

### Hai loại lỗi
| Loại | Khi nào | Dạng |
|---|---|---|
| **Lỗi thực thi tool** | Ngày sai, không tìm thấy, API ngoài hỏng | `result` có `isError: true`. **Model đọc và tự sửa được** |
| **Lỗi giao thức** | Tool không tồn tại, thông điệp hỏng | `error` của JSON-RPC |

Validate hỏng thì trả loại thứ nhất. Chú ý chính tả: Messages API viết `is_error`, MCP viết `isError`.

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

## 5. Ví dụ giải đề

> *Ba đội có ba agent khác nhau, đều cần tra hệ thống kho. Mỗi đội đang tự viết một bản tool. Cách tốt hơn?*

<details><summary>Lời giải</summary>

**Một MCP server** cho hệ thống kho, Streamable HTTP + OAuth, do đội kho bảo trì. Skill sai vì không có kết nối trực tiếp tới hệ thống. Thư viện custom tool dùng chung vẫn buộc cả ba phải cùng ngôn ngữ và phát hành lại khi có thay đổi.
</details>

## Tự kiểm tra
1. MCP server local chạy tay thì ổn, nối vào client thì "invalid JSON". Nghi ngờ gì đầu tiên?
2. Người dùng muốn tự chọn "Mẫu báo cáo sự cố" từ menu. Tool, resource hay prompt?
3. Model hay gọi `search_docs` khi đáng lẽ phải gọi `search_tickets`. Sửa gì trước?

<details><summary>Đáp án</summary>

1. Có thứ gì đó in log ra stdout.
2. Prompt: do người dùng chọn, là template có tham số.
3. Mô tả hai tool: ghi rõ khi nào dùng và khi nào không dùng từng cái.
</details>

Ôn lại: [Cây kiến thức](00_cay_kien_thuc.md) · [Luyện tập](luyen_tap.md) · [Từ điển](tu_dien.md)
