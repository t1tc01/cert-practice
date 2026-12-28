# Đề thi thử: 60 câu tiếng Việt

> Làm trọn đề như thi thật, rồi dùng bảng cuối trang để biết phải ôn lại bài nào.

Các tình huống ở đây là **tự soạn**, bám theo những ý mà hai bộ câu hỏi đã phân tích trong [Dạng đề](dang_de.md) hay kiểm tra. Đây không phải bản dịch và không phải câu hỏi thi thật.

- 53 câu chọn một, 7 câu ghi rõ **Chọn hai**. Câu chọn hai phải đúng cả hai mới tính điểm.
- Các chủ đề được trộn lẫn. Tên chủ đề nằm trong đáp án để không lộ gợi ý.
- Chia ba phần, mỗi phần 20 câu. Ghi câu trả lời ra giấy, xong một phần mới mở đáp án.
- Câu nào đoán thì đánh dấu lại, kể cả khi đoán đúng.

---

## Phần 1: câu 1 đến 20

### Câu 1

Hook `PreToolUse` có matcher `send_invoice` không ghi log lần nào, dù agent đã gọi tool đó nhiều lần. Tool nằm trong MCP server đăng ký với khoá `billing`. Cách sửa trực tiếp nhất là gì?

- **A.** Đặt `on_failure="block"` cho matcher, để hook không chạy thì lệnh bị chặn.
- **B.** Đổi matcher thành `mcp__billing__send_invoice`, tên đầy đủ của tool.
- **C.** Chuyển hook sang `PostToolUse`, vì tool của MCP chỉ báo về sau khi chạy xong.
- **D.** Đổi matcher thành `billing`, khoá đăng ký của MCP server chứa tool.

<details><summary>Đáp án</summary>

**B.** Tool MCP mang tên `mcp__<server>__<tool>`, và matcher dạng chữ đơn giản được so đúng nguyên tên.

Bẫy: `on_failure` chỉ có tác dụng khi hook **đã chạy** mà hỏng.

Chủ đề: Quyền và hook
</details>

### Câu 2

Trợ lý du lịch gặp hai lỗi. Tool đặt phòng đôi khi nhận số khách là "hai" thay vì `2`. Bản tóm tắt cuối, được code khác parse, đôi khi thiếu trường. **Chọn hai** thay đổi bảo đảm cả hai.

- **A.** Đặt `output_config.format` với schema của tool đặt phòng.
- **B.** Thêm một bước gọi Claude nữa để sửa bản tóm tắt trước khi parse.
- **C.** Thêm `input_examples` gồm vài lệnh gọi đúng vào định nghĩa tool.
- **D.** Đặt `strict: true` trên định nghĩa tool đặt phòng.
- **E.** Đặt `output_config.format` với JSON schema cho bản tóm tắt cuối.

<details><summary>Đáp án</summary>

**D và E.** `strict` ép **tham số tool**, còn `output_config.format` ép **câu trả lời cuối**. Hai chỗ khác nhau và bật cùng lúc được.

Bẫy: `input_examples` giúp model đúng thường xuyên hơn chứ không bảo đảm.

Chủ đề: Schema
</details>

### Câu 3

Chatbot của phòng gym chỉ gửi tin nhắn mới nhất trong `messages`, kèm mã cuộc trò chuyện ở `metadata.user_id`. Khách than bot hỏi lại mục tiêu tập mà họ vừa nói. Cách sửa trực tiếp nhất là gì?

- **A.** Lưu các lượt ở backend, và gửi đủ lượt user lẫn assistant trong mỗi request.
- **B.** Dùng cùng một API key cho cả cuộc trò chuyện, để API nối các request với nhau.
- **C.** Chuyển mã cuộc trò chuyện sang system prompt, để model tra lại các lượt trước.
- **D.** Dặn model tóm tắt mục tiêu của khách ở cuối mỗi câu trả lời để nhớ lâu hơn.

<details><summary>Đáp án</summary>

**A.** Messages API không giữ trạng thái. Thứ gì không có trong request thì model không biết.

Bẫy: `metadata.user_id` chỉ giúp phát hiện lạm dụng, không nối hội thoại.

Chủ đề: Hội thoại và stop_reason
</details>

### Câu 4

Khi hệ thống kho quá tải, tool tra tồn kho trả về danh sách rỗng. Agent liền báo khách là sản phẩm đã hết hàng. Tool nên trả về gì?

- **A.** Danh sách rỗng như cũ, kèm lời dặn trong system prompt rằng rỗng có thể là lỗi.
- **B.** Danh sách rỗng, nhưng chỉ sau khi hàm xử lý đã tự thử lại năm lần có backoff.
- **C.** `tool_result` với `is_error: true` và nội dung "Kho quá tải, chưa rõ tồn kho, thử lại sau".
- **D.** `tool_result` với `is_error: true` và nội dung "E-5031", để log ngắn gọn và dễ thống kê.

<details><summary>Đáp án</summary>

**C.** Model chỉ biết những gì tool nói. Lỗi phải được báo là lỗi, bằng lời model hiểu và hành động được.

Bẫy: Mã lỗi trần cho biết có lỗi nhưng không cho biết phải làm gì.

Chủ đề: Vòng lặp và lỗi tool
</details>

### Câu 5

App chấm thi gửi thẳng qua `output_config.format` một schema có `"diem": {"type": "number", "minimum": 0, "maximum": 10}` và mọi request đều trả 400. Điểm vẫn bắt buộc nằm trong khoảng 0 đến 10. Nên làm gì?

- **A.** Giữ schema và gửi lại có backoff, vì schema lớn cần thời gian để xử lý.
- **B.** Bỏ `minimum` và `maximum` khỏi schema, rồi kiểm tra khoảng điểm trong code.
- **C.** Chuyển schema vào system prompt, và bỏ structured outputs khỏi request.
- **D.** Đổi `diem` thành chuỗi với `pattern` dùng lookahead để giới hạn khoảng điểm.

<details><summary>Đáp án</summary>

**B.** Structured outputs không hỗ trợ ràng buộc số. Hình dạng để schema lo, giá trị để code kiểm tra.

Bẫy: Regex có lookahead cũng không được hỗ trợ. Bỏ structured outputs là mất luôn phần đang bảo đảm được.

Chủ đề: Schema
</details>

### Câu 6

Tool `mcp__shop__refund` phải bị chặn khi số tiền trên 2 triệu đồng. Đội viết kiểm tra trong `can_use_tool`, nhưng log cho thấy callback chưa bao giờ chạy với tool này. Options có `allowed_tools=["mcp__shop__refund"]`. Cách sửa nào chắc chắn nhất?

- **A.** Ghi hạn mức 2 triệu vào system prompt và mô tả tool, kèm một ví dụ bị từ chối.
- **B.** Chuyển kiểm tra vào hook `PostToolUse` khớp với tool này, báo quản lý khi vượt mức.
- **C.** Giữ callback và đặt `on_failure="block"`, để lệnh bị chặn khi callback không chạy.
- **D.** Chuyển kiểm tra vào hook `PreToolUse` khớp với tool này, trả `deny` khi vượt mức.

<details><summary>Đáp án</summary>

**D.** Tool ghi trong `allowed_tools` được duyệt trước khi tới `can_use_tool`. Hook `PreToolUse` chạy trước mọi bước duyệt nên không bị bỏ qua.

Bẫy: `PostToolUse` chạy khi tiền đã hoàn. `on_failure` là tuỳ chọn của hook, không phải của callback.

Chủ đề: Quyền và hook
</details>

### Câu 7

Phòng kế toán xử lý 300 hoá đơn mỗi ngày qua bốn bước không đổi: trích trường, kiểm tra thuế, khớp hợp đồng, ghi sổ. Kiểm toán đòi chứng minh rằng bước khớp hợp đồng luôn chạy trước khi ghi sổ. Thiết kế nào phù hợp nhất?

- **A.** Code gọi bốn bước theo thứ tự cố định, và chỉ ghi sổ khi bước khớp hợp đồng trả về kết quả đạt.
- **B.** Một agent có tool cho cả bốn bước, với system prompt liệt kê thứ tự bắt buộc và một ví dụ mẫu.
- **C.** Một agent tự chọn bước kế tiếp, và một agent thứ hai đọc lại log mỗi tối để tìm hoá đơn sai thứ tự.
- **D.** Bốn subagent chạy song song, mỗi con một bước, rồi agent chính tổng hợp và ghi sổ một lần.

<details><summary>Đáp án</summary>

**A.** Các bước biết trước và thứ tự là bắt buộc, nên để code giữ thứ tự. Đây là workflow nối chuỗi có cổng kiểm tra.

