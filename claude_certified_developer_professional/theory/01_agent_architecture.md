# Domain 1: Kiến trúc agent nâng cao và điều phối (17%)

> Ở mức Foundations bạn chọn giữa workflow và agent. Ở mức Professional, hệ thống **đang chạy**: nó phải sống qua crash, deploy, đổi model, và bạn dùng số liệu để quyết định thay kiến trúc.

Nền cần có: [Foundations mảng 1](../../claude_certified_developer_foundations/theory/01_agents_workflows.md). Thực hành: [lab 1](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Supervisor / worker** | Một agent chia việc và tổng hợp; các agent khác làm từng phần |
| **Fan-out / fan-in** | Tách ra chạy song song / gom kết quả lại |
| **Handoff** | Lúc công việc và context chuyển từ agent này sang agent khác |
| **Context isolation** | Mỗi agent có cửa sổ context riêng, không thấy hội thoại của agent khác |
| **Durable execution** | Thực thi bền: process chết thì vẫn tiếp tục được, không làm lại từ đầu |
| **Checkpoint** | Bản lưu trạng thái tại ranh giới giữa hai bước |
| **Idempotent** | Làm hai lần cho cùng kết quả như làm một lần |
| **Side effect** | Tác động ra ngoài process: gửi email, trừ tiền, ghi database |
| **Compaction** | Thay các lượt cũ bằng một bản tóm tắt |
| **Context editing** | Xoá kết quả tool cũ khỏi context, không tóm tắt |

## 2. Điều phối multi-agent

### Khi nào tách agent?
| Tín hiệu | Quyết định |
|---|---|
| Subtask độc lập, mỗi cái đọc rất nhiều nhưng trả về ít | Tách worker, chạy song song |
| Subtask sau cần kết quả của subtask trước | Chạy tuần tự, có thể vẫn một agent |
| Một phần việc đọc nội dung lạ, phần khác giữ quyền nhạy cảm | Tách để **cách ly quyền** |
| Agent trả lời sai vì prompt mơ hồ | **Đừng thêm agent.** Sửa prompt |

Lợi ích gốc của việc tách là context gọn và blast radius nhỏ. Cái giá là token nhiều hơn và thêm điểm bàn giao để hỏng.

### Một lời giao việc đầy đủ
Worker không thấy hội thoại của supervisor. Thứ gì không viết ra thì worker không biết.

```
Mục tiêu:        tìm nguyên nhân đơn DH-7 bị tính tiền hai lần
Ràng buộc:       chỉ đọc; không liên hệ khách
Đã biết:         cổng thanh toán timeout lúc 10:02
Đầu ra:          {"nguyen_nhan": ..., "bang_chung": [id log], "do_chac": "cao|thấp"}
Dừng khi:        có bằng chứng, hoặc sau 10 lần gọi tool thì báo chưa tìm ra
```

### Ba lỗi giữa các agent
| Lỗi | Dấu hiệu | Cách chữa |
|---|---|---|
| **Mất context khi bàn giao** | Worker làm đúng một việc sai | Lời giao việc có cấu trúc |
| **Ghi đè trạng thái chung** | Kết quả lúc có lúc mất | Mỗi worker một vùng ghi, supervisor gộp |
| **Tin lời khẳng định** | Worker nói "test đã qua", thực tế chưa chạy | Đòi bằng chứng, supervisor tự kiểm tra |

**Người duyệt** đặt ở bước không đảo ngược được, và phải được **cưỡng chế ngoài model** (hook, harness). Supervisor "được dặn phải hỏi" không phải là cổng duyệt.

### Subagent và agent team trong Claude Code
Subagent chạy trong phiên của bạn và trả kết quả về cho agent chính. Agent team là chế độ thử nghiệm: mỗi thành viên là một phiên Claude đầy đủ, nhắn trực tiếp cho nhau qua danh sách việc chung, tốn token hơn. Cả hai mặc định **không** thấy lịch sử hội thoại của bên giao việc.

## 3. Thực thi bền và quản lý trạng thái

Có ba loại trạng thái, đừng trộn:

| Trạng thái | Lưu gì | Sống bao lâu |
|---|---|---|
| **Session transcript** | Toàn bộ message để resume hội thoại | Một phiên |
| **Checkpoint** | Bước nào đã xong, kết quả trung gian | Một lần chạy |
| **Memory store** | Sự kiện, sở thích, bài học | Nhiều phiên |

### Khe hở mà checkpoint không che được
```
  gửi email ──► [CRASH] ──► ghi checkpoint "đã gửi"
```
Khi resume, checkpoint nói "chưa gửi", nên email được gửi lần hai. Checkpoint một mình **không đủ**: tool có side effect phải idempotent. Cách làm là gửi kèm khoá suy ra từ `(mã lần chạy, tên bước)`, để lần resume tạo lại đúng khoá cũ và hệ thống nhận bỏ qua lần trùng. Khoá ngẫu nhiên sinh mới mỗi lần thì vô dụng.

### File checkpoint của Claude Code
`/rewind` hoàn tác được chỉnh sửa do **tool sửa file** của Claude thực hiện. Nó không hoàn tác file chỉ bị Bash thay đổi, phần lớn chỉnh sửa của subagent, hay bất cứ thứ gì đã ra ngoài (email, API, database). Nó không thay thế git.

### Đổi phiên bản model giữa chừng
Phiên cũ mang theo tóm tắt và memory do model cũ viết. Coi chúng là **dữ liệu cần kiểm tra lại**, và thử resume các phiên thật trên model mới trước khi chuyển hẳn. Khối thinking của model cũ có thể không đọc được trên model mới.

## 4. Chọn kiến trúc bằng số liệu production

| Trace cho thấy | Hành động |
|---|---|
| Khoảng 95% lần chạy đi đúng một đường | Chuyển thành **workflow**: rẻ, nhanh, dễ test |
| Code rẽ nhánh phình ra, vẫn hỏng ở ca hiếm | Trao đoạn đó cho **agent** kèm guardrail |
| Chỉ một bước khó đoán | **Lai**: workflow bao ngoài, agent ở một bước |

So bằng bốn số: **cost per success** (không phải cost per request), độ trễ **p95**, tỷ lệ lỗi, và **độ biến thiên** giữa các lần chạy cùng input.

**Chuẩn hoá:** cả công ty dùng một harness và vài pattern có sẵn, để eval, tracing và guardrail được viết một lần. Chọn framework **sau** khi dữ liệu lỗi cho biết bạn thiếu gì.

## 5. Context và memory cho agent chạy dài

Chọn công cụ **mất ít thông tin nhất** mà vẫn đủ:

| Vấn đề | Công cụ | Đánh đổi |
|---|---|---|
| Kết quả tool cũ chiếm chỗ, đọc lại được | **Context editing** (`clear_tool_uses_20250919`) | Mất kết quả cũ; làm hỏng cache từ điểm xoá |
| Hội thoại dài, cần mạch chính | **Compaction** | Mất chi tiết nhỏ |
| Sự kiện cần qua nhiều phiên | **Memory tool** | Bạn tự lưu trữ, phải chặn path traversal |
| Hàng trăm định nghĩa tool | **Tool search** với `defer_loading: true` | Thêm một bước tìm |
| Kết quả trung gian khổng lồ | **Programmatic tool calling** | Chỉ output cuối của code vào context |
| Việc đọc nhiều, trả ít | **Subagent** | Tốn thêm token tổng |

- Context editing làm mất cache, nên đặt `clear_at_least` để mỗi lần xoá đủ nhiều cho đáng.
- Con số, trích dẫn, mã đơn mà nhiệm vụ phải dẫn lại thì giữ **nguyên văn** ngoài bản tóm tắt.

### Đổi chỉ dẫn giữa chừng mà không phá cache
Cache khớp theo tiền tố, thứ tự `tools → system → messages`. Sửa `system` ở lượt 40 là tính tiền lại toàn bộ 40 lượt.

```
SAI:   sửa system prompt        → mất cache system + messages
SAI:   thêm/bớt tool trong tools → mất toàn bộ cache
ĐÚNG:  nối thêm {"role": "system", "content": "..."} vào cuối messages
```
Message `system` giữa hội thoại có trên các model gần đây (Opus 4.8 trở lên, Sonnet 5.5 trở lên, Haiku 5.5; Sonnet 5 thì không). Nó cũng an toàn hơn việc nhét chỉ dẫn vào user message, vì người dùng không giả mạo được.

## 6. Ví dụ giải đề

> *Agent hoàn tiền chạy 20 phút, có checkpoint sau mỗi bước. Sau một lần deploy, vài khách nhận hoàn tiền hai lần. Sửa thế nào?*

<details><summary>Lời giải</summary>

Process bị tắt sau khi gọi hoàn tiền nhưng trước khi ghi checkpoint. **Làm cho tool hoàn tiền idempotent** với khoá ổn định theo lần chạy và bước. "Checkpoint thường xuyên hơn" chỉ thu nhỏ khe hở. "Replay từ đầu" làm nặng thêm. "Dặn model kiểm tra trước khi hoàn" là xác suất.
</details>

## Tự kiểm tra
1. Supervisor nhận từ worker 40.000 token transcript. Sai ở đâu?
2. 97% trace của agent đi cùng một chuỗi 4 tool. Bạn làm gì với 3% còn lại?
3. Agent có 300 tool MCP, chọn sai tool và tốn token. Bước đầu tiên?

<details><summary>Đáp án</summary>

1. Worker phải trả kết quả gọn có cấu trúc; nhận cả transcript là mất lợi ích cách ly context.
2. Chuyển đường chính thành workflow, định tuyến 3% khác thường sang agent hoặc người. So cost per success trước và sau.
3. Tool search với `defer_loading`, giữ vài tool hay dùng ở trạng thái nạp sẵn. Thêm agent hay viết prompt dài hơn không giải quyết gốc.
</details>

Tiếp theo: [Domain 2](02_integration_reliability.md)
