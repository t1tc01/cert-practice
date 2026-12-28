# Bài 0b: Nền tảng, định nghĩa từ gốc

Đọc bài này trước mọi bài khác. Mỗi khái niệm được xây trên khái niệm ngay trước nó. Nếu gặp từ lạ ở bài sau, tra [từ điển](tu_dien.md). Muốn thấy toàn cảnh trước, xem [cây kiến thức](00_cay_kien_thuc.md).

## 1. Model là gì?

**Mô hình ngôn ngữ lớn (LLM)** là một chương trình nhận vào một đoạn văn bản và đoán phần tiếp theo, từng mẩu nhỏ một. Claude là một LLM. Từ định nghĩa này suy ra gần như mọi thứ trong đề thi:

| Bản chất | Hệ quả bạn phải nhớ |
|---|---|
| Model **đoán** phần tiếp theo | Nó có thể đoán sai mà vẫn trôi chảy: đó là **hallucination** |
| Model chỉ thấy **văn bản được đưa vào** | Không đưa vào thì nó không biết (ngày hôm nay, database của bạn, cuộc chat hôm qua) |
| Model chỉ **sinh ra văn bản** | Nó không tự chạy được gì. "Gọi tool" thực ra là viết ra một lời yêu cầu, code của bạn mới chạy |
| Mọi thứ đưa vào đều là văn bản như nhau | Nó không có ranh giới cứng giữa "lệnh" và "dữ liệu": gốc rễ của **prompt injection** |
| Việc sinh có yếu tố **lấy mẫu** | Hỏi hai lần có thể ra hai câu khác nhau |

## 2. Token

**Token** là mẩu văn bản nhỏ nhất model đọc và ghi. Token không phải từ, cũng không phải ký tự: một từ có thể là một hoặc nhiều token. Tiếng Việt thường tốn nhiều token hơn tiếng Anh cho cùng một nội dung.

**Tokenizer** là bộ cắt văn bản thành token. Nó có thể khác nhau giữa các thế hệ model, nên cùng một văn bản có thể đếm ra số khác nhau.

Token quan trọng vì nó là đơn vị của ba thứ: **tiền** (tính theo token vào và ra), **giới hạn** (context window, `max_tokens`) và **thời gian** (output sinh tuần tự từng token).

## 3. Context window và context

- **Context**: toàn bộ những gì model nhìn thấy trong một lần gọi, gồm định nghĩa tool, system prompt, lịch sử, tài liệu và câu hỏi. Phần model đang sinh ra cũng chiếm chỗ.
- **Context window**: kích thước tối đa của context, tính bằng token.

Hình dung context là **mặt bàn làm việc**: cái gì trên bàn thì thấy, bàn có giới hạn, bàn bừa thì làm kém đi dù chưa đầy. **Trọng số** (những gì model học khi huấn luyện) là kiến thức trong đầu: có sẵn, nhưng có thời hạn (**knowledge cutoff**) và không chứa dữ liệu riêng của bạn.

## 4. API, request, response

- **API**: cổng để chương trình này gọi chương trình kia. **Messages API** của Anthropic là địa chỉ `POST /v1/messages`.
- **HTTP**: giao thức vận chuyển. Một **request** đi, một **response** về, kèm **status code**: 2xx thành công, 4xx lỗi do bên gọi, 5xx lỗi do máy chủ.
- **JSON**: định dạng văn bản để mô tả dữ liệu có cấu trúc.
- **SDK**: thư viện bọc API cho dễ dùng (`pip install anthropic`). SDK lo ký request, retry, ghép stream.
- **API key**: chuỗi bí mật chứng minh bạn là ai. Ai có key là tiêu được tiền của bạn.

Request tối thiểu có ba trường:

```python
client.messages.create(
    model="claude-opus-5-5",      # model nào
    max_tokens=1000,               # trần số token được sinh ra
    messages=[{"role": "user", "content": "Xin chào"}],
)
```

Response trả về, rút gọn:

```json
{
  "role": "assistant",
  "content": [{"type": "text", "text": "Chào bạn!"}],
  "stop_reason": "end_turn",
  "usage": {"input_tokens": 10, "output_tokens": 6}
}
```