Bẫy: System prompt chỉ là đề nghị. Đọc lại log mỗi tối thì sổ đã ghi rồi.

Chủ đề: Kiến trúc
</details>

### Câu 8

Cùng một script phục vụ hai nơi: lập trình viên gõ lệnh và chờ kết quả, và job đêm xử lý 800 file để sáng mai xem. Job đêm chiếm gần hết chi phí. Thay đổi nào giảm chi phí nhiều nhất mà không làm chậm người dùng lệnh?

- **A.** Chuyển mọi request sang Message Batches API, để tất cả đều được giảm giá.
- **B.** Giảm `max_tokens` cho cả hai nơi, để mỗi request tốn ít output hơn.
- **C.** Chuyển job đêm sang Message Batches API, giữ streaming cho người gõ lệnh.
- **D.** Chạy 800 request của job đêm song song, để job xong sớm hơn vào ban đêm.

<details><summary>Đáp án</summary>

**C.** Batch giảm 50% nhưng bất đồng bộ, nên chỉ hợp với phần không ai ngồi chờ.

Bẫy: Chuyển tất cả thì người gõ lệnh có thể phải chờ tới hàng giờ. Chạy song song nhanh hơn nhưng giá không đổi.

Chủ đề: Chi phí
</details>

### Câu 9

Endpoint web tạo báo cáo mất tám phút. Proxy của công ty ngắt kết nối im lặng quá năm phút. Người dùng muốn đóng trang rồi quay lại lấy báo cáo sau. Thiết kế nào phù hợp nhất?

- **A.** Tăng thời gian chờ của proxy lên mười lăm phút, và giữ nguyên endpoint hiện tại.
- **B.** Trả `202` kèm mã công việc, worker nền chạy, client hỏi trạng thái.
- **C.** Cho trình duyệt tự gửi lại request mỗi khi bị ngắt, tới khi một lần thành công.
- **D.** Stream thẳng câu trả lời của Claude về trình duyệt, để kết nối luôn có dữ liệu.

<details><summary>Đáp án</summary>

**B.** Việc dài phải tách khỏi vòng đời của một request web thì người dùng mới đóng trang được.

Bẫy: Streaming giải quyết được proxy, nhưng trang vẫn phải mở. Gửi lại request là chạy lại từ đầu và trả tiền thêm.

Chủ đề: Streaming
</details>

### Câu 10

Hook `PreToolUse` hỏi dịch vụ hạn mức trước mỗi lệnh chuyển khoản. Khi dịch vụ đó sập, hook ném lỗi, log có `hook_callback_failed`, nhưng tiền vẫn được chuyển. Thay đổi nào khắc phục trực tiếp nhất?

- **A.** Thêm hook `PostToolUse` cảnh báo mỗi khi có chuyển khoản chưa được duyệt.
- **B.** Tăng thời gian chờ của hook, để dịch vụ hạn mức kịp phản hồi.
- **C.** Thử lại dịch vụ hạn mức ba lần có backoff trước khi hook ném lỗi.
- **D.** Đặt `on_failure="block"` trên `HookMatcher`, để hook hỏng thì lệnh bị chặn.

<details><summary>Đáp án</summary>

**D.** Mặc định hook lỗi thì hành động vẫn đi tiếp. Hook dùng để gác cổng phải chặn khi chính nó hỏng.

Bẫy: Retry chỉ giảm số lần xảy ra. Dịch vụ sập lâu hơn ba lần thử thì tiền vẫn đi.

Chủ đề: Quyền và hook
</details>

### Câu 11

Tính năng dịch mô tả sản phẩm dùng một lần gọi API và đạt 96% trên bộ eval, trong khi yêu cầu là 95%. Trưởng nhóm đề xuất thêm một orchestrator và hai agent soát lỗi trước khi ra mắt. Nên làm gì?

- **A.** Thêm orchestrator ngay bây giờ, vì sửa kiến trúc sau khi ra mắt sẽ tốn kém hơn nhiều.
- **B.** Thêm một agent soát lỗi thay vì hai, để cân bằng giữa chất lượng và chi phí vận hành.
- **C.** Ra mắt với một lần gọi, và chỉ thêm bước khi eval cho thấy một thiếu sót cụ thể.
- **D.** Chuyển sang một agent tự quyết định khi nào bản dịch đủ tốt, và bỏ bộ eval hiện tại.

<details><summary>Đáp án</summary>

**C.** Thiết kế đơn giản nhất đạt yêu cầu là thiết kế đúng. Thêm thành phần phải dựa trên số đo.

Bẫy: "Dung hoà" bằng một agent vẫn là thêm chi phí mà chưa có lý do.

Chủ đề: Kiến trúc
</details>

### Câu 12

Tool đặt cọc giữ chỗ bị timeout, model gọi lại, và khách bị trừ tiền hai lần. Cổng thanh toán chỉ trừ một lần cho các request có cùng key. Cách nào ngăn trừ trùng chắc chắn nhất?

- **A.** Đánh dấu tool bằng `idempotentHint: true`, để SDK bỏ qua các lần gọi trùng.
- **B.** Thêm tham số key vào schema, và dặn model tạo một giá trị riêng cho mỗi đơn.
- **C.** Tăng thời gian chờ của tool, để cổng thanh toán luôn kịp trả kết quả.
- **D.** Backend tạo key khi khách bấm xác nhận, và dùng lại ở mọi lần thử.

<details><summary>Đáp án</summary>

**D.** Key phải gắn với **ý định** của khách và do code giữ, thì mọi lần thử mới dùng chung một key.

Bẫy: Model gọi lại có thể sinh key khác, và cổng thanh toán coi đó là đơn mới. `idempotentHint` chỉ là thông tin mô tả.

Chủ đề: Tool use
</details>

### Câu 13

Một tổng đài nhận ba loại câu hỏi, mỗi loại có quy trình riêng. Prompt chung ngày càng dài, và mỗi lần sửa cho loại này thì loại kia trả lời tệ đi. Mẫu thiết kế nào phù hợp nhất?

- **A.** Chạy cả ba prompt song song cho mỗi câu hỏi, rồi lấy câu trả lời đầy đủ nhất.
- **B.** Giữ prompt chung và chuyển sang model lớn hơn, để nó theo được nhiều quy tắc cùng lúc.
- **C.** Phân loại câu hỏi trước, rồi chuyển sang prompt và bộ tool viết riêng cho loại đó.
- **D.** Nối ba prompt thành một chuỗi, để mọi câu hỏi lần lượt đi qua cả ba quy trình.

<details><summary>Đáp án</summary>

**C.** Các loại đầu vào tách bạch và cần xử lý khác nhau là dấu hiệu của **routing**. Sửa một nhánh không ảnh hưởng nhánh khác.

Bẫy: Chạy song song tốn gấp ba mà hai phần ba kết quả là sai quy trình.

Chủ đề: Kiến trúc
</details>

### Câu 14

`.claude/settings.json` đã commit có hook chặn lộ khoá bí mật. Trên máy một lập trình viên hook không chạy, vì `.claude/settings.local.json` của người đó có `"disableAllHooks": true`. Cách khôi phục trực tiếp nhất là gì?

- **A.** Ghi quy tắc về khoá bí mật vào `CLAUDE.md` để thay cho hook.
- **B.** Thêm `"disableAllHooks": false` vào `.claude/settings.json` đã commit.
- **C.** Xoá dòng `disableAllHooks` khỏi `.claude/settings.local.json` của người đó.
- **D.** Chép định nghĩa hook sang `.claude/settings.local.json` của người đó.

<details><summary>Đáp án</summary>

**C.** Settings local có ưu tiên cao hơn settings của dự án, nên phải gỡ ngay ở local.

Bẫy: Đặt `false` ở file dự án vẫn thua giá trị ở local. Chép hook sang local thì hook đó cũng bị tắt.

Chủ đề: Claude Code
</details>

### Câu 15

Nhân viên chi nhánh chỉ được xem tồn kho của chi nhánh mình. Trace cho thấy model đôi khi truyền `branch_id` của nơi khác vào tool tra cứu. Cách nào ngăn chắc chắn nhất?

- **A.** Hook `PreToolUse` ghi đè `branch_id` bằng giá trị lấy từ phiên đăng nhập.
- **B.** Hook `UserPromptSubmit` chèn `branch_id` đúng vào đầu mỗi tin nhắn của nhân viên.
- **C.** Hook `PreToolUse` trả `ask`, để nhân viên xác nhận `branch_id` trước mỗi lần tra.
- **D.** Hook `PreToolUse` ghi đè `branch_id` bằng giá trị nhân viên nêu trong câu hỏi.

