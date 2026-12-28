# Mảng 1: Agents và Workflows

> Chọn kiến trúc và runtime đơn giản nhất mà yêu cầu cho phép, cưỡng chế việc bắt buộc bằng code, và chẩn đoán agent hỏng bằng cách gọi tên pattern còn thiếu.

Thực hành: [lab_agents_workflows](../lab_agents_workflows/README.md). Bài này gom định nghĩa và bổ sung phần lab chưa nói kỹ.

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa | Đừng nhầm với |
|---|---|---|
| **Workflow** | Chuỗi bước (có thể gọi LLM) mà **code** quyết định thứ tự và nhánh | Agent: ở đó **model** quyết định |
| **Agent loop** | Vòng lặp: model chọn tool → harness chạy → trả kết quả → model chọn tiếp | Một lần gọi có tool |
| **Harness** | Chương trình chạy vòng lặp: gọi API, chạy tool, đếm vòng, áp quyền | Model |
| **Runtime** | **Nơi** agent chạy và tool được thực thi | Kiến trúc: là **cách** điều khiển |
| **Sandbox** | Môi trường cô lập, code bên trong không chạm được hệ thống ngoài | Phân quyền trong prompt |
| **Orchestrator / subagent** | Agent chính giao việc / agent phụ có context riêng, trả kết quả về | Một tool thường |
| **Hook** | Code của bạn được harness gọi tại một thời điểm cố định | Chỉ dẫn trong prompt |
| **Trace** | Bản ghi từng bước: gọi tool gì, input, output, `stop_reason` | Câu trả lời cuối |
| **Validation gate** | Kiểm tra bằng code giữa hai bước, không đạt thì không đi tiếp | Nhờ model tự kiểm tra |

## 2. Chọn kiến trúc

Hỏi theo thứ tự, dừng ở câu đầu tiên khớp:

1. Một lần gọi API có đủ không? → **Một lần gọi.**
2. Các bước và nhánh có biết trước không? Auditor có cần phát lại đúng lộ trình không? → **Workflow**, có validation giữa các bước.
3. Lộ trình thực sự không đoán được (điều tra mở, debug lạ)? → **Agent loop**, có giới hạn cứng.

Có thể lai: workflow bên ngoài, một bước bên trong là agent nhỏ bị giới hạn.

### Các mẫu workflow nên thuộc
| Mẫu | Cách chạy | Ví dụ |
|---|---|---|
| **Prompt chaining** | Output bước trước là input bước sau, có cổng kiểm tra | Trích dữ liệu → kiểm tra → viết thư |
| **Routing** | Phân loại rồi chuyển tới nhánh chuyên biệt | Ticket hoá đơn / kỹ thuật / khiếu nại |
| **Parallelization** | Chạy song song rồi gộp hoặc bỏ phiếu | Soát 5 điều khoản cùng lúc |
| **Orchestrator-workers** | Một LLM chia việc động cho các worker | Sửa code ở nhiều file chưa biết trước |
| **Evaluator-optimizer** | Một bên sinh, một bên chấm, lặp có giới hạn | Dịch rồi soát lại |

## 3. Chọn runtime

| Ràng buộc trong đề | Chọn |
|---|---|
| Thiếu người làm hạ tầng; phải cô lập code không tin cậy; phiên chạy dài | **Managed** (Claude Managed Agents: Anthropic chạy vòng lặp và sandbox) |
| Dữ liệu không được rời mạng; tool nội bộ tuỳ biến; cần kiểm soát từng vòng | **Tự host** |

Khi tự host có ba mức, từ ít tới nhiều thứ có sẵn:

- **Vòng lặp tay** trên Messages API: kiểm soát tối đa.
- **Tool Runner** trong SDK `anthropic`: SDK chạy vòng lặp cho các tool **bạn** định nghĩa.
- **Claude Agent SDK**: harness của Claude Code đóng thành thư viện, có sẵn tool đọc/sửa file, Bash, hook, subagent, permission.

**Tool Runner và Agent SDK là hai sản phẩm khác nhau.** Cả hai đều chạy trên máy của bạn.

Cách cấu hình quyền, hook, session và subagent trong Agent SDK: [bài 1b](01b_agent_sdk.md).

