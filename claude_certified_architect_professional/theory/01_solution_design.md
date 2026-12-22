# Domain 1: Thiết kế giải pháp và kiến trúc (18%)

> Kiến trúc sư không hỏi "Claude làm được không?" mà hỏi "sai thì ai chịu, có quay lại được không, và ràng buộc nào quyết định?".

Nền cần có: [Architect Foundations domain 1](../../claude_certified_architect_foundations/theory/01_agentic_architecture.md). Thực hành: [lab 1, 2, 3](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **System of record** | Hệ thống giữ bản dữ liệu chính thức, ví dụ CRM, sổ kế toán |
| **Reversibility** | Khả năng đảo ngược: làm sai thì có quay lại được không, tốn bao nhiêu |
| **Stakes** | Mức hệ trọng: sai thì thiệt hại lớn cỡ nào |
| **Accountability** | Ai phải giải trình cho kết quả |
| **Delegation boundary** | Ranh giới uỷ quyền: tới đâu thì model tự quyết |
| **Augmented LLM** | Một lần gọi model có thêm tool, retrieval hoặc bộ nhớ |
| **Workflow / agent** | Đường đi do code định sẵn / model tự chọn đường đi |
| **Deployment surface** | Nơi bạn gọi Claude: Anthropic API, Bedrock, Vertex AI, Foundry |
| **Agent runtime** | Thứ chạy vòng lặp agent, giữ trạng thái phiên và sandbox |
| **Binding constraint** | Ràng buộc chặt nhất, quyết định thiết kế |

## 2. Giao việc cho ai

| Bản chất của bước | Giao cho |
|---|---|
| Đọc, tóm tắt, soạn, phân loại ngôn ngữ | **Claude** |
| Quy tắc luôn phải đúng, tính tiền, trạng thái thời gian thực | **Hệ thống** (code, system of record) |
| Phán đoán khó, ngoại lệ, phê duyệt | **Người** |

Biện minh từng phân công bằng ba câu: đảo ngược được không, hệ trọng cỡ nào, ai giải trình.

**Bước hỗn hợp thì tách ra.** "Trả lời khiếu nại" là Claude soạn → code kiểm tra số tiền → người duyệt khi vượt hạn mức → hệ thống gửi. Giao nguyên cả bước cho Claude hoặc cho người đều là đáp án kém.

## 3. Soi một kiến trúc từ đầu tới cuối

Đi theo `input → xử lý → output → feedback`, và ở mỗi chặng hỏi: **tải tăng 10 lần thì hỏng ở đâu? Ai đó cố tình lừa thì hỏng ở đâu?** Đề hỏi thành phần hỏng **đầu tiên**.

| Dấu hiệu trong đề | Thành phần hỏng | Cách sửa |
|---|---|---|
| Trả lời tồn kho, trạng thái đơn từ index cập nhật ban đêm | Retrieval trên dữ liệu cũ | Tool gọi thẳng system of record |
| "System prompt dặn không cho nhân viên xem lương" | Kiểm soát truy cập nằm trong prompt | Lọc ở tầng dữ liệu theo danh tính |
| Model tính phí phạt | Quy tắc tất định chạy bằng xác suất | Chuyển phép tính sang code |
| Không ai xem khách phản hồi gì | Thiếu vòng feedback | Đưa kết quả thật vào eval |

Sửa **đúng thành phần đó**. Bọc thêm monitoring hay đổi model lớn hơn là né tránh.

## 4. Chọn pattern

| Pattern | Chọn khi | Ranh giới uỷ quyền |
|---|---|---|
| **Augmented LLM** | Một việc gọn, kiểm chứng được | Model quyết nội dung, không quyết quy trình |
| **Workflow** | Liệt kê trước được các bước; cần audit, dự đoán được | Code giữ đường đi |
| **Agent** | Không viết trước được đường đi **và** sai thì sửa được | Model giữ đường đi, trong giới hạn tool, ngân sách, điều kiện dừng |
| **Skills-based** | Nhiều đội dùng lại cùng một quy trình, cần quản trị và rollback | Quy trình nằm trong gói có phiên bản |

Chọn cái **đơn giản nhất** đáp ứng ràng buộc chặt nhất. "Yêu cầu còn mơ hồ" là lý do đi hỏi lại, không phải lý do chọn agent.

**Skill** nạp theo ba tầng: tên và mô tả (luôn có trong context, khoảng 100 token) → nội dung `SKILL.md` (khi được kích hoạt) → file và script kèm theo (khi cần). Skill nằm **trong** workflow hoặc agent, không thay thế chúng, và trên Messages API cần tool code execution.

## 5. Orchestrator và subagent

| | Subagent hỏng | Orchestrator hỏng |
|---|---|---|
| Hậu quả | Thiếu một phần | Mất cả lần chạy |
| Cách chống | Kiểm tra kết quả, retry, chuyển hướng, ghi rõ phần thiếu | **Checkpoint** trạng thái để chạy tiếp |

Một thiết kế đạt cần có:
- **Đối soát độ phủ**: số kết quả trả về bằng số việc đã giao. Thiếu bước này, 18/20 vẫn được viết thành "đã xong toàn bộ".
- **Quy tắc xử lý mâu thuẫn** giữa các subagent: giải quyết thế nào, khi nào đưa lên người.
- **Một trace ID chung** cho mọi agent.
- **Phê duyệt trước** bước không đảo ngược được.

## 6. Quyết định theo giá trị

1. Ước lượng tải: số lần gọi, token vào và ra, độ nhạy cảm.
2. **Loại** mọi phương án vượt trần chi phí hoặc SLA, dù hấp dẫn.
3. Trong số còn lại, chọn cái có **kết quả kinh doanh đo được** lớn nhất. Các trụ cột đề hay nêu: hiệu quả, chuyển đổi, năng suất, chi phí giải pháp, SLA hiệu năng.

Tiết kiệm bằng cách phân tier theo bước, cache, batch. Hai cực đều sai: "model tốt nhất ở mọi chỗ" và "cắt luôn phần tạo ra giá trị".

## 7. Nơi triển khai và runtime

**Ràng buộc cứng loại trước, sở thích xét sau.** Mỗi lựa chọn đều có cái giá, nên đáp án "không có trade-off" là sai.

| Nơi triển khai | Được | Mất |
|---|---|---|
| **Anthropic API** | Tính năng sớm nhất, đủ nhất | Dữ liệu xử lý ở phía Anthropic |
| **Bedrock, Vertex AI, Foundry** | Nằm trong cloud, hợp đồng, danh tính sẵn có của khách | Tính năng về chậm hoặc thiếu; tuỳ nền tảng |

| Runtime | Ai lo vòng lặp, trạng thái, sandbox | Hợp với |
|---|---|---|
| **Vòng lặp Messages API** | Bạn lo hết | Cần kiểm soát từng bước, tuân thủ chặt |
| **Agent SDK / Claude Code headless tự chạy** | SDK lo vòng lặp, bạn lo máy chủ | Agent làm việc với code và file, chạy trong hạ tầng của bạn |
| **Claude Managed Agents** (beta) | Anthropic lo; sandbox có thể đặt ở phía bạn | Việc dài, chạy nền, ít người vận hành |

### Ba thứ hay bị lẫn
| Khái niệm | Trả lời câu hỏi | Không trả lời |
|---|---|---|
| **Data residency** | Dữ liệu được xử lý và lưu **ở đâu**? | Giữ bao lâu |
| **Zero data retention (ZDR)** | Prompt và câu trả lời có bị **lưu lại** không? | Xử lý ở đâu |
| **Không dùng để huấn luyện** | Dữ liệu có vào tập train không? | Cả hai câu trên |

Chi tiết sản phẩm (12/2026):
- Tham số `inference_geo` của Anthropic API chỉ nhận `global` hoặc `us` (`us` tính giá 1,1 lần). Yêu cầu "phải ở EU" không đáp ứng được bằng tham số này. Trên Bedrock và Vertex, vùng đi theo endpoint.
- **Không thuộc phạm vi ZDR:** Batches, Files API, Agent Skills, MCP connector, programmatic tool calling, Managed Agents. Gọi chúng vẫn chạy, nhưng dữ liệu nằm ngoài cam kết.
- Vài model mới (dòng Fable 5, Mythos 5, Opus 5.6) đòi lưu 30 ngày, trừ khi tổ chức được duyệt riêng. Cam kết ZDR vì vậy loại cả **model**, không chỉ tính năng.

> **Đề và sản phẩm khác nhau.** Exam guide giả định runtime do Anthropic chạy không có trên cloud marketplace. Tài liệu Managed Agents hiện liệt kê cả Amazon Bedrock. Khi thi, đi theo dữ kiện trong đề; khi làm thật, tra bảng tính năng của từng nền tảng.

## 8. Ví dụ giải đề

> *Bệnh viện dùng agent tóm tắt hồ sơ 40 khoa, mỗi khoa một subagent. Báo cáo sáng nay ghi "đủ 40 khoa", nhưng khoa Nhi không có dữ liệu. Không có lỗi nào trong log. Sửa gì?*

<details><summary>Lời giải</summary>

Thêm **đối soát độ phủ** ở bước tổng hợp: so số kết quả với số khoa đã giao, thiếu thì retry rồi ghi rõ khoa bị thiếu. Đổi model lớn hơn hay thêm log chung chung không chạm tới lỗi: không bước nào kiểm tra phần vắng mặt.
</details>

## Tự kiểm tra
1. Đội đề xuất agent vì "chưa rõ quy trình duyệt vay gồm những bước nào". Bạn trả lời sao?
2. Khách đòi ZDR và muốn dùng Managed Agents. Vấn đề?
3. Chatbot trả lời "còn hàng" cho món đã hết từ sáng. Thành phần nào sai?

<details><summary>Đáp án</summary>

1. Đi khảo sát quy trình trước. Duyệt vay cần audit và khó đảo ngược, nghiêng về workflow có người duyệt.
2. Managed Agents lưu trạng thái phiên nên nằm ngoài ZDR. Dùng vòng lặp Messages API, hoặc làm rõ yêu cầu thật là gì.
3. Retrieval trên bản chụp cũ. Tồn kho phải lấy qua tool từ hệ thống kho.
</details>

Tiếp theo: [Domain 2](02_models_context.md)