<details><summary>Đáp án</summary>

**A.** Giá trị quyết định quyền truy cập phải do **code** lấy từ nguồn tin cậy, qua `updatedInput`.

Bẫy: Câu hỏi là do nhân viên gõ, nên họ ghi chi nhánh nào cũng được. Chèn vào prompt thì model vẫn có thể truyền sai.

Chủ đề: Quyền và hook
</details>

### Câu 16

Bảng theo dõi chi phí cộng `usage.output_tokens` của **mọi** event `message_delta` trong một luồng. Với những luồng có nhiều `message_delta`, số liệu cao hơn hoá đơn. Nên sửa thế nào?

- **A.** Đếm ký tự của các `text_delta` rồi chia bốn, vì cách này không bị trùng.
- **B.** Chia tổng cho số event `message_delta`, vì các event báo số gần bằng nhau.
- **C.** Lấy giá trị ở `message_delta` cuối cùng, vì con số này đã là cộng dồn.
- **D.** Lấy giá trị ở `message_start`, vì nó báo trước tổng số token của lượt.

<details><summary>Đáp án</summary>

**C.** `usage` trong `message_delta` là số **cộng dồn** tới thời điểm đó, cộng thêm lần nữa là tính trùng.

Bẫy: Ở `message_start`, `output_tokens` gần như bằng 0 vì model chưa viết gì.

Chủ đề: Streaming
</details>

### Câu 17

Một công ty logistics yêu cầu lệnh phải chạy và file phải được lưu trên máy chủ nội bộ. Đội không muốn tự host tiến trình chạy vòng lặp agent, và chấp nhận để nội dung tool cùng lịch sử phiên đi qua Anthropic. Lựa chọn nào phù hợp nhất?

- **A.** Messages API với vòng lặp tool do đội tự viết và chạy trên máy chủ công ty.
- **B.** Managed Agents với self-hosted sandbox chạy trên máy chủ của công ty.
- **C.** Agent SDK chạy trên máy chủ công ty, transcript ghi vào ổ đĩa nội bộ.
- **D.** Managed Agents với sandbox của Anthropic, và mã hoá file trước khi tải lên.

<details><summary>Đáp án</summary>

**B.** Tách hai câu hỏi: **vòng lặp** ở đâu và **lệnh, file** chạy ở đâu. Ở đây vòng lặp để Anthropic lo, còn sandbox ở nhà.

Bẫy: Agent SDK và vòng lặp tự viết đều giữ dữ liệu ở nhà, nhưng đội phải tự host vòng lặp. Chọn chúng khi lịch sử phiên cũng không được lưu ở Anthropic.

Chủ đề: Kiến trúc
</details>

### Câu 18

Subagent `thuat-ngu` có `description` là "Hỗ trợ ngôn ngữ". Agent chính hiếm khi giao việc cho nó. Những lần được giao, báo cáo lại thiếu nguồn của từng thuật ngữ. **Chọn hai** thay đổi khắc phục trực tiếp nhất.

- **A.** Bỏ trường `tools` của subagent, để nó thừa hưởng mọi tool của agent chính.
- **B.** Tăng `maxTurns` của subagent, để nó có thêm lượt tìm nguồn cho từng thuật ngữ.
- **C.** Thêm vào `prompt` của subagent yêu cầu mỗi thuật ngữ phải kèm tên nguồn.
- **D.** Viết lại `description`: tra và chuẩn hoá thuật ngữ, dùng khi văn bản có từ chuyên ngành.
- **E.** Thêm yêu cầu kèm nguồn vào system prompt của agent chính, nơi đặt mọi quy tắc.

<details><summary>Đáp án</summary>

**C và D.** Hai lỗi, hai chỗ sửa: `description` quyết định **khi nào** được giao, `prompt` quyết định **luôn làm thế nào**.

Bẫy: Luật đặt ở agent chính không tới được subagent.

Chủ đề: Subagent
</details>

### Câu 19

App bất động sản dùng `client.messages.parse()` với một Pydantic model. Trường `kich_thuoc` khai báo là `dict`. Các trường khác đúng hết, riêng trường này luôn là object rỗng dù tin đăng có ghi kích thước. Cách sửa trực tiếp nhất là gì?

- **A.** Thay `dict` bằng một model lồng nhau có sẵn các trường `dai`, `rong`, `cao`.
- **B.** Thêm mô tả cho `kich_thuoc`, liệt kê các khoá mong muốn kèm đơn vị đo.
- **C.** Tăng `max_tokens`, để model có đủ chỗ điền các khoá bên trong object.
- **D.** Dặn trong system prompt rằng kích thước là thông tin bắt buộc phải điền.

<details><summary>Đáp án</summary>

**A.** `dict` không khai báo khoá nào, nên schema gửi đi là một object rỗng và model chỉ trả về được `{}`.

Bẫy: Mô tả có hay tới đâu thì schema vẫn không cho phép thêm khoá.

Chủ đề: Schema
</details>

### Câu 20

Một trợ lý dùng web search phía server. Đôi khi response có `stop_reason` là `pause_turn` và người dùng thấy câu trả lời trống. App nên làm gì?

- **A.** Gửi lại request ban đầu sau vài giây, vì lượt này coi như đã thất bại.
- **B.** Thêm nguyên `content` của assistant vào lịch sử rồi gọi lại.
- **C.** Tăng `max_tokens` rồi gửi lại, vì lượt này dừng do hết chỗ viết.
- **D.** Thêm user message "hãy tiếp tục" rồi gọi lại, bỏ phần `content` đang dở.

<details><summary>Đáp án</summary>

**B.** `pause_turn` nghĩa là lượt còn **dang dở**. Gửi lại nguyên trạng để model đi tiếp.

Bẫy: Bắt đầu lại từ đầu thì mất hết kết quả tìm kiếm đã có.

Chủ đề: Hội thoại và stop_reason
</details>

## Phần 2: câu 21 đến 40

### Câu 21

Quản lý kho phàn nàn danh sách hàng đôi khi dừng giữa chừng mà vẫn hiện dấu "xong". Code đánh dấu xong khi kết nối đóng. Trace của những lần đó không có `message_delta` lẫn `message_stop`. Cách sửa trực tiếp nhất là gì?

- **A.** Tăng `max_tokens`, để danh sách dài không còn bị cắt trước khi viết hết.
- **B.** Chỉ đánh dấu xong khi thấy `message_stop`; thiếu nó thì gửi lại.
- **C.** Đánh dấu xong khi thấy `content_block_stop`, vì lúc đó khối text đã đóng.
- **D.** Dặn model viết chữ "HẾT" ở cuối danh sách, và đánh dấu xong khi thấy chữ đó.

<details><summary>Đáp án</summary>

**B.** Không có `message_stop` nghĩa là luồng bị **đứt**, chưa phải model đã viết xong.

Bẫy: Chạm `max_tokens` thì vẫn có `message_delta` và `message_stop`. Trace ở đây không có, nên trần output không phải nguyên nhân.

Chủ đề: Streaming
</details>

### Câu 22

Một server chat phục vụ nhiều khách và dùng `continue_conversation=True` cho mọi tin nhắn. Đôi khi khách A nhận câu trả lời nhắc tới đơn hàng của khách B. Cách sửa trực tiếp nhất là gì?

- **A.** Lưu `session_id` theo từng khách và truyền nó vào `resume` ở tin nhắn kế tiếp.
- **B.** Ghi tên khách vào đầu mỗi tin nhắn, để model biết đang nói chuyện với ai.
- **C.** Giữ `continue_conversation=True` và thêm `fork_session=True` để tách từng khách.
- **D.** Dùng hook `PreCompact` lưu transcript của từng khách ra một file riêng.

<details><summary>Đáp án</summary>

**A.** `continue_conversation` mở session **gần nhất** trong thư mục, và với nhiều khách thì đó thường là của người khác.

Bẫy: Fork từ nhầm session thì bản sao vẫn chứa hội thoại của khách khác.

Chủ đề: Session
</details>

### Câu 23

App gửi user message có `content` gồm khối text "Kết quả đây:" rồi mới tới khối `tool_result`. API trả 400, báo `tool_use` không có `tool_result` ngay sau. Cách sửa trực tiếp nhất là gì?

- **A.** Xoá khối `tool_use` khỏi lượt assistant, để không còn gì cần ghép cặp.
- **B.** Tách khối text thành một user message riêng, gửi trước message chứa `tool_result`.
- **C.** Đặt `tool_result` lên đầu `content`, và để khối text đứng sau nó.
- **D.** Gửi lại request có backoff, vì kết quả tool có thể tới chậm hơn dự kiến.