| Trường | Nghĩa |
|---|---|
| `content` | **Danh sách khối** (block), không phải một chuỗi. Các loại: `text`, `thinking`, `tool_use`... |
| `stop_reason` | Vì sao model dừng. Code phải rẽ nhánh theo trường này |
| `usage` | Số token đã dùng, căn cứ để tính tiền |

## 5. Role, turn, system prompt

- **`user`**: tin nhắn từ phía ứng dụng gửi vào (chữ khách gõ, tài liệu, kết quả tool).
- **`assistant`**: những gì model đã nói.
- **`system`**: chỉ dẫn của bạn, người xây ứng dụng: vai trò, quy tắc, giọng điệu.
- **Turn (lượt)**: một lần nói của một bên.

**Prompt** là toàn bộ văn bản bạn đưa vào để điều khiển model. **Prompt engineering** là viết phần chữ đó cho tốt; **context engineering** rộng hơn: quyết định cái gì được nằm trong context, khi nào, và cái gì phải bỏ ra.

## 6. Stateless: API không nhớ gì

Mỗi lần gọi là độc lập. "Hội thoại" tồn tại vì **ứng dụng của bạn gửi lại toàn bộ lịch sử** mỗi lần:

```
Lần 1 gửi: [user: "Tôi tên Bình"]
Lần 2 gửi: [user: "Tôi tên Bình", assistant: "Chào Bình", user: "Tôi tên gì?"]
```

Hệ quả: hội thoại càng dài, mỗi lượt càng tốn input (nên có **prompt caching**); bạn phải lưu lịch sử (nên lưu ở **server**); và ai sửa được lịch sử thì lái được model.

## 7. Từ một lần gọi tới agent

```
Một lần gọi   prompt → câu trả lời
     │  thêm: model được yêu cầu chạy hàm
Tool use      model viết yêu cầu → code chạy → gửi kết quả lại
     │  thêm: nhiều bước
     ├─ Workflow: CODE quyết định bước tiếp theo
     └─ Agent:    MODEL quyết định bước tiếp theo, lặp tới khi xong
```

- **Tool**: một hàm bạn mô tả cho model (tên, mô tả, schema đầu vào). Model *yêu cầu*, code *thực thi*.
- **Harness**: chương trình bao quanh model: gửi request, chạy tool, đếm vòng, kiểm tra quyền. Claude Code là một harness.
- **Agent = model + tool + vòng lặp + harness.**

## 8. Tất định và xác suất: trục xương sống của kỳ thi

| | Xác suất (thường đúng) | Tất định (luôn đúng) |
|---|---|---|
| Ví dụ | Prompt, classifier, LLM-as-judge | `if` trong code, hook, quyền database, schema được API cưỡng chế |
| Dùng cho | Hiểu ngôn ngữ, đánh giá, viết | Luật, tiền, bảo mật, định dạng |

Khi phân vân giữa hai đáp án, hãy hỏi: **"Việc này phải đúng mọi lần không?"** Nếu có, đáp án nằm ở cột bên phải.

## 9. Bốn câu hỏi giải hầu hết câu tình huống

1. Lỗi nằm ở **lớp nào**: input đưa vào, model, tool, hay code xử lý output?
2. Đáp án này sửa **nguyên nhân** hay chỉ **triệu chứng** (retry, model to hơn, "hãy cẩn thận")?
3. Có cách **đơn giản hơn** mà vẫn đạt yêu cầu không?
4. Điều bắt buộc đang được **cưỡng chế** hay chỉ được **đề nghị**?

## Tự kiểm tra

1. Vì sao hỏi Claude qua API "Hôm nay thứ mấy?" lại không đáng tin, còn trên Claude.ai thì được?
2. Khi model "gọi tool xoá file", ai thực sự xoá file?
3. Vì sao lượt thứ 50 của một hội thoại đắt hơn lượt thứ 2, dù câu hỏi ngắn như nhau?

<details><summary>Đáp án</summary>

1. API chỉ cho model những gì bạn gửi. Claude.ai đưa sẵn ngày tháng vào context, API thì không.
2. Code của bạn (harness). Model chỉ viết ra khối `tool_use`. Vì vậy bạn luôn có cơ hội chặn.
3. API không nhớ gì, nên lượt 50 phải gửi lại 49 lượt trước làm input.
</details>

Tiếp theo: [Bài 1: Agents và Workflows](01_agents_workflows.md)
