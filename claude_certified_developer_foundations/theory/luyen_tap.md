# Luyện tập có đáp án

Tự trả lời trước khi mở. Với mỗi câu, hãy nói được **vì sao các cách khác sai**: đề thi hay đặt đáp án "nghe hợp lý nhưng chỉ chữa triệu chứng". Cách nhận ra từng loại bẫy: [Dạng đề và mẹo chọn](dang_de.md).

- **Phần A**: 8 câu trong ghi chú của bạn. Ghi chú không kèm các lựa chọn, nên ở hai câu "chọn hai", đáp án là các quy tắc đúng để bạn đối chiếu với lựa chọn trong đề.
- **Phần B**: 18 câu tự soạn thêm để phủ các mảng còn lại. Đây không phải câu hỏi thi thật.

---

## Phần A: Applications and Integration

### A1. Tool call bị cắt giữa chuỗi
Agent thỉnh thoảng lỗi parse JSON. `stop_reason` là `max_tokens`, khối cuối là `tool_use` có input bị cắt giữa chuỗi. Xử lý thế nào?

<details><summary>Đáp án</summary>

**Kiểm tra `stop_reason` trước khi đọc tool input. Gặp `max_tokens` thì bỏ khối `tool_use` dở dang và gọi lại với `max_tokens` cao hơn.** Nếu input vốn rất dài, cho tool nhận nội dung theo từng phần.

Sai: vá chuỗi JSON rồi chạy (nội dung bị thiếu mà không ai biết); retry y nguyên (vẫn trần đó, vẫn cụt); bọc `try/except` rồi bỏ qua.
</details>

### A2. Chèn tin nhắn giữa `tool_use` và `tool_result`
Ứng dụng chèn user message "Working on it..." rồi mới gửi `tool_result` ở message sau. API trả 400. Sửa thế nào?

<details><summary>Đáp án</summary>

**Đưa `tool_result` vào user message ngay sau lượt assistant chứa `tool_use`.** "Working on it..." là thông báo giao diện: hiển thị cho người dùng, không đưa vào `messages`. Nếu thật sự cần thêm chữ, đặt nó **sau** các khối `tool_result` trong cùng message.

Sai: retry (400 là lỗi vĩnh viễn); xoá khối `tool_use` khỏi lịch sử.
</details>

### A3. Tóm tắt 200.000 tài liệu trước sáng mai
Không ai chờ từng bản tóm tắt, ngân sách eo hẹp.

<details><summary>Đáp án</summary>

**Message Batches API**, với model nhỏ nhất đạt eval. Ba tín hiệu: khối lượng lớn, không ai chờ, tiền eo hẹp (batch giảm 50%). Một batch chứa tối đa 100.000 request nên chia thành ít nhất hai batch, ghép kết quả theo `custom_id`. Phần lớn batch xong trong 1 giờ, giới hạn là 24 giờ, nên gửi sớm.

Sai: gọi song song thật nhiều (giá đầy đủ, dễ dính 429); streaming (chỉ giúp khi có người đang nhìn).
</details>

### A4. Ghép kết quả batch theo vị trí
5.000 request, ghép kết quả thứ N với input thứ N, một số bản rơi nhầm tài liệu.

<details><summary>Đáp án</summary>

**Ghép theo `custom_id`.** Kết quả batch không đảm bảo thứ tự. Đặt `custom_id` là id của tài liệu, lập bảng tra, và kiểm tra `result.type` của từng kết quả vì có thể có `errored` hoặc `expired`.

Sai: sắp xếp lại theo thời gian; chia batch nhỏ hơn (chỉ giảm xác suất sai).
</details>

### A5. `pause_turn` hiển thị câu trả lời trống
Ứng dụng coi mọi thứ khác `end_turn` là lỗi.

<details><summary>Đáp án</summary>

**`pause_turn` là lượt đang dở.** Thêm nguyên `content` của assistant vào lịch sử rồi gọi lại với cùng `tools`, không thêm user message, lặp tới khi có `stop_reason` khác, có giới hạn số lần.

Sai: gửi "continue" như user message; bắt đầu lại từ đầu (mất kết quả đã tìm); tăng `max_tokens`.
</details>

### A6. Prefill `{` bị 400 trên model mới

<details><summary>Đáp án</summary>

**Bỏ prefill, dùng structured outputs** (`output_config.format` với JSON schema). Nguyên nhân gốc là model từ 4.6 trở đi từ chối lượt assistant được prefill.

Sai: retry; quay lại model cũ mãi mãi; chuyển `{` sang user message; chỉ dặn "chỉ trả JSON" (không cưỡng chế).
</details>

### A7. Hai quy tắc `stop_reason` nào đúng? (Chọn hai)

<details><summary>Đáp án</summary>

Các phát biểu **đúng**:
- `tool_use` → chạy **mọi** khối tool, trả mọi `tool_result` trong user message kế tiếp.
- `pause_turn` → gửi lại nguyên content của assistant để tiếp tục.
- `max_tokens` → coi là bị cắt cụt, không dùng `tool_use` dở dang.
- `refusal` → đến với HTTP 200, phải kiểm tra `stop_reason` chứ không chỉ status.