<details><summary>Đáp án</summary>

**C.** Trong message trả kết quả, mọi `tool_result` phải đứng trước chữ.

Bẫy: Chèn thêm một message vào giữa càng làm `tool_result` xa `tool_use` hơn. Lỗi 400 thì retry vô ích.

Chủ đề: Tool use
</details>

### Câu 24

Dịch vụ xét học bổng tải ba loại file lên Files API và đưa tất cả vào khối `document`. PDF chạy tốt, còn ảnh PNG và file `.docx` luôn trả 400. **Chọn hai** thay đổi khắc phục trực tiếp nhất.

- **A.** Tăng số lần retry và thời gian backoff cho các request trả 400.
- **B.** Chuyển file `.docx` sang PDF hoặc text trước khi gửi.
- **C.** Chờ vài giây sau khi tải lên, để file xử lý xong rồi mới tham chiếu.
- **D.** Tham chiếu ảnh PNG bằng khối `image` thay vì khối `document`.
- **E.** Gửi file `.docx` dạng base64 trong khối `document` thay vì dùng `file_id`.

<details><summary>Đáp án</summary>

**B và D.** Loại khối phải khớp với loại file, và `document` không nhận `.docx`.

Bẫy: Đổi cách gửi (base64 hay `file_id`) không đổi được định dạng. Lỗi 400 lặp lại là do request sai.

Chủ đề: File và ảnh
</details>

### Câu 25

Ba subagent song song viết ba chương của một hợp đồng. Chương sau phụ thuộc định nghĩa ở chương trước, và bản ghép có nhiều điều khoản mâu thuẫn. Cách sửa nào phù hợp nhất?

- **A.** Dặn mỗi subagent giữ chương của mình nhất quán với hai chương còn lại.
- **B.** Chuyển cả ba subagent sang model lớn hơn để viết chặt chẽ hơn.
- **C.** Để một agent viết lần lượt cả ba chương trong cùng một context.
- **D.** Thêm subagent thứ tư đọc bản ghép và liệt kê các điều khoản mâu thuẫn.

<details><summary>Đáp án</summary>

**C.** Việc phụ thuộc nhau thì không nên chia song song. Gộp lại là sửa đúng gốc.

Bẫy: Không subagent nào thấy hai chương kia, nên lời dặn nhất quán không thể thực hiện được.

Chủ đề: Subagent
</details>

### Câu 26

Tool `tinh_phi_ship` cần hạng thành viên do `tra_khach` trả về, nhưng model hay gọi cả hai trong cùng một response và tính sai phí. Đội muốn mỗi response có nhiều nhất một lệnh gọi tool. Cấu hình nào đúng?

- **A.** `tool_choice={"type": "any"}` để model chọn đúng một tool cần thiết
- **B.** `tool_choice={"type": "none"}` ở mọi request sau request đầu tiên
- **C.** `disable_parallel_tool_use=True` ở cấp request, cạnh `max_tokens`
- **D.** `tool_choice={"type": "auto", "disable_parallel_tool_use": True}`

<details><summary>Đáp án</summary>

**D.** Tuỳ chọn này nằm **trong** `tool_choice`. Với `auto`, model gọi nhiều nhất một tool và vẫn được trả lời bằng chữ.

Bẫy: `none` tắt hẳn việc gọi tool. `any` bắt buộc gọi tool nhưng không giới hạn số lượng, và các model mới như Opus 5.6 trả 400 với nó.

Chủ đề: Tool use
</details>

### Câu 27

Yêu cầu của tính năng tóm tắt hồ sơ ghi: "tóm tắt phải chính xác và nhanh". Đội có 400 hồ sơ kèm bản tóm tắt chuẩn do chuyên viên viết. Tiêu chí nghiệm thu nào tốt nhất?

- **A.** Chuyên viên xem thử năm hồ sơ do đội kỹ thuật chọn và đồng ý rằng bản tóm tắt dùng được.
- **B.** Bản tóm tắt được đánh giá là chính xác và nhanh hơn rõ rệt so với cách làm thủ công.
- **C.** Model tự chấm độ chính xác của mình từ 1 đến 10, và điểm trung bình đạt từ 9 trở lên.
- **D.** Trên 400 hồ sơ, 95% bản tóm tắt đủ ý bắt buộc và 95% request xong trong 8 giây.

<details><summary>Đáp án</summary>

**D.** Tiêu chí tốt có tập dữ liệu, ngưỡng và cách đo, nên ai chạy cũng ra cùng kết luận.

Bẫy: Năm hồ sơ do chính đội chọn thì không đại diện cho 400 hồ sơ.

Chủ đề: Quy trình phát triển
</details>

### Câu 28

App đặt sân cầu lông dùng streaming. Với mỗi event `input_json_delta`, code gọi `json.loads` trên `partial_json` rồi đặt sân. Phần chữ hiện đúng, nhưng hầu hết lệnh đặt sân báo lỗi parse. Cách sửa trực tiếp nhất là gì?

- **A.** Đọc `input` ngay ở event `content_block_start`, vì lúc đó JSON chưa bị chia nhỏ.
- **B.** Bật `strict: true` cho tool đặt sân, để mỗi mảnh nhận được đều là JSON hợp lệ.
- **C.** Nối các mảnh `partial_json` của từng khối, và parse sau event `content_block_stop`.
- **D.** Bỏ qua các mảnh parse lỗi, và đặt sân bằng mảnh đầu tiên parse thành công.

<details><summary>Đáp án</summary>

**C.** Mỗi `partial_json` là một mẩu của chuỗi JSON. Chỉ khi khối đóng lại mới có chuỗi đầy đủ.

Bẫy: `strict` lo cho input **hoàn chỉnh** khớp schema, không đổi cách nó được truyền đi. Ở `content_block_start`, `input` luôn rỗng.

Chủ đề: Streaming
</details>

### Câu 29

Trợ lý phòng khám thú y chạy trên Claude Opus 5 và dùng `tool_choice` ép gọi tool `ghi_benh_an` ở mọi lượt. Bản ghi luôn đầy đủ, nhưng chủ nuôi nhận tin nhắn trống, dù prompt đã dặn viết lời nhắn trước. Cách sửa trực tiếp nhất là gì?

- **A.** Nhắc lại yêu cầu viết lời nhắn ở cuối mô tả của tool `ghi_benh_an`.
- **B.** Đặt `tool_choice` là `auto`, dặn viết lời nhắn rồi gọi tool, và kiểm tra có `tool_use`.
- **C.** Tăng `max_tokens`, để response có đủ chỗ cho cả lời nhắn và tham số tool.
- **D.** Bật `strict: true` cho tool, để model tuân thủ cả schema lẫn lời dặn.

<details><summary>Đáp án</summary>

**B.** Khi bị ép gọi tool, response đi thẳng vào `tool_use` nên không có lời nhắn. Với `auto`, model có thể quên gọi tool, vì vậy code phải kiểm tra.

Bẫy: Prompt đã dặn rồi, dặn thêm ở mô tả không đổi được gì. Các model mới như Opus 5.6 còn trả 400 khi bị ép tool.

Chủ đề: Tool use
</details>

### Câu 30

App học ngoại ngữ đọc trực tiếp luồng SSE và lưu bài giảng vào database khi luồng kết thúc. Có hai loại bài bị cụt. Loại một có event `error` với `overloaded_error` giữa luồng. Loại hai có đủ `message_stop`, nhưng `stop_reason` là `max_tokens`. **Chọn hai** thay đổi khắc phục trực tiếp nhất.

- **A.** Coi event `error` trong luồng là thất bại, và gửi lại có backoff.
- **B.** Để SDK tự gửi lại, vì nó tự động retry mọi lỗi kể cả lỗi giữa luồng.
- **C.** Chỉ lưu khi HTTP status là 200, vì status cho biết request có thành công hay không.
- **D.** Đọc `stop_reason` trước khi lưu; nếu là `max_tokens` thì tăng trần hoặc xin viết tiếp.
- **E.** Bỏ qua event `error`, vì nội dung đã nhận trước đó vẫn đúng.

<details><summary>Đáp án</summary>

**A và D.** Hai kiểu cụt có hai nguyên nhân: lỗi giữa luồng và chạm trần output.

Bẫy: HTTP 200 chỉ nói luồng đã **mở**. Nếu dùng SDK, lỗi giữa luồng hiện ra dưới dạng exception, và SDK không tự retry nó.

Chủ đề: Streaming
</details>

### Câu 31

