# Lab mảng 1: Agents and Workflows

Bài lý thuyết: [01](../../theory/01_agents_workflows.md) và [01b, Agent SDK](../../theory/01b_agent_sdk.md). Đề ôn: [de_mang_1](../../theory/de_mang_1.md). Cách dùng bộ chấm: [README](../README.md).

## Lab 1.1: Quyền trong Agent SDK

**Tình huống:** ban quản lý toà nhà có bốn agent. Một tầng bị cắt điện mà người trực không thấy câu hỏi nào. Agent kiểm kê đêm được dặn "chỉ đọc" vẫn tự sửa file.

**File cần sửa:** [bai/m1_1_quyen_sdk.py](../bai/m1_1_quyen_sdk.py)

```powershell
python cham.py 1.1
```

**Đoán trước khi sửa**
1. `allowed_tools=["Read"]` và chế độ `bypassPermissions`. Claude gọi `Write` thì có chạy không?
2. `allowed_tools` có `mcp__toanha__*` và app có `can_use_tool`. Claude gọi `tat_dien` thì hộp thoại có hiện không?

<details><summary>Gợi ý, mở khi bí</summary>

- Với mỗi tool, đi lần lượt: hook, deny, ask, chế độ, allow, `can_use_tool`. Dừng ở bước đầu tiên có câu trả lời.
- Có hai câu hỏi khác nhau: tool nào Claude **nhìn thấy**, và tool nào **khỏi phải hỏi**. Mỗi câu một tuỳ chọn.
- Không có ai ngồi chờ thì câu hỏi phải biến thành từ chối. Có một chế độ làm đúng việc đó.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Có. `allowed_tools` là danh sách khỏi hỏi, không phải danh sách duy nhất được dùng. `Write` không có trong đó thì đi theo chế độ, mà chế độ này cho qua hết.
2. Không. Luật allow đứng trước `can_use_tool`, nên lệnh đã được duyệt trước khi tới hộp thoại.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| `can_use_tool` không bao giờ được gọi | Dấu `*` đã duyệt sẵn cả tool nguy hiểm | Viết lại `can_use_tool` cho chặt hơn |
| Agent "chỉ đọc" vẫn ghi file | Tưởng `allowed_tools` là giới hạn | Dặn mạnh hơn trong system prompt |
| Skill đã cài mà Claude không dùng | Có danh sách `tools` nhưng thiếu `Skill` | Thêm `Skill` vào `allowed_tools` |
| Agent phụ sửa được file | Không khai báo `tools` nên thừa hưởng hết | Cấm `Edit` ở cả phiên, làm hỏng agent chính |
</details>

**Thử phá:** trong lời giải của bạn, đổi `mcp__toanha__xem_*` ở `bang_tin_sang` thành `mcp__*`. Vì sao luật rộng hơn mà lại không duyệt được tool nào?

## Lab 1.2: Hook trong Agent SDK

**Tình huống:** trợ lý thư viện có đủ hook. Agent vẫn xoá khoản phạt 900.000đ, cho sinh viên này xem sách của sinh viên khác, và nhật ký ghi cả email chưa gửi được.

**File cần sửa:** [bai/m1_2_hook_sdk.py](../bai/m1_2_hook_sdk.py)

```powershell
python cham.py 1.2
```

**Đoán trước khi sửa**
1. Hook `PreToolUse` ném lỗi vì dịch vụ hạn mức bị sập. Mặc định thì tool có chạy không?
2. Matcher là `xoa_phat`, tool là `mcp__thuvien__xoa_phat`. Hook có chạy không?

<details><summary>Gợi ý, mở khi bí</summary>

- Matcher so với **tên đầy đủ của tool**. Đường dẫn file thì phải xem trong `tool_input`.
- Muốn chặn thì phải trả về một quyết định. `print` không chặn được gì.
- Với mỗi hook, hỏi: việc này cần làm trước khi tool chạy, hay sau khi tool đã thành công?
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Có. Hook hỏng thì hành động vẫn tiếp tục. Hook giữ an toàn cần `on_failure: "block"`, hoặc tự bắt lỗi rồi trả về deny.
2. Không. Matcher chỉ gồm chữ, số và gạch dưới thì phải trùng cả tên.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Hook ghi log nhưng tool vẫn chạy | Không trả `permissionDecision: "deny"` | Chuyển sang `PostToolUse` |
| Dịch vụ kiểm tra sập thì mọi thứ được cho qua | Mặc định của hook hỏng là đi tiếp | Tăng timeout của hook |
| Sửa input xong thì mất tham số khác | `updatedInput` thay toàn bộ input | Chỉ trả về trường cần sửa |
| Nhật ký có việc chưa hề xảy ra | Ghi ở `PreToolUse` | Nhờ Claude tự ghi nhật ký |
| Hook theo thư mục không bao giờ chạy | Đặt đường dẫn vào matcher | Viết regex đường dẫn phức tạp hơn |
</details>

