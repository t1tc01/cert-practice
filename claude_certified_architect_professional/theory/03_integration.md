# Domain 3: Tích hợp (21%)

> Domain nặng nhất. Ba câu hỏi lặp lại: Claude **chạm được** vào gì, **với tư cách ai**, và khi hỏng thì **có ai biết** không.

Nền cần có: [Architect Foundations domain 2](../../claude_certified_architect_foundations/theory/02_tools_mcp.md) và [Developer Professional domain 2](../../claude_certified_developer_professional/theory/02_integration_reliability.md). Thực hành: [lab 5, 6, 7](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Least privilege** | Chỉ cấp đúng quyền mà việc cần |
| **Minimal footprint** | Ít tool, ít dữ liệu, ít dấu vết nhất có thể |
| **Confused deputy** | Chương trình có quyền cao bị người quyền thấp lợi dụng làm hộ |
| **Tenant** | Một khách hàng dùng chung hệ thống với khách hàng khác |
| **Instrumentation** | Việc gắn đo đạc vào hệ thống |
| **Agentic search** | Model tự gọi tool tìm kiếm, đọc, tìm tiếp |
| **Contextual retrieval** | Thêm ngữ cảnh của tài liệu vào từng chunk trước khi lập index |
| **Hybrid retrieval** | Kết hợp tìm theo nghĩa (dense) và theo từ khoá (sparse, BM25) |
| **Progressive discovery** | Cho model thấy danh mục trước, chi tiết khi cần |
| **Idempotency key** | Khoá để bên nhận nhận ra yêu cầu lặp |

## 2. Quyền tối thiểu cho tool

Rà từng tool như rà quyền truy cập:

| Câu hỏi | Nếu "không" |
|---|---|
| Việc của agent này có cần nó? | **Gỡ** |
| Có cần toàn bộ khả năng của nó? | **Thu hẹp**: chỉ đọc, chỉ một bảng, chỉ vài trường |
| Có cần nạp định nghĩa mọi lúc? | **Thay cách truy cập**: tool search, Skill, CLI |

Tool thừa mà "dặn đừng dùng" vẫn là bề mặt tấn công, vẫn tốn token, vẫn bị gọi nhầm. SQL tự do hay mở URL bất kỳ thì thay bằng tool chuyên biệt.

## 3. Xác thực và phân quyền

| Lỗi trong thiết kế | Hậu quả | Cách chữa |
|---|---|---|
| Vai trò lấy từ lời người dùng hoặc tham số model điền | Leo thang quyền | Danh tính xác minh ở **server**, đưa vào tool ngoài tầm model |
| Agent dùng một tài khoản toàn quyền cho mọi người | Confused deputy | Tool áp **cùng luật** với hệ thống gốc, theo từng user |
| API key trong prompt hoặc tham số tool | Lộ qua câu trả lời, log | Giữ ở gateway hoặc trong phần cài đặt tool |
| Lọc tenant bằng câu dặn | Rò chéo tenant | Lọc ở truy vấn, `tenant_id` từ phiên đăng nhập |

Mỗi rủi ro phải ghép với một cơ chế **thi hành được**. "Dặn Claude không tiết lộ" không tính.

## 4. Nới đúng ràng buộc

Xác định thứ đang giới hạn: **độ chính xác** hay **độ trễ**? Bên kia còn dư bao nhiêu? Rồi mới chọn đòn bẩy.

| Bằng chứng | Đòn bẩy |
|---|---|
| Tài liệu đúng không lọt vào context | Tăng độ sâu retrieval, rerank |
| Tài liệu đúng có trong context mà vẫn sai | Prompt, tier, effort. **Không** phải retrieval |
| Thời gian chủ yếu là đọc prompt dài lặp lại | Cache |
| Thời gian chủ yếu là nhiều lần gọi nối tiếp | Chạy song song, gộp bước |
| Việc đơn giản chạy trên tier lớn | Hạ tier sau eval |

Chọn thay đổi nới được ràng buộc với **cái giá nhỏ nhất** cho bên kia, rồi xác nhận bằng eval.

## 5. Lỗ hổng quan sát

Hệ thống LLM hỏng bằng câu trả lời **trôi chảy mà sai**, nên dashboard lỗi, độ trễ, chi phí vẫn xanh.

| Sự cố không ai thấy | Monitor đáng lẽ bắt được |
|---|---|
| Subagent rơi việc | Đối soát số giao và số trả |
| Index ngừng cập nhật | Tuổi của index |
| Retrieval kém đi | Recall, precision trên tập có nhãn |
| Không lần ra subagent nào sai | Trace ID chung |
| Vài request cực đắt | Phân rã theo từng request, không chỉ số trung bình |
| Trả lời sai mà lịch sự | Tín hiệu kết quả: khách mở lại ticket, người sửa lại |

Đáp án đúng là monitor bắt **đúng cơ chế** vừa hỏng. "Thêm log" chung chung là đáp án nhiễu.

## 6. Chọn kiến trúc retrieval

| Dữ liệu | Kiến trúc |
|---|---|
| Lớn, ổn định, hỏi nhiều | **RAG** dựng sẵn index |
| Thay đổi liên tục, hoặc phải tìm nhiều bước | **Agentic search** qua tool tới nguồn thật |
| Nhỏ, có giới hạn, câu hỏi cần nhìn toàn bộ | **Đưa hết vào context**, kèm cache |

Bài viết contextual retrieval của Anthropic (2024) đặt mốc khoảng 200.000 token: nhỏ hơn thì có thể khỏi cần RAG.

**Khi đã chọn index:**
1. Cắt chunk theo **cấu trúc** tài liệu.
2. Thêm ngữ cảnh tài liệu vào mỗi chunk. Câu "phí tăng 3%" vô nghĩa nếu không biết của hợp đồng nào.
3. **Hybrid** khi câu hỏi có cả khái niệm lẫn mã chính xác.
4. Rerank, rồi giữ lại số ít.
5. **Đường lui** khi kết quả yếu hoặc rỗng: nói không tìm thấy, hỏi lại, hoặc chuyển người. Đừng cứ sinh câu trả lời.

Số liệu trong bài đó (model cũ, dùng để thấy xu hướng): tỷ lệ truy xuất trượt giảm 35% với contextual embeddings, 49% khi thêm contextual BM25, 67% khi thêm rerank.

## 7. Chọn cơ chế kết nối

| Cơ chế | Chọn khi | Giá phải trả |
|---|---|---|
| **MCP** | Cùng bộ tool phục vụ **nhiều** client | Thêm một tầng giao thức để vận hành và debug |
| **Gọi API trực tiếp / CLI** | Một sản phẩm, cần nhanh và kiểm soát | Phải viết lại cho client khác |
| **Bàn giao sang agent khác** | Việc con cần context, tool, trạng thái riêng | Thêm một chặng và thêm token |

Một client duy nhất mà dựng MCP server thường là thừa.

## 8. Nạp dần hay nạp hết

| Nạp hết từ đầu | Nạp dần |
|---|---|
| Input có giới hạn, đoán được kích thước | Kho lớn so với phần dùng |
| Tiền tố ổn định, cache được | Đổi theo từng request |
| Phải nhìn mọi thứ cùng lúc | Mỗi bước cần một mảnh |
| Không chịu được thêm lượt gọi | Chịu được vài lượt tra |

## 9. Độ tin cậy

**Đọc trace trước, chọn cơ chế sau.**

| Mẫu trong trace | Cơ chế | Đặt ở |
|---|---|---|
| 429, timeout, 5xx rải rác | Retry có trần, backoff + jitter, theo `retry-after` | Sát lời gọi API |
| Một dịch vụ chậm kéo sập cả luồng | Circuit breaker | Ranh giới dịch vụ |
| Đường chính mất hẳn | Fallback | Tầng điều phối |
| Side effect chạy hai lần | **Idempotency key** | Tool |

Có retry cộng với side effect là phải có idempotency key. Tăng timeout hay giảm số lần thử chỉ làm lỗi **hiếm đi**.

## 10. Ví dụ giải đề

> *Trợ lý nhân sự dùng một service account đọc được mọi hồ sơ. System prompt ghi: "Chỉ trả lời về hồ sơ của người đang hỏi." Rủi ro và cách chữa?*

<details><summary>Lời giải</summary>

**Confused deputy**: ai thuyết phục được model thì đọc được mọi hồ sơ. Đưa danh tính đã xác minh từ phiên đăng nhập vào tool, tool truy vấn với quyền của **chính người đó**. Lọc output bắt được vài mẫu nhưng để nguyên quyền thừa.
</details>

## Tự kiểm tra
1. Agent đọc báo cáo có thêm tool `delete_report` "để sau này dùng". Quyết định?
2. Recall retrieval 96%, câu trả lời vẫn sai 20%. Tăng số chunk không?
3. Kho 60 trang quy định, mỗi quý đổi một lần, câu hỏi thường phải đối chiếu nhiều mục. Kiến trúc nào?

<details><summary>Đáp án</summary>

1. Gỡ. Khi thật sự cần thì thêm lại, có lý do ghi lại.
2. Không. Tài liệu đúng đã tới nơi, lỗi nằm ở phía sinh câu trả lời.
3. Đưa hết vào context, kèm cache. Nhỏ, ổn định, cần nhìn toàn bộ.
</details>

Tiếp theo: [Domain 4](04_evaluation_optimization.md)