Wrapper gửi lại mọi request lỗi năm lần, mỗi lần cách nhau một giây. Log có hai kiểu: tài liệu quá dài luôn trả 400, và giờ cao điểm hay gặp 529 rồi bỏ cuộc. Thay đổi nào khắc phục trực tiếp nhất?

- **A.** Dùng backoff tăng dần cho mọi lỗi, gồm cả 400, để wrapper đơn giản và nhất quán.
- **B.** Tăng số lần thử lên mười cho mọi lỗi, để vượt qua được cả giờ cao điểm.
- **C.** Chuyển sang model khác sau lần thử thứ năm, bất kể request hỏng vì lý do gì.
- **D.** Với 400 thì dừng để sửa request, với 529 thì retry có backoff tăng dần.

<details><summary>Đáp án</summary>

**D.** 400 là lỗi vĩnh viễn, còn 529 là lỗi tạm thời. Hai loại cần hai cách xử lý.

Bẫy: Backoff cho 400 chỉ khiến người dùng chờ lâu hơn để nhận cùng một lỗi.

Chủ đề: Lỗi và retry
</details>

### Câu 32

Agent chuyển đổi 150 file cấu hình trong một phiên dài. Sau mỗi `compact_boundary`, nó làm lại vài file đã xong. Thay đổi nào khắc phục trực tiếp nhất?

- **A.** Hạ ngưỡng compact, để việc tóm tắt diễn ra thường xuyên hơn với ít nội dung hơn.
- **B.** Dùng hook `PreCompact` lưu toàn bộ transcript, để không chi tiết nào bị mất khi tóm tắt.
- **C.** Chuyển sang model có context lớn hơn, để phiên chạm ngưỡng tóm tắt muộn hơn.
- **D.** Cho agent ghi checklist trên đĩa sau mỗi file, và đọc lại trước file kế.

<details><summary>Đáp án</summary>

**D.** Compact đổi hội thoại nhưng không đổi đĩa. Tiến độ phải nằm ở nơi agent đọc lại được.

Bẫy: Bản lưu của `PreCompact` nằm ngoài context, nên agent không biết tới nó.

Chủ đề: Session
</details>

### Câu 33

App tư vấn đọc `content[0].text` của mọi response HTTP 200. Vài request có `stop_reason` là `refusal`, và app sập hoặc hiện nội dung vô nghĩa. Nên sửa thế nào?

- **A.** Đọc `stop_reason` trước `content`, và xử lý riêng `refusal`.
- **B.** Bọc phần đọc `content` trong `try/except` và hiện chuỗi rỗng khi có lỗi.
- **C.** Gửi lại request có backoff, vì `refusal` là lỗi tạm thời phía máy chủ.
- **D.** Kiểm tra HTTP status kỹ hơn, vì `refusal` luôn đi kèm mã 4xx.

<details><summary>Đáp án</summary>

**A.** `refusal` tới dưới dạng HTTP 200, nên status không cho biết gì. Luôn đọc `stop_reason` trước.

Bẫy: `try/except` giấu lỗi đi: người dùng thấy ô trống mà không biết vì sao.

Chủ đề: Hội thoại và stop_reason
</details>

### Câu 34

Agent chính biết ba tiêu chí chọn nhà cung cấp, nhưng các subagent toàn trả về báo giá không đúng tiêu chí. Prompt giao việc chỉ ghi: "Xem báo giá của công ty X". Thay đổi nào khắc phục trực tiếp nhất?

- **A.** Ghi ba tiêu chí vào system prompt của agent chính, để subagent thừa hưởng.
- **B.** Tăng `maxTurns` của subagent, để nó có đủ lượt tự tìm ra các tiêu chí.
- **C.** Cho agent chính ghi ba tiêu chí vào prompt giao việc của từng subagent.
- **D.** Chuyển subagent sang model lớn hơn, để nó suy ra điều agent chính muốn.

<details><summary>Đáp án</summary>

**C.** Subagent không thấy hội thoại hay system prompt của agent chính. Thứ gì không viết vào prompt giao việc thì nó không biết.

Bẫy: Đây là lỗi **thiếu thông tin**, nên sửa prompt là đúng.

Chủ đề: Subagent
</details>

### Câu 35

Model trả về một response có hai khối `tool_use`: thời tiết và tỷ giá. App chạy cả hai. Nên gửi kết quả về thế nào để model vẫn tiếp tục gọi tool song song ở các lượt sau?

- **A.** Một user message chứa một `tool_result` gộp, dùng `tool_use_id` của khối đầu tiên.
- **B.** Một user message chứa hai khối `tool_result`, mỗi khối mang đúng `tool_use_id`.
- **C.** Hai user message liên tiếp, mỗi message chứa một `tool_result` với `tool_use_id` riêng.
- **D.** Một assistant message chứa cả hai kết quả, vì model là bên đã yêu cầu chúng.

<details><summary>Đáp án</summary>

**B.** Tất cả kết quả của một lượt đi chung trong **một** user message, mỗi kết quả ghép với một `tool_use_id`.

Bẫy: Tách thành nhiều message không nhất thiết gây lỗi, nhưng làm model dần bỏ thói quen gọi tool song song.

Chủ đề: Tool use
</details>

### Câu 36

App bảo hiểm gửi ba ảnh xe trong ba request riêng và hỏi: "So với các ảnh khác, vết xước nào nặng nhất?". Câu trả lời luôn mơ hồ. Thay đổi nào khắc phục trực tiếp nhất?

- **A.** Nâng độ phân giải của từng ảnh, để vết xước hiện rõ hơn trong mỗi request.
- **B.** Ghép chuỗi base64 của cả ba ảnh vào một khối text để model đọc cùng lúc.
- **C.** Giữ ba request, và ghi vào mỗi request rằng còn hai ảnh khác của cùng xe.
- **D.** Đặt cả ba ảnh vào một user message, mỗi ảnh một khối `image` có nhãn.

<details><summary>Đáp án</summary>

**D.** Muốn so sánh thì model phải thấy tất cả ảnh trong **cùng một request**.

Bẫy: Base64 trong khối text chỉ là chữ vô nghĩa, model không thấy ảnh.

Chủ đề: File và ảnh
</details>

### Câu 37

Một agent nghiên cứu chạy chín giờ và tìm đi tìm lại cùng vài từ khoá. System prompt ghi "tìm tới khi chắc chắn tuyệt đối", và options không có giới hạn nào. **Chọn hai** thay đổi khắc phục trực tiếp nhất.

- **A.** Thay câu đó bằng điều kiện dừng cụ thể, ví dụ ba nguồn độc lập cho mỗi kết luận.
- **B.** Gửi cảnh báo cho đội khi một lần chạy vượt quá tám giờ.
- **C.** Chuyển sang model có context lớn hơn để nó nhớ các từ khoá đã tìm.
- **D.** Đặt `max_turns` và `max_budget_usd` cho mỗi lần chạy.
- **E.** Thêm một subagent tìm kiếm song song để tìm được nhiều nguồn hơn.

<details><summary>Đáp án</summary>

**A và D.** Một lỗi nằm ở chỉ dẫn không thể thoả mãn, một lỗi nằm ở chỗ thiếu trần cứng.

Bẫy: Cảnh báo ở giờ thứ tám không dừng được gì, và tiền đã tiêu gần hết.

Chủ đề: Vòng lặp và lỗi tool
</details>

### Câu 38

Một client tự viết đọc trực tiếp luồng SSE. Nó ném lỗi khi gặp event không có trong danh sách, nên thỉnh thoảng sập vì event `ping`. Nên xử lý thế nào?

- **A.** Bỏ qua `ping` và mọi loại event chưa biết, rồi đọc tiếp tới `message_stop`.
- **B.** Nối dữ liệu của `ping` vào câu trả lời, vì nó có thể chứa một phần nội dung.
- **C.** Coi `ping` là dấu hiệu máy chủ quá tải, đóng luồng và gửi lại sau vài giây.
- **D.** Thêm riêng `ping` vào danh sách, và vẫn ném lỗi với mọi event lạ khác.

<details><summary>Đáp án</summary>

**A.** `ping` có thể tới bất cứ lúc nào và không mang nội dung. API cũng có thể thêm loại event mới.

Bẫy: Chỉ thêm `ping` thì client lại sập ở loại event mới kế tiếp.

Chủ đề: Streaming
</details>

### Câu 39

Sau khi nâng `effort`, bản tóm tắt hợp đồng dài hay bị cụt ở mục cuối. `stop_reason` là `max_tokens`, và phần thinking chiếm phần lớn output. Vẫn cần suy luận kỹ. Cách sửa trực tiếp nhất là gì?

