# Domain 2: Tích hợp production, độ tin cậy và grounding (20%)

> Domain nặng nhất. Ý chính: **phân loại trước, phản ứng sau**. Mỗi loại lỗi, mỗi nút thắt, mỗi giai đoạn retrieval có cách chữa riêng.

Nền cần có: [Foundations mảng 2](../../claude_certified_developer_foundations/theory/02_applications_integration.md), [mảng 6](../../claude_certified_developer_foundations/theory/06_prompt_context_engineering.md). Thực hành: [lab 2, 3, 4](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Backoff + jitter** | Chờ lâu dần giữa các lần thử, cộng phần ngẫu nhiên để các client không thử lại cùng lúc |
| **Circuit breaker** | "Cầu dao": lỗi liên tiếp quá ngưỡng thì ngừng gọi một lúc, rồi thử dò |
| **Graceful degradation** | Hỏng một phần thì phục vụ mức thấp hơn, thay vì sập hết |
| **Fallback** | Chuyển sang model, vùng hoặc nền tảng khác |
| **Backpressure** | Bên nhận quá tải báo ngược để bên gửi chậm lại |
| **Binding constraint** | Giới hạn chạm tới đầu tiên. Nới giới hạn khác không giúp gì |
| **Shadow / canary** | Chạy bản mới song song mà không dùng kết quả / cho một phần nhỏ người dùng thật |
| **Recall@k** | Tỷ lệ câu hỏi mà tài liệu đúng nằm trong k kết quả đầu |
| **Reranking** | Dùng model chính xác hơn để xếp lại danh sách ứng viên |

## 2. Reliability: rẽ nhánh theo loại lỗi

| Tín hiệu | Bản chất | Xử lý | Cách sai hay gặp |
|---|---|---|---|
| 429 `rate_limit_error` | Tạm thời | Theo `retry-after`, backoff + jitter, có trần | Thử lại ngay |
| 429 mã `enforced_spend_limit_reached` | Hết hạn mức chi tiêu tháng | Báo người; **retry vô ích** | Retry như 429 thường |
| 529 `overloaded_error` | Tạm thời | Backoff, rồi fallback | |
| 500, 504, timeout | Có thể tạm thời | Retry vài lần, có trần | Retry việc không idempotent |
| 400, 401, 403, 404, 413 | Request sai | Sửa request | Retry |
| 200 + `max_tokens` | Trần output thấp | Tăng `max_tokens` hoặc viết tiếp | Retry y nguyên |
| 200 + `refusal` | Model từ chối | Đường an toàn, hoặc fallback được thiết kế riêng cho refusal | Retry mù, coi là câu trả lời |
| 200 + `model_context_window_exceeded` | Context đầy | Cắt bớt context, compaction | Đổi model cùng cỡ cửa sổ |
| Lỗi giữa stream sau 200 | Tạm thời | Bỏ phần dở, gọi lại; SDK không tự retry trong stream | Coi 200 là xong |

SDK mặc định tự retry 2 lần. Bọc thêm vòng 5 lần bên ngoài là 15 request mỗi lần hỏng.

### Circuit breaker
```
CLOSED ──lỗi liên tiếp ≥ N──► OPEN ──hết thời gian chờ──► HALF-OPEN ──thử thành công──► CLOSED
                               ▲                              │
                               └──────────thử thất bại────────┘
```
Khi OPEN, trả ngay phương án suy giảm: câu trả lời từ cache, tính năng rút gọn, "đã nhận, sẽ trả lời sau", hoặc chuyển cho người.

### Fallback phải tương thích tính năng
Fallback chỉ dùng được nếu đích đến có những tính năng bạn đang dùng. Tại thời điểm viết (12/2026):

| Tính năng | Claude API | Amazon Bedrock | Vertex AI |
|---|---|---|---|
| Messages, tool use, prompt caching, citations | Có | Có | Có |
| Message Batches API của Anthropic | Có | Không | Không |
| Files API | Có | Không | Không |
| Code execution, programmatic tool calling | Có | Không | Không |
| Web search phía máy chủ | Có | Không | Bản cơ bản |

Cache không dùng chung giữa các model hay nền tảng, nên lần đầu chuyển sẽ đắt và chậm hơn. **Diễn tập fallback định kỳ**, đừng để lần chạy đầu tiên là lúc sự cố.

## 3. Scale và throughput

### Tìm ràng buộc trước
| Ràng buộc | Dấu hiệu | Cách nới |
|---|---|---|
| **RPM** (request/phút) | Nhiều request nhỏ | Gộp việc, chuyển batch |
| **ITPM** (token vào/phút) | Prompt dài | **Prompt caching**: token đọc từ cache không tính vào ITPM |
| **OTPM** (token ra/phút) | Output dài | Rút output, chuyển batch |
| **Ramp** (tăng quá nhanh) | 429 dù còn dưới hạn mức, mã `ramp_limit_exceeded` | Tăng tải dần |
| **Kinh tế batch** | Không ai chờ kết quả | Batches API: giảm 50%, hạn mức riêng, không bị giới hạn ramp |

Lập kế hoạch theo **token/phút ở giờ cao điểm**, không theo số request trung bình. Retry không tạo thêm dung lượng; nó cộng thêm tải.

### Hàng đợi và tenant
- Hàng đợi hấp thụ đỉnh tải. Hàng đợi phải **có giới hạn**: đầy thì từ chối sớm (backpressure), đừng nhận rồi để timeout.
- Mỗi tenant một hàng đợi và một quota, phục vụ xoay vòng. Hàng đợi chung để tenant lớn nhất chiếm hết chỗ.
- Tách việc tương tác và việc nền. Việc nền không được làm người dùng phải chờ.

## 4. MCP production và quản lý thay đổi

### Remote MCP
Chạy qua HTTP, uỷ quyền theo OAuth 2.1. MCP server đóng vai **resource server**.

| Quy tắc | Lý do |
|---|---|
| Kiểm tra token được cấp **cho đúng server này** (audience) | Token cấp cho dịch vụ khác không được dùng ở đây |
| **Không chuyển tiếp** token của client xuống API phía sau | API phía sau không biết ai thực sự gọi, mất kiểm soát và dấu vết |
| Quyền theo từng user, scope tối thiểu, xin thêm khi cần | Giảm blast radius |
| Token ở header `Authorization`, không ở URL | URL bị ghi log |

Cần gọi API phía sau thì server tự lấy token riêng cho API đó. OAuth này dành cho transport HTTP; stdio lấy credential từ môi trường.

### Phiên bản hoá tool
Thêm trường **tuỳ chọn** là an toàn. Đổi tên tool, thêm trường bắt buộc, đổi ý nghĩa trường là **breaking change**: phát hành tên mới song song, chuyển dần, rồi mới gỡ cái cũ. Mô tả tool cũng là prompt, sửa mô tả cũng phải chạy eval.

### Quy trình thay prompt hoặc model
1. Đánh phiên bản prompt trong git, **ghim** ID model.
2. Chạy regression suite trên bản mới; thử cả thay đổi phá vỡ của API (tham số bị bỏ, `stop_reason` mới).
3. Kiểm tra cấu hình tương đương trên từng nền tảng bạn dùng.
4. Shadow → canary → tăng dần theo phần trăm.
5. Rollback đã được **diễn tập**.

**Không đổi model và prompt cùng lúc.** Nếu buộc phải làm, eval từng thay đổi riêng.

**Gateway** gom xác thực, định tuyến, log vào một chỗ, đổi lại là thêm một điểm lỗi. Gateway phải chuyển nguyên header `anthropic-beta`, `anthropic-version`, thân lỗi, và không được giữ lại (buffer) stream.

## 5. Retrieval và grounding

### Chẩn đoán theo thứ tự
```
 nạp/chunking → embedding → search → reranking → generation
 "chunk đúng     "có trong top-50?"   "có trong     "có trong context
  có tồn tại?"                         top-5?"       mà vẫn sai?"
```
Dừng ở **giai đoạn đầu tiên** trả lời "không". Chỉ khi chunk đúng đã ở trong context mà câu trả lời vẫn sai thì mới sửa prompt.

| Hiện tượng | Giai đoạn | Cách chữa |
|---|---|---|
| Bảng bị cắt đôi, thiếu tiêu đề mục | Chunking | Cắt theo cấu trúc, chồng lấn, kèm ngữ cảnh tài liệu |
| Hỏi mã `E-4021`, trả về `E-4012` | Search | **Hybrid**: thêm lexical (BM25) |
| Chunk đúng ở hạng 30 | Reranking | Lấy nhiều ứng viên, rerank, giữ vài cái |
| Trả lời theo chính sách cũ | Dữ liệu | Cập nhật index, lọc theo ngày hiệu lực |
| "Đơn của tôi đang ở đâu?" | Sai công cụ | **Tool call** thời gian thực, không phải index |

### RAG hay agentic search?
| | RAG cổ điển | Agentic search |
|---|---|---|
| Cách làm | Tìm một lần rồi trả lời | Model tự tìm, đọc, tìm tiếp |
| Hợp với | Tra cứu nhiều, cần nhanh, rẻ | Nhiều bước, khám phá, dữ liệu mới đổi |
| Giá | Phải nuôi index | Chậm và tốn token hơn |

### Grounding
- **Trích nguồn** cho từng khẳng định. Tính năng citations đảm bảo con trỏ trỏ vào tài liệu bạn đưa, **không** đảm bảo khẳng định đúng. Citations không dùng chung được với structured outputs (lỗi 400).
- **Cho phép nói "không biết"** khi nguồn không có.
- **Tín hiệu độ tin cậy** nên dựa vào bằng chứng (điểm retrieval, số nguồn đồng thuận), không dựa vào việc model tự chấm.

## 6. Ví dụ giải đề

> *Hệ thống hỏi đáp gửi 200 request/phút, mỗi request 20.000 token vào, trong đó 18.000 là tài liệu giống nhau. Bị 429 về input token. Đội đề xuất tăng số lần retry. Bạn chọn gì?*

<details><summary>Lời giải</summary>

**Prompt caching cho 18.000 token chung.** Ràng buộc là ITPM, và token đọc từ cache không tính vào ITPM, nên tải giảm khoảng 10 lần. Retry thêm tải. Đổi sang batch sai vì có người đang chờ. Thêm hàng đợi chỉ dời nghẽn sang lúc khác.
</details>

## Tự kiểm tra
1. Đường fallback sang nền tảng khác luôn trả 400. Nguyên nhân dễ nhất?
2. 429 xuất hiện lúc 9 giờ sáng dù chỉ dùng 60% hạn mức. Vì sao?
3. MCP server nhận token của user rồi gửi thẳng tới API kế toán. Sai gì?
4. Vì sao recall quan trọng hơn precision ở bước tìm ứng viên?

<details><summary>Đáp án</summary>

1. Request dùng tính năng mà nền tảng đó không có. Kiểm tra bảng tương thích, có bản request rút gọn cho fallback.
2. Giới hạn tốc độ tăng tải. Tăng dần, làm nóng trước giờ cao điểm, hoặc chuyển việc nền sang batch.
3. Token passthrough. Server phải kiểm tra audience và tự lấy token riêng cho API kế toán.
4. Bước sau (reranking) loại được kết quả thừa, nhưng không bước nào khôi phục được chunk đã bỏ sót.
</details>

Tiếp theo: [Domain 3](03_observability.md)