**Thử phá:** xoá dòng `return {}` cuối cùng của hook xoá phạt, giữ nguyên `on_failure`. Khoản phạt nhỏ còn xoá được không?

## Lab 1.3: Kết quả lần chạy và session

**Tình huống:** công ty dịch thuật để khách A đọc được chuyện của khách B. Có bản dịch chỉ là câu "Tôi sẽ xem tiếp trang 9". Máy khởi động lại thì agent dịch lại từ hồ sơ đầu tiên.

**File cần sửa:** [bai/m1_3_ket_qua_session.py](../bai/m1_3_ket_qua_session.py)

```powershell
python cham.py 1.3
```

**Đoán trước khi sửa**
1. Lần chạy dừng vì `error_max_turns`. Tin `result` đó có `session_id` để đi tiếp không?
2. Tin `result` có `subtype` là `success`. Đã chắc là có câu trả lời dùng được chưa?

<details><summary>Gợi ý, mở khi bí</summary>

- Chỉ tin `result` mới nói lần chạy kết thúc thế nào. Tin `assistant` có thể là lời nói giữa đường.
- `continue_conversation` lấy hội thoại **gần nhất trong thư mục**, không biết khách nào với khách nào.
- Tự hỏi: máy tắt ngay lúc này thì lần chạy sau biết được những gì?
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Có. `session_id` nằm ở tin `result` của mọi `subtype`. Lưu lại rồi `resume` với giới hạn cao hơn.
2. Chưa. `is_error` vẫn có thể là `True`, ví dụ request cuối tới API bị lỗi. Kiểm tra cả hai.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Lưu câu "Để tôi xem tiếp" làm báo cáo | Lấy chữ cuối, không đọc `subtype` | Dặn Claude luôn viết kết luận |
| Khách này thấy chuyện khách kia | Dùng `continue_conversation` cho nhiều người | Dặn Claude đừng nhắc tới khách khác |
| Chạy lâu thì quên quy ước | Quy ước nằm trong tin nhắn đầu, bị tóm tắt mất | Nhắc lại bằng CHỮ HOA |
| Khởi động lại là làm lại từ đầu | Tiến độ chỉ nằm trong hội thoại | Tăng `max_turns` |
</details>

**Thử phá:** chuyển dòng ghi `tien_do.json` xuống sau vòng lặp. Ca nào đỏ, và vì sao các ca khác vẫn xanh?

## Lab 1.4: Sự kiện của Claude Managed Agents

**Tình huống:** app xếp chuyến giao hoa nghe event từ Claude Managed Agents. Tablet trong kho lạnh hay mất sóng. Sau đó thì thiếu tin, session đứng chờ mãi, và một chuyến xe được đặt hai lần.

**File cần sửa:** [bai/m1_4_managed_su_kien.py](../bai/m1_4_managed_su_kien.py)

```powershell
python cham.py 1.4
```

**Đoán trước khi sửa**
1. Mất sóng 10 giây rồi mở luồng mới. Các event trong 10 giây đó có tự tới không?
2. Khi nối lại, nên đọc lịch sử trước hay mở luồng trước?

<details><summary>Gợi ý, mở khi bí</summary>

- Mỗi event có `id`. Nhớ những `id` đã xử lý, và nhớ qua cả những lần nối lại.
- App vừa khởi động lại thì không nhớ gì. Lịch sử có cả event do bạn gửi, hãy đọc chúng trước khi chạy tool.
- `session.status_idle` có nhiều lý do. Đọc `stop_reason`.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Không. Luồng mới chỉ có event xảy ra sau khi mở. Phần đã lỡ phải lấy từ lịch sử.
2. Mở luồng trước. Đọc lịch sử trước thì event rơi vào khoảng giữa hai bước sẽ mất. Mở trước thì có event tới hai lần, nên cần bỏ qua `id` đã thấy.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Thiếu tin sau khi mất mạng | Chỉ mở lại luồng | Tạo session mới và gửi lại yêu cầu |
| Session dừng ở `requires_action` | Chưa gửi `user.custom_tool_result` | Gửi `user.message` "hãy tiếp tục" |
| Việc bị làm hai lần sau khi khởi động lại | Không đối chiếu câu trả lời cũ trong lịch sử | Chỉ nhớ `id` trong RAM |
| Agent đọc nội dung lạ rồi sửa kho nhớ chung | Kho gắn vào với quyền mặc định `read_write` | Dặn agent đừng ghi |
</details>

**Thử phá:** trong lời giải của bạn, đọc lịch sử trước rồi mới mở luồng. Ca nào bắt được lỗi này? Ở app thật, bao lâu bạn mới gặp nó một lần?