- **A.** Tăng `max_tokens` để đủ chỗ cho cả thinking lẫn bản tóm tắt đầy đủ.
- **B.** Gửi lại y nguyên request tới ba lần, vì mỗi lần thinking dài ngắn khác nhau.
- **C.** Tự đóng câu và thêm dòng kết khi phát hiện bản tóm tắt bị cụt.
- **D.** Dặn model viết mục cuối trước tiên, để phần bị cắt là phần ít quan trọng.

<details><summary>Đáp án</summary>

**A.** `max_tokens` tính cả thinking. Ở đây chính cái trần là gốc lỗi, nên nâng nó là đúng.

Bẫy: Đây là ngoại lệ của mẹo "loại đáp án tăng giới hạn".

Chủ đề: Hội thoại và stop_reason
</details>

### Câu 40

Agent kiểm toán chỉ có năm tool `Read`, `Grep`, `Write`, `Edit`, `Bash`. Nó chạy ban đêm với `allowed_tools=["Read", "Grep"]` và `permission_mode="bypassPermissions"`. Sáng ra đội thấy nó đã sửa vài file. Thay đổi nào ngăn việc này chắc chắn nhất?

- **A.** Thêm `can_use_tool` từ chối `Write`, `Edit` và `Bash`, vì callback xét mọi lệnh gọi tool.
- **B.** Rút `allowed_tools` còn `["Read"]`, vì danh sách càng ngắn thì agent càng ít quyền.
- **C.** Thêm câu "bạn chỉ được đọc" vào đầu system prompt, vì agent đọc nó ở mỗi lượt.
- **D.** Đặt `disallowed_tools=["Write", "Edit", "Bash"]`, vì lệnh cấm đúng ở mọi mode.

<details><summary>Đáp án</summary>

**D.** `allowed_tools` là danh sách duyệt sẵn, không phải giới hạn. Muốn cấm thì dùng `disallowed_tools`. Nếu agent có thêm tool ghi khác, như `NotebookEdit` hay tool MCP, thì phải cấm cả chúng.

Bẫy: Với `bypassPermissions`, lệnh được duyệt trước khi tới `can_use_tool`.

Chủ đề: Quyền và hook
</details>

## Phần 3: câu 41 đến 60

### Câu 41

Vòng lặp agent tự viết dừng ngay khi response có khối text. Trace cho thấy nó hay dừng ở câu "Để tôi kiểm tra kho", dù cùng response đó có khối `tool_use`. Cách sửa trực tiếp nhất là gì?

- **A.** Chỉ dừng khi khối text dài hơn 200 ký tự, vì câu dẫn thường ngắn.
- **B.** Dặn model không viết chữ nào trong những lượt có gọi tool.
- **C.** Lặp tiếp chừng nào `stop_reason` còn là `tool_use`.
- **D.** Gửi thêm tin nhắn "hãy tiếp tục" mỗi khi response có khối text.

<details><summary>Đáp án</summary>

**C.** Model được phép viết chữ kèm lệnh gọi tool. `stop_reason` mới cho biết nó đã xong hay chưa.

Bẫy: Dặn model đừng viết chữ là sửa hành vi hợp lệ của model để chiều một vòng lặp sai.

Chủ đề: Vòng lặp và lỗi tool
</details>

### Câu 42

Một worker ban đêm mới dùng API key riêng. Mọi request tham chiếu `file_id` do web app tải lên đều trả 404 `not_found_error`, trong khi web app dùng đúng các ID đó vẫn chạy tốt. Nguyên nhân và cách sửa nào đúng?

- **A.** Files API quá tải vào ban đêm; thêm retry có backoff cho các lỗi 404.
- **B.** `file_id` chỉ dùng được một lần; lưu nội dung file rồi gửi base64 mỗi lần.
- **C.** Hai key thuộc hai workspace; cho worker dùng key cùng workspace với nơi tải file.
- **D.** File đã hết hạn vào ban đêm; cho worker tải lại toàn bộ file trước mỗi lần chạy.

<details><summary>Đáp án</summary>

**C.** File chỉ truy cập được bằng key có quyền ở workspace đã tải nó lên.

Bẫy: Cùng ID vẫn chạy ở web app, nên file còn đó và dùng lại được.

Chủ đề: File và ảnh
</details>

### Câu 43

Dịch vụ production gọi model qua alias `latest` do gateway nội bộ của công ty đặt, luôn trỏ tới bản mới nhất. Sau một lần alias đổi bản, điểm eval giảm từ 94% xuống 81%. Cách nào tốt nhất để bản mới chỉ được dùng sau khi đạt eval?

- **A.** Ghim model ID cụ thể trong cấu hình, và chỉ đổi khi bản mới đạt eval.
- **B.** Ghim model ID cụ thể trong cấu hình, và đổi ngay khi có bản mới ra.
- **C.** Giữ alias, và viết prompt chi tiết hơn để kết quả ít phụ thuộc model.
- **D.** Giữ alias, và chạy eval mỗi đêm để phát hiện sớm khi điểm giảm.

<details><summary>Đáp án</summary>

**A.** Ghim để hành vi không tự đổi, và eval là cổng trước khi đổi. Model ID của Anthropic từ Claude 4.6 trở đi vốn đã là bản cố định, nên cái trôi ở đây là alias của gateway.

Bẫy: Eval mỗi đêm chỉ báo **sau khi** người dùng đã gặp bản mới.

Chủ đề: Quy trình phát triển
</details>

### Câu 44

Subagent rà soát phải chỉ đọc, nhưng trace cho thấy nó đã sửa file. Định nghĩa của nó không có trường `tools`. Agent chính vẫn cần quyền sửa file. Thay đổi nào chắc chắn nhất?

- **A.** Viết "tuyệt đối không sửa file" lên đầu `prompt` của subagent.
- **B.** Đặt `tools` trong định nghĩa subagent thành `Read`, `Grep`, `Glob`.
- **C.** Gắn hook `PostToolUse` ghi lại mọi lần subagent sửa file để hoàn tác.
- **D.** Đưa `Edit` và `Write` vào `disallowed_tools` ở options của cả phiên.

<details><summary>Đáp án</summary>

**B.** Bỏ trống `tools` là thừa hưởng tool của agent chính. Khai báo danh sách đọc thì subagent không còn tool để sửa.

Bẫy: `disallowed_tools` ở cấp phiên cấm luôn agent chính, trái với ràng buộc trong đề.

Chủ đề: Subagent
</details>

### Câu 45

Một job báo "hoàn thành" nhưng báo cáo chỉ là câu "Tôi sẽ kiểm tra tiếp bảng thứ ba". Trace kết thúc bằng `ResultMessage` có `subtype` là `error_max_turns`. App lấy đoạn text cuối cùng trong stream làm báo cáo. Nên sửa gì trước?

- **A.** Lấy đoạn text dài nhất trong stream, vì báo cáo luôn dài hơn ghi chú.
- **B.** Đọc `subtype`: chỉ dùng `result` khi là `success`, còn lại thì đánh dấu dở dang.
- **C.** Tăng `max_turns` lên gấp ba, để mọi lần chạy đều kịp viết báo cáo cuối.
- **D.** Dặn agent viết báo cáo ngay từ lượt đầu, rồi bổ sung dần ở các lượt sau.

<details><summary>Đáp án</summary>

**B.** Gốc lỗi là harness không phân biệt được lần chạy xong và chưa xong.

Bẫy: Tăng `max_turns` có thể giúp lần này, nhưng lần chạm trần kế tiếp vẫn bị báo là hoàn thành.

Chủ đề: Session
</details>

### Câu 46

File `services/web/CLAUDE.md` có dòng `@shared/quy-uoc.md`, nhưng quy ước không được nạp. File quy ước nằm ở `shared/quy-uoc.md` tại gốc repo. Sửa thế nào?

- **A.** Thêm rule `Read(shared/**)` vào `permissions.allow`, để phiên được phép mở file.
- **B.** Đặt dòng import vào khối code, để Claude Code không hiểu nó là chữ thường.
- **C.** Đổi thành `@/shared/quy-uoc.md`, vì dấu gạch chéo đầu trỏ về gốc của repo.
- **D.** Đổi thành `@../../shared/quy-uoc.md`, vì đường dẫn tính từ file chứa dòng import.

<details><summary>Đáp án</summary>

**D.** Đường dẫn tương đối trong `@...` tính từ **file chứa nó**, không phải từ thư mục đang làm việc.

Bẫy: Import nằm trong khối code thì bị bỏ qua. Quyền đọc không làm file tự được nạp.

Chủ đề: Claude Code
</details>

### Câu 47

Một bước CI chạy `claude -p --output-format json` rồi parse trường `result`. Đôi khi `result` mở đầu bằng một câu chữ, hoặc thiếu trường `files`. Thay đổi nào chắc chắn nhất?