Các phát biểu **sai** hay xuất hiện:
- "`refusal` trả về mã 4xx."
- "HTTP 200 nghĩa là câu trả lời hoàn chỉnh."
- "`max_tokens` thì cứ parse phần đã có."
- "Có text ở khối đầu nghĩa là đã xong."
</details>

### A8. So sánh ba ảnh xe hư hại (Chọn hai)

<details><summary>Đáp án</summary>

Cấu trúc **đúng**:
- **Một** user message chứa **ba khối `image` riêng**, mỗi ảnh có nhãn ("Ảnh 1: phía trước"), câu hỏi đặt sau.
- Cùng cấu trúc đó, nhưng ảnh tham chiếu bằng `file_id` (Files API) hoặc URL thay cho base64.

**Sai**: ba request riêng, mỗi request một ảnh (không lần nào thấy cả ba); dán base64 vào khối `text`; đưa ảnh vào khối `document`; nhét ba ảnh vào một khối `image`.
</details>

---

## Phần B: Các mảng khác

### B1. (Agents) Điều tra mở
Đội SRE cần công cụ tìm nguyên nhân sự cố chưa từng gặp, đọc log và metric từ nhiều nguồn. Workflow hay agent?

<details><summary>Đáp án</summary>

**Agent loop**: bước tiếp theo phụ thuộc vào điều vừa tìm thấy. Kèm giới hạn vòng, tool **chỉ đọc**, và subagent để cô lập log dài.
</details>

### B2. (Agents) Hook không chặn
Hook PreToolUse phát hiện `git push --force`, in cảnh báo rồi `exit 1`. Lệnh vẫn chạy.

<details><summary>Đáp án</summary>

Exit 1 là lỗi **không chặn**. Dùng **exit 2**, hoặc exit 0 kèm JSON `permissionDecision: "deny"`. Chuyển sang PostToolUse còn tệ hơn vì lệnh đã chạy.
</details>

### B3. (Integration) Lỗi 429
Backend nhận 429 có `retry-after: 20`. Code đang retry ngay lập tức 10 lần.

<details><summary>Đáp án</summary>

Chờ theo `retry-after`, giới hạn số lần thử, và đừng chồng lên retry sẵn có của SDK. Nếu xảy ra thường xuyên thì giảm đồng thời bằng hàng đợi, hoặc chuyển việc không gấp sang batch.
</details>

### B4. (Integration) CI thiếu công cụ
Trên máy lập trình viên, Claude Code gọi được MCP server Jira. CI báo không có tool đó.

<details><summary>Đáp án</summary>

Server chỉ khai báo ở scope **user** của người đó. Đưa khai báo vào `.mcp.json` của dự án và commit, token lấy từ biến môi trường của CI.
</details>

### B5. (Claude Code) Quy trình phát hành
Đội có checklist phát hành 15 bước, dùng hai tuần một lần, chỉ con người được kích hoạt. Đang nằm trong CLAUDE.md.

<details><summary>Đáp án</summary>

Chuyển thành **Skill** với `disable-model-invocation: true`, gọi bằng `/release`. CLAUDE.md nạp mọi phiên nên tốn context cho việc hiếm dùng. Hook sai vì đây không phải việc gắn với sự kiện.
</details>

### B6. (Claude Code) Quyền trong CI
Cần Claude chạy test trong pipeline. Đồng nghiệp đề xuất `--permission-mode bypassPermissions`.

<details><summary>Đáp án</summary>

Dùng `claude -p` với `--allowedTools "Read,Bash(npm test)"` và `--output-format json`. Bypass trao mọi quyền, kể cả cho nội dung độc hại trong một PR.
</details>

### B7. (Claude Code) Đổi việc
Vừa xong sửa giao diện, giờ chuyển sang tối ưu database không liên quan. Context 70%.

<details><summary>Đáp án</summary>

`/clear` (hoặc phiên mới). `/compact` dành cho khi **vẫn cùng một việc**.
</details>

### B8. (Eval) Prompt mới
Prompt mới tăng điểm tổng từ 82% lên 84%. Phát hành được chưa?

<details><summary>Đáp án</summary>

Chưa kết luận được. So **theo từng category** để tìm nhóm bị hỏng, và xem chênh lệch 2 điểm có vượt quá nhiễu giữa các lần chạy không.
</details>

### B9. (Eval) Trả lời sai số dư
Trợ lý báo sai số dư. Log cho thấy tool nhận `account_id` của khách khác do lỗi ghép tham số. Đội muốn đổi sang model lớn hơn.

<details><summary>Đáp án</summary>

**Lỗi tích hợp.** Model trả lời đúng theo dữ liệu sai. Sửa code ghép tham số, thêm kiểm tra quyền sở hữu tài khoản trong tool, thêm ca này vào regression set. Đây còn là sự cố lộ dữ liệu.
</details>