## 4. Vòng lặp đúng

- Tiếp tục khi `stop_reason == "tool_use"`: chạy **mọi** khối `tool_use`, trả **mọi** `tool_result` trong **một** user message.
- Kết thúc bình thường khi `end_turn`.
- Giới hạn cứng về số vòng, token hoặc tiền nằm trong **harness**.
- Không nhìn `content[0]` để đoán đã xong hay chưa: text thường đứng trước `tool_use`.

## 5. Hook

| Sự kiện | Khi nào | Exit 2 làm gì |
|---|---|---|
| `PreToolUse` | Trước khi tool chạy | **Chặn** lệnh gọi, stderr là lý do |
| `PostToolUse` | Sau khi tool đã chạy | Không ngăn được, chỉ đưa stderr cho Claude |
| `Stop` / `SubagentStop` | Khi định kết thúc | Không cho dừng, làm tiếp |
| `UserPromptSubmit` | Khi người dùng gửi prompt | Chặn prompt |
| `SessionStart` | Mở phiên | Không chặn được; hợp để nạp context |

- **Exit 0**: thành công, đọc JSON ở stdout nếu có. Im lặng nghĩa là "không có ý kiến", không phải "cho phép".
- **Exit 2**: chặn. Cách khác: exit 0 kèm JSON `permissionDecision: "deny"`.
- **Mã khác, gồm exit 1**: lỗi **không chặn**, tool vẫn chạy. Đây là bẫy hay gặp nhất.

> Ngoài phạm vi ghi chú gốc: tài liệu hiện hành có tuỳ chọn `"onFailure": "block"` để hook hỏng cũng chặn. Trong đề, trừ khi nhắc tới tuỳ chọn này, hãy coi exit 1 là không chặn.

## 6. Bảng chẩn đoán

| Triệu chứng trong trace | Pattern còn thiếu | Cách sửa sai hay gặp trong đáp án |
|---|---|---|
| Lặp cùng một lệnh gọi | Lỗi tool có thể hành động, theo dõi trạng thái, giới hạn vòng | Tăng max turns |
| Quên phát hiện trước | Memory ngoài context, nạp lại khi cần | "Hãy nhớ kỹ" |
| Context đầy output thô | Prune, compact, subagent trả tóm tắt | Cửa sổ lớn hơn |
| "Xong" mà không có bằng chứng | Xác minh ở harness (chạy test) | Giảm temperature |
| Subagent làm việc ngoài vai | Bớt tool (least privilege) | Dặn trong prompt |

## 7. Ví dụ giải đề

> *Công ty bảo hiểm duyệt bồi thường qua 5 bước cố định. Kiểm toán phải phát lại được từng quyết định. Đội đề xuất một agent có 12 tool. Bạn khuyên gì?*

<details><summary>Lời giải</summary>

**Workflow**, vì hai tín hiệu "bước cố định" và "phát lại". Agent có 12 tool cho lộ trình khác nhau mỗi lần. Đáp án kiểu "agent kèm log chi tiết" vẫn sai: log cho biết chuyện **đã** xảy ra, không khiến lộ trình lặp lại được.
</details>

## Tự kiểm tra
1. PostToolUse phát hiện agent vừa xoá nhầm bảng. Vì sao đặt kiểm tra ở đây là muộn?
2. Khi nào subagent giúp ích, khi nào chỉ tốn thêm tiền?
3. "Không bao giờ chuyển quá 10 triệu": đặt ở system prompt, PreToolUse hay review log?

<details><summary>Đáp án</summary>

1. Tool đã chạy xong. Muốn ngăn thì dùng PreToolUse, và tốt hơn nữa là credential không có quyền xoá.
2. Giúp khi công việc nhiễu (đọc nhiều, trả ít) hoặc độc lập nên chạy song song được. Tốn thêm khi việc nhỏ, hoặc subagent cần gần hết context của agent chính.
3. PreToolUse (hoặc kiểm tra ngay trong tool). Prompt chỉ đề nghị, log chỉ cho biết sau khi tiền đã đi.
</details>

Tiếp theo: [Mảng 1b: Claude Agent SDK](01b_agent_sdk.md)
