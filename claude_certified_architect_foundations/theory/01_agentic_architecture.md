# Domain 1: Kiến trúc agent và điều phối (27%)

> Domain nặng nhất. Câu hỏi xoay quanh một ranh giới: việc gì để **model tự quyết**, việc gì phải do **code quyết**.

Nền cần có: [Developer Foundations mảng 1](../../claude_certified_developer_foundations/theory/01_agents_workflows.md). Thực hành: [lab 1, 2, 3](../lab_offline/README.md). Ba kịch bản có domain này: agent hỗ trợ khách hàng, nghiên cứu multi-agent, công cụ cho lập trình viên.

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Agentic loop** | Gọi model → chạy tool nó xin → trả kết quả → gọi lại, tới khi model xong việc |
| **`stop_reason`** | Trường cho biết vì sao model dừng ở lượt này |
| **Coordinator** | Agent trung tâm: chia việc, giao việc, gộp kết quả, xử lý lỗi |
| **Subagent** | Agent làm một phần việc trong context riêng |
| **Hub-and-spoke** | Mọi liên lạc đi qua coordinator, subagent không nói chuyện với nhau |
| **Prompt chaining** | Chuỗi bước cố định, output bước trước là input bước sau |
| **Dynamic decomposition** | Việc con được sinh ra dựa trên thứ vừa phát hiện |
| **Hook** | Code của bạn chạy tại một điểm cố định trong vòng lặp, ngoài model |
| **Prerequisite gate** | Cổng chặn tool B cho tới khi tool A đã thành công |
| **Fork session** | Tách nhánh hội thoại mới từ một điểm chung, bản gốc giữ nguyên |

## 2. Vòng lặp agent (1.1)

```
while True:
    r = gọi_model(messages)
    messages += [assistant: r.content]
    if r.stop_reason != "tool_use": break
    messages += [user: tool_result của MỌI tool vừa xin]
```

`tool_use` thì chạy tool và đi tiếp. `end_turn` thì xong. Các giá trị khác (như `max_tokens`) cũng làm dừng vòng, nhưng **không** có nghĩa là hoàn tất: phải xử lý riêng.

| Anti-pattern | Hỏng thế nào |
|---|---|
| Tìm chữ "xong", "hoàn tất" trong câu trả lời | Model viết "đã xong bước 1" là bị ngắt |
| Thấy có text là dừng | Một lượt có thể vừa có text vừa có `tool_use` |
| Trần số lượt là điều kiện dừng **chính** | Cắt ngang việc đang dở |

Trần số lượt vẫn nên có, với vai trò **lưới an toàn**. Chạm trần là lỗi cần báo, không phải kết quả.

**Model-driven và cây quyết định:** để model chọn tool tiếp theo khi đường đi phụ thuộc vào thứ tìm thấy. Viết chuỗi cố định khi đường đi đã biết trước.

## 3. Coordinator và subagent (1.2, 1.3)

### Subagent không biết gì ngoài prompt nó nhận
Nó không thấy hội thoại của coordinator, và không nhớ lần gọi trước. "Tổng hợp các phát hiện ở trên" là lời giao việc hỏng, vì không có "ở trên" nào.

Một lời giao việc tốt có: **mục tiêu**, **tiêu chí chất lượng**, **dữ liệu đã có** (đưa nguyên phát hiện, tách nội dung khỏi metadata như URL, tên tài liệu, số trang), **định dạng trả về**. Nêu đích đến, đừng liệt kê từng bước: kịch bản cứng làm subagent mất khả năng thích ứng.

### Coordinator quyết định những gì
| Quyết định | Đúng | Sai |
|---|---|---|
| Gọi ai? | Chọn theo độ phức tạp của câu hỏi | Luôn chạy đủ cả dây chuyền |
| Chia thế nào? | Mỗi agent một chủ đề con hoặc một loại nguồn | Hai agent cùng tìm một thứ |
| Chia đủ chưa? | Liệt kê các mảng của chủ đề rồi đối chiếu | Chia quá hẹp, bỏ sót cả mảng |
| Bao giờ dừng? | Xem bản tổng hợp, tìm lỗ hổng, giao thêm, tổng hợp lại | Nhận ngay bản đầu tiên |

**Dấu hiệu chia quá hẹp:** mọi subagent đều báo thành công mà báo cáo vẫn thiếu mảng. Lỗi nằm ở coordinator, đừng sửa agent phía sau.

### Song song thật sự
Coordinator phát **nhiều lệnh gọi subagent trong cùng một lượt trả lời**. Mỗi lượt một lệnh là tuần tự, dù prompt viết "hãy chạy song song". Chỉ song song các việc độc lập: bước tổng hợp vẫn phải đợi.

### Cấu hình trong Agent SDK
| Thành phần | Vai trò |
|---|---|
| `description` | Coordinator đọc để biết khi nào gọi agent này |
| `prompt` | System prompt của subagent |
| `tools` | Những tool nó được dùng |
| `allowedTools` của coordinator | Phải có tool sinh subagent |

> **Đề và sản phẩm khác nhau.** Exam guide gọi tool này là **`Task`** và nói `allowedTools` phải có `"Task"`. Khi thi, trả lời theo đó. Từ Claude Code 2.1.63 tool mang tên **`Agent`**; ví dụ trong tài liệu hiện tại đưa `"Agent"` vào `allowedTools` với nghĩa *tự động duyệt*. Bản mới còn cho subagent sinh subagent, trong khi đề giữ mô hình một cấp qua coordinator.