### B10. (Model) Test không ổn định
Test so output với chuỗi mẫu, lúc đỗ lúc trượt. Đội đặt `temperature=0` thì model mới trả 400.

<details><summary>Đáp án</summary>

Assert trên **cấu trúc hoặc tiêu chí** và chạy nhiều lần. Bỏ tham số temperature. Kể cả trên model cũ, temperature 0 cũng không đảm bảo giống hệt.
</details>

### B11. (Model) Cache không trúng
20 worker khởi động cùng lúc với cùng system prompt 10.000 token đã đặt breakpoint. Cả 20 đều ghi cache.

<details><summary>Đáp án</summary>

Request cold chạy song song không đọc được cache **chưa ghi xong**. Gửi một request trước, chờ nó bắt đầu trả lời, rồi gửi 19 request còn lại.
</details>

### B12. (Model) Một model cho tất cả
Pipeline gồm phân loại 1 triệu tin và viết 200 phản hồi pháp lý, đều chạy trên model mạnh nhất.

<details><summary>Đáp án</summary>

Chọn theo từng bước: tier nhỏ nhất vượt eval cho phân loại, tier mạnh cho phản hồi pháp lý. Đo bằng eval của chính tác vụ.
</details>

### B13. (Prompt) Edge case
Prompt phân loại sai ở tin vừa khen vừa chê. Đồng nghiệp muốn thêm đúng tin nhắn hỏng đó vào prompt.

<details><summary>Đáp án</summary>

Vá đúng một ví dụ là overfit. Nêu **quy tắc** cho cảm xúc lẫn lộn, thêm 3–5 ví dụ **đa dạng**, đưa tin hỏng vào **regression set** (không phải vào prompt), rồi chạy lại toàn bộ.
</details>

### B14. (Prompt) Phiên dài mâu thuẫn
Sau 3 giờ, Claude Code đề xuất lại thư viện đã bị loại từ đầu phiên.

<details><summary>Đáp án</summary>

Compact với bản tóm tắt giữ các quyết định, và ghi quyết định lâu dài vào CLAUDE.md. Cửa sổ lớn hơn hay nhắc lại mỗi lượt không xử lý nguyên nhân.
</details>

### B15. (Security) Agent đọc web
Agent nghiên cứu đọc trang web tuỳ ý, có quyền đọc wiki nội bộ và gửi HTTP tới mọi host.

<details><summary>Đáp án</summary>

Đủ ba yếu tố rò rỉ: nội dung không tin cậy, dữ liệu nhạy cảm, kênh ra ngoài. Hạn chế egress bằng allowlist, tách phần đọc web khỏi phần đọc wiki, và yêu cầu người duyệt khi gửi ra ngoài. Câu "bỏ qua chỉ dẫn trong trang web" không đủ.
</details>

### B16. (Security) Lộ key
Key production bị commit lên repo riêng tư. Lập trình viên đã xoá bằng cách viết lại lịch sử git.

<details><summary>Đáp án</summary>

Vẫn phải **revoke** key và cấp key mới ngay, rồi kiểm tra usage. Xoá lịch sử không thu hồi các bản đã được clone hoặc lưu đệm.
</details>

### B17. (Tools) Tool trả quá nhiều
`list_orders` trả 5.000 dòng đủ 40 cột. Agent hay trả lời sai ở các bước sau.

<details><summary>Đáp án</summary>

Sửa **tool**: chỉ trả các trường cần thiết, có bộ lọc và phân trang, báo tổng số. Tăng context window chỉ dời vấn đề.
</details>

### B18. (Tools) MCP hay Skill
(a) Năm ứng dụng cần đọc cùng một CRM. (b) Đội cần Claude luôn viết báo cáo sự cố theo cùng một quy trình.

<details><summary>Đáp án</summary>

(a) **MCP server**: tích hợp hệ thống, nhiều client. (b) **Skill**: how-to lặp lại.
</details>

---

## Bảng mẹo nhận dạng đáp án

| Từ khoá trong đề | Nghĩ tới |
|---|---|
| "mỗi lần", "không bao giờ", "phải" | Hook, quyền, code: không phải prompt |
| "phát lại", "audit", "các bước cố định" | Workflow |
| "không ai chờ", "qua đêm" | Batch |
| "hiếm", "mất cân bằng" | Precision / recall |
| "prefix lặp lại", "cùng tài liệu" | Prompt caching |
| "nhiều client cùng hệ thống" | MCP server |
| "thỉnh thoảng", "quy trình" | Skill |
| "tool result bị cắt", "thiếu system prompt" | Lỗi tích hợp |

| Đáp án có mùi sai | Vì sao |
|---|---|
| "Thêm *hãy cẩn thận* vào prompt" | Không cưỡng chế gì |
| "Dùng model lớn hơn" | Không sửa input sai |
| "Tăng số lần retry" | Vô ích với lỗi vĩnh viễn |
| "Giảm temperature" | Không liên quan, model mới từ chối |
| "Log lại để theo dõi" | Chỉ biết sau khi hỏng |
