# Mảng 2: Applications and Integration

> Nắm đúng cơ chế Messages API, quyết định cái gì đi qua ranh giới ứng dụng, giữ cấu hình tái lập được, và xử lý từng loại lỗi theo bản chất của nó.

| Phần | Thực hành |
|---|---|
| A. Cơ chế Messages API | [lab_messages_api](../lab_messages_api/README.md) |
| B. Ranh giới ứng dụng | [lab_app_boundary](../lab_app_boundary/README.md) |
| C. Cấu hình và SDLC | Lý thuyết ở bài này |
| D. Khả năng chống chịu | [lab_offline bài 1 và 2](../lab_offline/README.md) |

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
| `model_context_window_exceeded` | Đầy context window | Coi như bị cắt cụt |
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
| 429 | `rate_limit_error` | Có | Theo `retry-after` |
| 500 | `api_error` | Có | Backoff + jitter |
| 504 | `timeout_error` | Có | Backoff; output dài thì chuyển sang streaming |
| 529 | `overloaded_error` | Có | Backoff + jitter |

- Prompt vượt **context window** là lỗi **400**, còn 413 là **thân request quá nặng**. Hai chuyện khác nhau.
- Rẽ nhánh theo status hoặc `error.type`, không so khớp chuỗi thông báo.

### Bẫy nhân số lần thử
SDK mặc định đã retry **2 lần**, tức tối đa **3 lần thử** mỗi lệnh. Bọc thêm vòng lặp 5 lần bên ngoài thành 5 × 3 = **15 lần**. Chọn một nơi: dùng `max_retries` của SDK, hoặc đặt `max_retries=0` rồi tự làm.

### Streaming: 200 chưa phải là thành công
- HTTP 200 chỉ nói luồng đã **mở**. Giữa chừng vẫn có thể có `event: error`. Phải xử lý event này và coi phần đã nhận là chưa hoàn chỉnh.
- Input của tool về thành nhiều mảnh `input_json_delta`. **Gom chuỗi** và chỉ parse sau `content_block_stop`.
- Vẫn phải xem `stop_reason` ở `message_delta`: nếu là `max_tokens` thì JSON có thể dở dang dù khối đã đóng.

### Lần sinh dài
Một lệnh gọi blocking kéo dài nhiều phút dễ bị timeout ở proxy hoặc client. Có người chờ thì **streaming**, không ai chờ thì **batch**.

### Files API
Tải file lên một lần, dùng lại bằng `file_id`.

| Loại file | Khối dùng |
|---|---|
| PDF, văn bản thuần | `document` |
| JPEG, PNG, GIF, WebP | `image` |
| Dataset để code execution phân tích | `container_upload` |
| `.docx`, `.xlsx` | **Chuyển đổi trước** (sang text hoặc PDF) |
| `.csv`, `.md` | Gửi như text, hoặc tải lên với kiểu `text/plain` |

`file_id` dùng chung trong cả workspace, nên **không bao giờ nhận `file_id` từ người dùng cuối**.

## Tự kiểm tra
1. Ứng dụng gặp 400 và retry 5 lần có backoff. Sai ở đâu?
2. Vì sao backoff không có jitter vẫn có thể làm sập hệ thống?
3. CI báo Claude không được phép chạy `npm test`, dù `.claude/settings.json` đã có allow rule. Vì sao?

<details><summary>Đáp án</summary>

1. 400 là lỗi vĩnh viễn, request y nguyên sẽ hỏng cả 5 lần. Sửa request.
2. Mọi client hỏng cùng lúc sẽ cùng chờ 1s, 2s, 4s rồi cùng đổ vào đúng thời điểm đó. Jitter trải chúng ra.
3. Workspace mới chưa được trust nên allow rule của project bị bỏ qua. Truyền `--allowedTools "Bash(npm test)"`.
</details>

8 câu luyện tập của mảng này có đáp án ở [luyen_tap.md](luyen_tap.md). Tiếp theo: [Mảng 3: Claude Code](03_claude_code.md)