## 4. Cưỡng chế và bàn giao (1.4)

| Yêu cầu | Dùng |
|---|---|
| Sai là mất tiền, lộ dữ liệu, phạm luật | **Code**: hook, cổng tiên quyết |
| Văn phong, ưu tiên, mẹo xử lý | **Prompt** |

Prompt mạnh hơn làm tỷ lệ lỗi nhỏ đi nhưng không bao giờ về 0. Câu hỏi có chữ "phải", "luôn", "đảm bảo" đi với hậu quả tài chính thì đáp án là code.

**Khách hỏi nhiều việc một lúc:** tách thành từng mục → điều tra song song với context chung (cùng khách, cùng đơn) → **một** câu trả lời gộp.

**Bàn giao cho người:** nhân viên không thấy hội thoại, nên bản tóm tắt phải tự đứng được.
```json
{"customer_id": "KH-1", "root_cause": "bị tính tiền hai lần do cổng thanh toán timeout",
 "refund_amount": 800, "recommended_action": "duyệt hoàn 800 USD",
 "already_tried": ["xác minh khách", "đối chiếu giao dịch"]}
```

## 5. Hook trong Agent SDK (1.5)

| Hook | Lúc chạy | Việc điển hình |
|---|---|---|
| **PreToolUse** | Trước khi tool chạy | Chặn hoàn tiền trên 500 USD, chỉ sang escalate |
| **PostToolUse** | Sau khi tool chạy, trước khi model đọc | Chuẩn hoá ngày, mã trạng thái từ nhiều MCP server |

- Hook chặn nên trả **lý do và lối đi khác**. Chỉ nói "bị từ chối" thì model sẽ thử lại hoặc bế tắc.
- PostToolUse chạy khi hành động **đã xảy ra**, nên không dùng để ngăn được gì.

## 6. Chia nhỏ việc phức tạp (1.6)

| Công việc | Cách chia |
|---|---|
| Review có các mặt cố định | **Chuỗi cố định**: từng file một, rồi một lượt xuyên file |
| Điều tra mở: "vì sao chậm?" | **Động**: mỗi phát hiện sinh việc con tiếp theo |
| "Thêm test cho codebase cũ" | Vẽ bản đồ → tìm chỗ tác động lớn → kế hoạch ưu tiên, sửa dần khi lộ phụ thuộc |

PR lớn review một lượt thì sự chú ý bị loãng: file kỹ file sơ, nhận xét trái nhau. Cửa sổ context lớn hơn không chữa được.

## 7. Phiên làm việc: resume, fork, hay bắt đầu mới (1.7)

| Tình huống | Chọn |
|---|---|
| Context cũ phần lớn còn đúng | `claude --resume <tên>`, và **nói rõ file nào đã đổi** |
| Muốn so hai hướng từ cùng một phân tích | **Fork**: `fork_session` (SDK), `--resume <tên> --fork-session` (CLI) |
| Kết quả tool cũ đã lỗi thời nhiều | **Phiên mới** kèm bản tóm tắt có cấu trúc |

- Đặt tên phiên bằng `--name` hoặc `/rename`. `--continue` mở phiên gần nhất, không cần tên.
- Fork tách **hội thoại**, không tách file. Hai nhánh cùng sửa code thì cần thêm git worktree.
- Vì sao phiên mới đáng tin hơn khi dữ liệu cũ: kết quả tool cũ vẫn nằm trong context và model vẫn suy luận trên đó.

## 8. Ví dụ giải đề

> *Agent hoàn tiền có quy tắc "trên 500 USD phải có quản lý duyệt" ghi rõ trong system prompt. Kiểm toán thấy 0,8% ca vượt mức vẫn được hoàn. Làm gì?*

<details><summary>Lời giải</summary>

**Hook PreToolUse** đọc số tiền trong lệnh gọi `process_refund`, chặn khi vượt 500 và chỉ sang `escalate_to_human`. Viết prompt mạnh hơn hay thêm ví dụ chỉ kéo 0,8% xuống thấp hơn. PostToolUse thì tiền đã đi rồi. Kiểm toán hằng tuần là phát hiện, không phải ngăn chặn.
</details>

## Tự kiểm tra
1. Agent dừng giữa chừng, log cho thấy lượt cuối có câu "Để tôi kiểm tra đơn hàng". Lỗi ở đâu?
2. Subagent tổng hợp trả lời "tôi chưa nhận được tài liệu nào". Sửa gì?
3. Hôm qua agent phân tích 40 file, đêm qua đồng nghiệp sửa 3 file. Resume hay làm mới? Nếu 35 file bị sửa?

<details><summary>Đáp án</summary>

1. Vòng lặp coi "có text" là xong. Lượt đó có cả `tool_use`, phải dựa vào `stop_reason`.
2. Đưa toàn bộ phát hiện vào prompt của nó. Subagent không thừa hưởng context.
3. Ba file: resume và nêu tên 3 file để phân tích lại. Ba mươi lăm file: phiên mới kèm tóm tắt.
</details>

Tiếp theo: [Domain 2](02_tools_mcp.md)