- **A.** Thêm `--json-schema` mô tả các trường, và đọc kết quả ở `structured_output`.
- **B.** Chạy lại bước này tới ba lần, cho tới khi `result` parse thành công.
- **C.** Dặn trong prompt "chỉ trả JSON, không thêm chữ nào", kèm một ví dụ mẫu.
- **D.** Giữ `--output-format json`, và dùng regex tách phần JSON trong `result`.

<details><summary>Đáp án</summary>

**A.** `--output-format json` chỉ bọc câu trả lời trong một object. Muốn ép **nội dung** thì cần schema.

Bẫy: Regex bỏ được câu mở đầu, nhưng không tạo ra được trường bị thiếu.

Chủ đề: Schema
</details>

### Câu 48

Khi có sự cố mạng, bốn việc đầu luôn giống nhau: lấy log, kiểm tra cấu hình, ping thiết bị, tạo phiếu. Sau đó việc tìm nguyên nhân phải tuỳ vào những gì vừa thấy. Thiết kế nào phù hợp nhất?

- **A.** Một agent làm toàn bộ từ đầu đến cuối, tự chọn thứ tự cho cả bốn việc ban đầu.
- **B.** Một workflow cố định gồm bốn việc đầu và mười bước điều tra viết sẵn cho mọi sự cố.
- **C.** Bốn subagent làm bốn việc đầu, mỗi con tự điều tra nguyên nhân theo dữ liệu của riêng nó.
- **D.** Code chạy bốn việc cố định, rồi một agent có giới hạn số lượt điều tra tiếp.

<details><summary>Đáp án</summary>

**D.** Phần biết trước để code lo, phần không đoán được mới cần agent. Đây là thiết kế lai.

Bẫy: Mỗi subagent chỉ thấy một mảnh dữ liệu nên không con nào có đủ để kết luận.

Chủ đề: Kiến trúc
</details>

### Câu 49

Job batch gửi 5.000 tài liệu. Code ghép kết quả thứ N với tài liệu thứ N, và gửi lại cả batch nếu có bất kỳ lỗi nào. Một số bản tóm tắt nằm nhầm tài liệu, và chi phí tăng gấp đôi. **Chọn hai** thay đổi đúng.

- **A.** Chỉ gửi lại các mục `expired` và các mục `errored` do lỗi phía máy chủ.
- **B.** Gửi lại mọi mục `errored`, kể cả mục báo `invalid_request_error`.
- **C.** Sắp xếp kết quả theo thời gian hoàn thành trước khi ghép theo vị trí.
- **D.** Đặt `custom_id` theo mã tài liệu, và ghép kết quả bằng `custom_id`.
- **E.** Chia thành các batch 100 tài liệu, để thứ tự kết quả ít bị xáo trộn hơn.

<details><summary>Đáp án</summary>

**A và D.** Kết quả batch không theo thứ tự gửi. Mục đã thành công không cần chạy lại, và request sai thì chạy lại vẫn sai.

Bẫy: Batch nhỏ hơn chỉ giảm số lần ghép nhầm, không loại bỏ được.

Chủ đề: Chi phí
</details>

### Câu 50

Workflow GitHub Actions của Claude Code chạy ở mọi pull request và luôn báo thành công, nhưng chỉ có review khi ai đó viết `@claude`. Đội muốn mọi pull request đều được review. Thay đổi nào trực tiếp nhất?

- **A.** Đổi API key sang một key khác, có hạn mức cao hơn cho CI.
- **B.** Thêm input `prompt` chứa yêu cầu review vào bước chạy action.
- **C.** Cấp thêm quyền ghi pull request cho job, để action đăng được review.
- **D.** Ghi yêu cầu review mọi pull request vào `CLAUDE.md` ở gốc repo.

<details><summary>Đáp án</summary>

**B.** Không có `prompt`, action chờ người nhắc `@claude`. Có `prompt` thì nó chạy ngay theo sự kiện.

Bẫy: Khi được nhắc thì review vẫn đăng được, nên quyền và key không phải vấn đề.

Chủ đề: Claude Code
</details>

### Câu 51

Quy định yêu cầu có đúng một bản ghi cho mỗi SMS **đã gửi thành công**. Hiện model được dặn gọi tool ghi log sau khi gửi, nhưng thỉnh thoảng quên. Cách nào đáng tin cậy nhất?

- **A.** Hook `PostToolUse` khớp với tool gửi SMS, ghi từ kết quả của tool.
- **B.** Hook `PreToolUse` khớp với tool gửi SMS, ghi bản ghi trước khi tin nhắn được gửi.
- **C.** Một subagent chuyên ghi log, có mô tả rằng hãy dùng nó sau mỗi lần gửi SMS.
- **D.** Hook `Stop` yêu cầu model liệt kê các SMS đã gửi trong phiên rồi ghi lại từng cái.

<details><summary>Đáp án</summary>

**A.** Cần ghi việc **đã xong**, nên `PostToolUse` đúng chỗ. Code ghi nên không phụ thuộc trí nhớ của model.

Bẫy: `PreToolUse` ghi cả những lần gửi thất bại. Đây là trường hợp ngược với các câu "ngăn chặn".

Chủ đề: Quyền và hook
</details>

### Câu 52

Agent sửa lỗi phải chạy bộ test in ra 30.000 dòng. Mỗi lần chạy chiếm phần lớn context, trong khi agent chỉ cần tên các test hỏng và thông báo lỗi. Cách nào phù hợp nhất?

- **A.** Giao việc chạy test cho subagent, và nó trả về toàn bộ log để agent chính tự tra.
- **B.** Dặn agent chính bỏ qua các dòng test đã qua khi nó đọc log trong context.
- **C.** Chuyển agent chính sang model có context lớn hơn để chứa được nhiều lần chạy test.
- **D.** Giao việc chạy test cho subagent, và nó chỉ trả về test hỏng kèm lỗi.

<details><summary>Đáp án</summary>

**D.** Đọc nhiều, trả ít là việc hợp nhất với subagent: phần nhiễu ở lại trong context của nó.

Bẫy: Trả về toàn bộ log thì context của agent chính vẫn đầy như cũ.

Chủ đề: Subagent
</details>

### Câu 53

App đọc biên lai có trường `ma_giam_gia` kiểu chuỗi và bắt buộc. Khoảng một nửa biên lai không có mã, nhưng output luôn có một mã trông rất thật. Thay đổi nào khắc phục trực tiếp nhất?

- **A.** Giữ kiểu chuỗi, và dặn model kiểm tra lại mã một lần nữa trước khi trả lời.
- **B.** Chuyển sang model lớn hơn, để nó đọc biên lai mờ chính xác hơn.
- **C.** Cho phép `null`, giữ trường bắt buộc, và dặn trả `null` khi biên lai không có mã.
- **D.** Giữ kiểu chuỗi, thêm `minLength` để loại những mã quá ngắn hoặc rỗng.

<details><summary>Đáp án</summary>

**C.** Schema bắt phải có chuỗi, nên model không có cách nào nói "không có" ngoài việc bịa.

Bẫy: Đây là lỗi của schema, không phải của khả năng đọc.

Chủ đề: Schema
</details>

### Câu 54

Đội dùng SDK Python với cấu hình mặc định, và bọc thêm một vòng lặp thử tối đa 4 lần quanh mỗi lệnh gọi. Khi API liên tục trả 529, một lệnh gọi tạo ra nhiều nhất bao nhiêu request?

- **A.** 4 request
- **B.** 12 request
- **C.** 8 request
- **D.** 6 request

<details><summary>Đáp án</summary>

**B.** SDK mặc định retry 2 lần, tức 3 lần thử cho mỗi lệnh. Vòng ngoài nhân lên: 4 × 3 = 12.

Bẫy: Cộng thành 6 hoặc nhân với 2 là quên lần thử đầu tiên. Nên chỉ giữ **một** lớp retry.

Chủ đề: Lỗi và retry
</details>

### Câu 55

Người dùng dặn ở tin nhắn đầu: "mọi thông báo lỗi phải viết bằng tiếng Việt". Sau vài lần context bị tóm tắt, agent quên quy ước này. Cách nào trực tiếp nhất để quy ước có mặt ở mọi request?

- **A.** Yêu cầu agent nhắc lại quy ước ở cuối mỗi câu trả lời để tự nhớ.
- **B.** Tăng `max_turns`, để phiên có thêm lượt sửa những thông báo viết sai.
- **C.** Lưu tin nhắn đầu tiên ra file bằng hook `PreCompact` trước mỗi lần tóm tắt.
- **D.** Viết quy ước vào `CLAUDE.md` của dự án và nạp nó qua `setting_sources`.

