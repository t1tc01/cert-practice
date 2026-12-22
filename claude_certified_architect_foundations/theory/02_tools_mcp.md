# Domain 2: Thiết kế tool và tích hợp MCP (18%)

> Model chỉ biết về tool qua **tên, mô tả và schema**. Phần lớn lỗi "chọn sai tool" là lỗi viết mô tả.

Nền cần có: [Developer Foundations mảng 8](../../claude_certified_developer_foundations/theory/08_tools_mcp.md). Thực hành: [lab 4](../lab_offline/README.md), và lab MCP qua stdio ở [phần Foundations](../../claude_certified_developer_foundations/lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Tool description** | Đoạn văn model đọc để chọn tool; cơ chế chọn chính |
| **MCP server** | Chương trình cung cấp tool, resource, prompt qua một giao thức chung |
| **MCP tool** | Hành động; model quyết định khi nào gọi |
| **MCP resource** | Dữ liệu để đọc, có địa chỉ URI; ứng dụng quyết định khi nào nạp |
| **`isError`** | Cờ trong kết quả tool báo lần gọi thất bại |
| **Transient error** | Lỗi tạm thời, thử lại có thể được |
| **`tool_choice`** | Tham số điều khiển việc model có phải gọi tool không |
| **Built-in tool** | Tool có sẵn của Claude Code: Read, Write, Edit, Bash, Grep, Glob |

## 2. Mô tả và ranh giới của tool (2.1)

Mô tả tốt trả lời năm câu: làm gì, nhận input dạng nào, trả về gì, ví dụ câu hỏi phù hợp, và **khi nào dùng tool khác**.

```
Kém:  "Phân tích nội dung."
Tốt:  "Trích số liệu từ MỘT tài liệu đã tải lên (PDF, DOCX). Nhận document_id dạng DOC-123.
       Trả danh sách {chỉ số, giá trị, trang}. Không dùng cho trang web: dùng extract_web_results."
```

| Triệu chứng | Cách chữa |
|---|---|
| Hai tool mô tả gần giống nhau | Đổi tên và mô tả cho hết chồng lấn |
| Một tool làm quá nhiều việc | Tách thành các tool một mục đích, mỗi cái có input/output rõ |
| Mô tả tốt mà vẫn chọn sai | Soi **system prompt**: câu kiểu "gặp chữ 'tài khoản' thì luôn..." có thể lấn át mô tả |

Thứ tự ưu tiên khi đề hỏi "bước đầu tiên hiệu quả nhất": **sửa mô tả** trước few-shot, trước lớp định tuyến, trước gộp tool.

## 3. Lỗi có cấu trúc (2.2)

| Loại | Ví dụ | Thử lại? | Agent nên |
|---|---|---|---|
| **transient** | Timeout, dịch vụ tạm sập | Có | Thử lại có giới hạn |
| **validation** | Sai định dạng tham số | Không, trừ khi sửa input | Sửa tham số, hoặc hỏi lại |
| **business** | Vượt chính sách | Không | Giải thích cho khách, đưa lựa chọn khác |
| **permission** | Không đủ quyền | Không | Báo hoặc chuyển người |

```json
{"isError": true,
 "content": [{"type": "text", "text": "{\"errorCategory\": \"business\", \"isRetryable\": false, \"message\": \"Đơn đã quá 30 ngày, không hoàn tự động được.\"}"}]}
```
`isError` là của giao thức MCP. `errorCategory` và `isRetryable` là **quy ước của bạn**, đặt trong nội dung.

- `"Operation failed"` cho mọi lỗi khiến agent chỉ còn cách thử lại mò.
- **Lỗi truy cập khác kết quả rỗng.** "Không kết nối được" khác "tìm rồi, không có đơn nào". Trộn hai cái thì agent sẽ nói với khách điều sai.
- Subagent tự thử lại lỗi tạm thời. Chỉ báo lên coordinator thứ nó không tự gỡ được, kèm **đã thử gì** và **kết quả dở dang**.

## 4. Phân tool cho agent và `tool_choice` (2.3)

- **Khoảng 4–5 tool mỗi agent**, không phải 18. Nhiều lựa chọn thì chọn kém đi.
- Tool ngoài chuyên môn sẽ bị dùng sai: agent tổng hợp có web search thì sẽ đi tìm kiếm thay vì tổng hợp.
- Việc lặt vặt gặp thường xuyên thì cho một **tool hẹp** (ví dụ `verify_fact`), ca khó vẫn qua coordinator.
- Thay tool chung bằng tool ràng buộc: `load_document` chỉ nhận URL tài liệu hợp lệ, thay cho `fetch_url`.

| `tool_choice` | Nghĩa | Dùng khi |
|---|---|---|
| `{"type": "auto"}` | Có thể gọi hoặc trả lời chữ | Mặc định |
| `{"type": "any"}` | Phải gọi một tool, tự chọn cái nào | Cần chắc có output cấu trúc, có nhiều schema |
| `{"type": "tool", "name": "..."}` | Phải gọi đúng tool này | Ép bước đầu, như `extract_metadata`; các lượt sau trả về `auto` |

> **Đề và sản phẩm khác nhau.** Khi thi, `any` và ép tool là đáp án hợp lệ. Trên các model mới (Opus 5.5/5.6, Sonnet 5.5/5.6, Fable và Mythos 5.1/5.2) hai kiểu này trả lỗi **400**. Khi làm thật, dùng `auto` với tool `strict: true` và chỉ dẫn rõ, hoặc structured outputs.

## 5. MCP server trong Claude Code (2.4)

| Phạm vi | Lưu ở | Dùng cho |
|---|---|---|
| **project** | `.mcp.json` trong repo | Tool chung của đội; mỗi người duyệt khi dùng lần đầu |
| **user** | `~/.claude.json` | Server cá nhân, dùng ở mọi dự án |
| **local** (mặc định) | `~/.claude.json`, gắn với một dự án | Thử nghiệm riêng trong dự án đó |

```json
{"mcpServers": {"github": {"type": "http", "url": "https://vi-du.test/mcp",
  "headers": {"Authorization": "Bearer ${GITHUB_TOKEN}"}}}}
```
- `${BIEN}` và `${BIEN:-mặc định}` giữ bí mật ngoài git. Commit `.mcp.json`, không commit token.
- Tool của **mọi** server đã nối đều dùng được cùng lúc. Đề mô tả là khám phá lúc kết nối; bản hiện tại mặc định bật tool search, nên định nghĩa đầy đủ chỉ nạp khi cần.
- Agent cứ dùng Grep thay vì tool MCP mạnh hơn: viết mô tả tool MCP chi tiết hơn, nêu rõ nó trả về gì mà Grep không có.
- **Resource làm danh mục**: danh sách issue, cây tài liệu, schema database. Agent nhìn thấy có gì mà không phải gọi tool dò.
- Tích hợp phổ biến (Jira, GitHub): dùng server có sẵn. Chỉ tự viết cho quy trình riêng của đội.

## 6. Built-in tool (2.5)

| Cần | Tool |
|---|---|
| Tìm **nội dung** trong file: nơi gọi hàm, thông báo lỗi | **Grep** |
| Tìm **tên file** theo mẫu: `**/*.test.tsx` | **Glob** |
| Đọc cả file | **Read** |
| Sửa một chỗ, có đoạn chữ duy nhất làm neo | **Edit** |
| Edit báo đoạn neo trùng nhiều chỗ | **Read rồi Write** |
| Chạy lệnh, test, git | **Bash** |

Với bản hiện tại, Edit trùng neo còn hai cách nữa: lấy đoạn neo dài hơn, hoặc `replace_all: true` khi muốn sửa hết. Đề coi Read + Write là đường lui.

**Hiểu một codebase lạ:** Grep tìm điểm vào → Read theo import → lần dòng chảy. Đừng đọc hết từ đầu.

**Hàm được bọc lại:** module A export `charge`, module B export lại thành `processPayment`. Grep mỗi `charge` là sót. Liệt kê **mọi tên được export** trước, rồi tìm từng tên.

## 7. Ví dụ giải đề

> *Tool `search_orders` trả `[]` khi database timeout. Khách có đơn thật nhưng agent nói "bạn chưa từng đặt hàng". Sửa thế nào?*

<details><summary>Lời giải</summary>

Tool phải trả `isError: true` với loại `transient` và `isRetryable: true` khi timeout, giữ `[]` chỉ cho truy vấn **thành công** mà không có kết quả. "Dặn agent nghi ngờ kết quả rỗng" làm hỏng các ca rỗng thật. "Luôn thử lại khi rỗng" lãng phí và không cho biết sự thật.
</details>

## Tự kiểm tra
1. `analyze_content` và `analyze_document` hay bị nhầm. Việc đầu tiên?
2. Đồng nghiệp clone repo nhưng không có MCP server Jira mà bạn đang dùng. Vì sao?
3. Tìm mọi file cấu hình `*.config.ts`, và mọi nơi gọi `legacyAuth()`. Mỗi việc dùng tool nào?

<details><summary>Đáp án</summary>

1. Đổi tên và viết lại mô tả theo đúng việc từng tool, kèm ranh giới "khi nào dùng cái kia".
2. Server nằm trong `~/.claude.json` của bạn. Chuyển sang `.mcp.json` ở repo, token dùng `${...}`.
3. Glob cho tên file, Grep cho nội dung. Nhớ tìm cả các tên `legacyAuth` được export lại.
</details>

Tiếp theo: [Domain 3](03_claude_code.md)