<details><summary>Đáp án</summary>

**D.** `CLAUDE.md` được nạp lại ở mọi request nên không mất theo hội thoại.

Bẫy: Đây là một quy ước cần **có mặt**, chưa phải luật cần cưỡng chế. Nếu đề nói "must never" thì nghĩ tới hook.

Chủ đề: Session
</details>

### Câu 56

Trợ lý hải quan bật tool web fetch phía server. System prompt liệt kê địa chỉ ba trang biểu thuế, nhưng mọi lần mở trang đều bị từ chối vì URL chưa có trong hội thoại. Cách sửa trực tiếp nhất là gì?

- **A.** Đưa các URL đó vào user message, nơi web fetch chấp nhận làm nguồn.
- **B.** Dặn model viết lại đầy đủ URL trong câu trả lời trước khi mở trang.
- **C.** Tăng `max_content_tokens`, vì các trang biểu thuế thường rất dài.
- **D.** Tăng `max_uses`, để model thử lại mỗi trang nhiều lần hơn.

<details><summary>Đáp án</summary>

**A.** Web fetch chỉ mở URL đã có trong user message, kết quả client tool, hoặc kết quả web search và web fetch trước đó.

Bẫy: URL do chính model viết ra cũng không được chấp nhận. Lần mở thất bại vẫn tính vào `max_uses`.

Chủ đề: Tool use
</details>

### Câu 57

Đội muốn dùng Claude Code tái cấu trúc một module tính lương cũ, gần như không có test. Người duyệt lo kết quả tính lương bị đổi. **Chọn hai** cách làm giảm rủi ro tốt nhất.

- **A.** Nhờ Claude xác nhận rằng hành vi của module không thay đổi.
- **B.** Viết trước các test ghi lại hành vi hiện tại của module.
- **C.** Gộp toàn bộ vào một commit, để người duyệt thấy bức tranh tổng thể.
- **D.** Viết test sau khi tái cấu trúc xong, dựa trên code mới.
- **E.** Chia thành nhiều thay đổi nhỏ, chạy test sau mỗi bước.

<details><summary>Đáp án</summary>

**B và E.** Test chụp lại hành vi cũ cho bạn mốc để so. Bước nhỏ cho biết ngay thay đổi nào làm hỏng.

Bẫy: Test viết theo code mới sẽ coi luôn lỗi mới là đúng.

Chủ đề: Quy trình phát triển
</details>

### Câu 58

Một job duyệt 200 hồ sơ vay trong cùng một session. Quyết định của các hồ sơ về sau nhắc tới thu nhập của người ở hồ sơ trước. Thay đổi nào khắc phục trực tiếp nhất?

- **A.** Mở session mới cho mỗi hồ sơ, và để code lặp qua danh sách.
- **B.** Dặn trong system prompt rằng chỉ dùng dữ liệu của hồ sơ hiện tại.
- **C.** Thêm một bước để agent đọc lại quyết định và tìm chi tiết bị lẫn.
- **D.** Compact sau mỗi hồ sơ, để chỉ còn bản tóm tắt ngắn của hồ sơ trước.

<details><summary>Đáp án</summary>

**A.** Các hồ sơ độc lập với nhau, nên không có lý do gì để chúng dùng chung context.

Bẫy: Bản tóm tắt vẫn mang thông tin của hồ sơ trước sang hồ sơ sau.

Chủ đề: Session
</details>

### Câu 59

`CLAUDE.md` của dự án ghi "không bao giờ đọc file `.env`", nhưng Claude Code thỉnh thoảng vẫn mở chúng. Cả đội cần được bảo vệ như nhau. Thay đổi nào đáng tin cậy nhất?

- **A.** Thêm rule `deny` cho các file `.env` vào `.claude/settings.local.json` của bạn.
- **B.** Thêm rule `deny` cho file `.env` vào `.claude/settings.json` và commit.
- **C.** Thêm hook `PostToolUse` ghi log mỗi lần có file `.env` bị đọc.
- **D.** Chuyển câu cấm lên đầu `CLAUDE.md`, viết hoa và giải thích rõ hậu quả.

<details><summary>Đáp án</summary>

**B.** `CLAUDE.md` là đề nghị, còn rule `deny` do Claude Code cưỡng chế. Commit thì cả đội mới có.

Bẫy: `settings.local.json` chỉ áp dụng cho máy của một người.

Chủ đề: Claude Code
</details>

### Câu 60

System prompt dài 9.000 token có đặt điểm cache, nhưng `cache_read_input_tokens` luôn bằng 0. Dòng đầu của system prompt là "Bây giờ là" kèm giờ phút giây. Cách sửa trực tiếp nhất là gì?

- **A.** Chuyển dòng giờ xuống sau điểm cache, ví dụ vào user message mới nhất.
- **B.** Thêm ba điểm cache nữa vào system prompt, để ít nhất một điểm khớp được.
- **C.** Đổi thời hạn cache từ 5 phút sang 1 giờ, để cache sống qua nhiều request.
- **D.** Gửi một request làm nóng cache trước mỗi câu hỏi của người dùng.

<details><summary>Đáp án</summary>

**A.** Cache khớp theo phần đầu **giống hệt từng byte**. Dòng đầu đổi mỗi giây thì mọi thứ sau nó đều trượt.

Bẫy: Mọi điểm cache đều nằm sau dòng giờ, nên thêm bao nhiêu điểm cũng không khớp.

Chủ đề: Chi phí
</details>

---

## Bảng đáp án

| Câu | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 | +10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1–10 | B | DE | A | C | B | D | A | C | B | D |
| 11–20 | C | D | C | C | A | C | B | CD | A | B |
| 21–30 | B | A | C | BD | C | D | D | C | B | AD |
| 31–40 | D | D | A | C | B | D | AD | A | A | D |
| 41–50 | C | C | A | B | B | D | A | D | AD | B |
| 51–60 | A | D | C | B | D | A | BE | A | B | A |

Hàng "11–20", cột "+3" là câu 13.

## Chấm theo chủ đề

Sai từ một phần ba số câu của một chủ đề trở lên thì đọc lại bài tương ứng trước khi làm đề khác.

| Chủ đề | Câu | Ôn lại |
|---|---|---|
| Kiến trúc | 7, 11, 13, 17, 48 | [01_agents_workflows](01_agents_workflows.md) |
| Quyền và hook | 1, 6, 10, 15, 40, 51 | [01b_agent_sdk](01b_agent_sdk.md) |
| Session | 22, 32, 45, 55, 58 | [01b_agent_sdk](01b_agent_sdk.md) |
| Subagent | 18, 25, 34, 44, 52 | [01b_agent_sdk](01b_agent_sdk.md) |
| Vòng lặp và lỗi tool | 4, 37, 41 | [08_tools_mcp](08_tools_mcp.md) |
| Streaming | 9, 16, 21, 28, 30, 38 | [02_applications_integration](02_applications_integration.md) |
| Hội thoại và stop_reason | 3, 20, 33, 39 | [02_applications_integration](02_applications_integration.md) |
| Tool use | 12, 23, 26, 29, 35, 56 | [02_applications_integration](02_applications_integration.md) |
| Schema | 2, 5, 19, 47, 53 | [02_applications_integration](02_applications_integration.md) |
| File và ảnh | 24, 36, 42 | [02_applications_integration](02_applications_integration.md) |
| Chi phí | 8, 49, 60 | [05_model_selection_optimization](05_model_selection_optimization.md) |
| Lỗi và retry | 31, 54 | [02_applications_integration](02_applications_integration.md) |
| Claude Code | 14, 46, 50, 59 | [03_claude_code](03_claude_code.md) |
| Quy trình phát triển | 27, 43, 57 | [04_eval_testing_debugging](04_eval_testing_debugging.md) |

Ba câu Claude Code có chi tiết mà bài mảng 3 chưa viết tới, nên đọc thẳng tài liệu gốc:

- Câu 46: đường dẫn trong `@...` ở [Memory](https://code.claude.com/docs/en/memory)
- Câu 50: input `prompt` ở [GitHub Actions](https://code.claude.com/docs/en/github-actions)
- Câu 14: `disableAllHooks` ở [Hooks](https://code.claude.com/docs/en/hooks)

Riêng câu 43 (ghim phiên bản model) nằm ở [bài 05](05_model_selection_optimization.md).

Luyện tiếp: [Luyện tập có đáp án](luyen_tap.md) · [Dạng đề và mẹo chọn](dang_de.md) · [Từ điển](tu_dien.md)
