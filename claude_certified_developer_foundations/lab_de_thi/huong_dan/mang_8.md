# Lab mảng 8: Tools and MCP

Bài lý thuyết: [08](../../theory/08_tools_mcp.md). Đề ôn: [de_mang_8](../../theory/de_mang_8.md). Cách dùng bộ chấm: [README](../README.md).

## Lab 8.1: Thiết kế tool

**Tình huống:** trợ lý của cửa hàng cho thuê đồ quay phim tìm khách trong kho, tự bịa mã thiết bị, và nói "đã tạo đơn" khi database đang sập.

**File cần sửa:** [bai/m8_1_thiet_ke_tool.py](../bai/m8_1_thiet_ke_tool.py)

```powershell
python cham.py 8.1
```

**Đoán trước khi sửa**
1. Claude hay báo sai tổng tiền. Viết mô tả tham số `tong_tien` kỹ hơn có đủ không?
2. Database sập, tool trả về chuỗi "Traceback...". Claude sẽ nói gì với khách?

<details><summary>Gợi ý, mở khi bí</summary>

- Đọc tên và mô tả như một người mới vào làm. Bạn có biết chọn tool nào không?
- Với từng tham số, hỏi: code đã biết thứ này chưa? Biết rồi thì bỏ khỏi schema.
- Kết quả trả về chỉ cần đủ cho bước tiếp theo. Bước tiếp theo cần mã.
- Câu lỗi tốt có ba phần: giá trị nào sai, thế nào là đúng, giờ làm gì.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Không đủ. Mô tả chỉ làm Claude đúng thường xuyên hơn. Bỏ tham số đi và để code tự tính thì không còn chỗ để sai.
2. Khó đoán. Thiếu `is_error` thì Claude dễ coi đó là kết quả bình thường. Chi tiết nội bộ còn có thể lọt tới khách.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Hai tool gần giống nhau, chọn nhầm | Tên chung chung, mô tả một câu | Đổi sang model lớn hơn |
| Điền "3 ngày", "máy quay" | Kiểu `string` tự do, thiếu enum | Thêm ví dụ vào system prompt |
| Request bị 400 sau khi thêm ví dụ | `input_examples` sai schema | Bỏ schema cho dễ |
| Tưởng 10 mục là tất cả | Cắt kết quả mà không nói còn bao nhiêu | Trả hết mọi bản ghi |
| Bịa mã cho bước sau | Kết quả chỉ có tên | Dặn "không được bịa" |
| Lặp lại đúng lỗi cũ | Câu lỗi không nói cách sửa | Tăng số lần retry |
</details>

**Thử phá:** trong lời giải của bạn, đổi `so_ngay` thành `400` ở ví dụ mẫu. Ca ví dụ vẫn xanh. Vì sao code của tool vẫn phải kiểm tra khoảng 1 tới 30?

## Lab 8.2: MCP server qua stdio

**Tình huống:** MCP server của vườn thực vật chạy tay thì ổn, nối vào client thì báo "invalid JSON". Hôm ổ đĩa hỏng, Claude trả lời "vườn không có cây này".

**File cần sửa:** [bai/m8_2_mcp_server.py](../bai/m8_2_mcp_server.py)

```powershell
python cham.py 8.2
```

Bộ chấm bật server của bạn thành một process riêng rồi nói chuyện qua stdin và stdout, như client thật. Muốn xem nền tảng của giao thức trước, chạy [lab_offline/09_mcp_stdio](../../lab_offline/09_mcp_stdio).

**Đoán trước khi sửa**
1. Một dòng `print("đã khởi động")` gây ra chuyện gì với client?
2. Claude gửi số lít là 900. Trả lỗi JSON-RPC hay trả kết quả có `isError: true`?

<details><summary>Gợi ý, mở khi bí</summary>

- Hỏi "ai là người bắt đầu?". Claude: tool. Ứng dụng: resource. Người dùng: prompt.
- Lỗi mà Claude sửa được thì phải tới tay Claude.
- Tách ba trường hợp: có cây, không có cây, không đọc được dữ liệu.
- Thông điệp không có `id` là thông báo. Không ai chờ câu trả lời.
- Thêm khả năng mới thì nhớ khai trong `capabilities`.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Client đọc dòng đó như một thông điệp JSON-RPC và báo hỏng. Với stdio, stdout chỉ dành cho giao thức, log đi ra stderr.
2. Kết quả có `isError: true`, kèm giới hạn đúng. Claude đọc được và tự sửa. Lỗi JSON-RPC dành cho request sai từ giao thức, như gọi tool không tồn tại.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| "Invalid JSON" khi nối vào client | Log đi ra stdout | Tăng timeout |
| Claude nói "không có dữ liệu" khi hệ thống sập | Nuốt lỗi rồi trả rỗng | Dặn Claude "hãy thử lại" |
| Claude tự khởi động việc của người dùng | Khai prompt thành tool | Viết trong mô tả "chỉ dùng khi được bảo" |
| Tham số sai, Claude bỏ cuộc luôn | Trả lỗi giao thức cho lỗi input | Bỏ kiểm tra input |
| Tool chỉ đọc mà chạy lần lượt | Thiếu `readOnlyHint` | Gộp nhiều tool lại |
| Tool ghi bị chạy song song | Khai `readOnlyHint: true` cho tool ghi | Tắt mọi annotation |
</details>

**Thử phá:** trong lời giải của bạn, bỏ `file=sys.stderr` ở hàm log. Bao nhiêu ca đỏ? Các ca còn lại vẫn xanh vì bộ chấm bỏ qua dòng rác, còn client thật thì không.

## Lab 8.3: Nối MCP server

**Tình huống:** công ty tổ chức đám cưới có hai MCP server. File cấu hình chép từ máy của Lan nên người khác clone về thì hỏng. App cho khách từng tự đặt cọc khi khách chưa bấm đồng ý.

**File cần sửa:** [mcp.json](../bai/m8_3_noi_mcp/mcp.json) và [noi_api.py](../bai/m8_3_noi_mcp/noi_api.py)

```powershell
python cham.py 8.3
```

**Đoán trước khi sửa**
1. App nhận được block `mcp_tool_use` cho tool đặt cọc. Lúc này hỏi khách có còn kịp không?
2. Server nằm ở `10.0.0.5`. Thêm token đúng thì connector có gọi tới được không?

<details><summary>Gợi ý, mở khi bí</summary>

- `mcp.json` hỗ trợ `${TEN_BIEN}` và `${TEN_BIEN:-mac_dinh}`.
- Tool mới xuất hiện ngày mai cũng phải tắt. Vậy nên đặt mặc định là gì?
- Trong Messages API có hai nơi một tool có thể chạy: phía Anthropic gọi, hoặc app của bạn gọi. Chỉ một nơi cho phép dừng lại.
- `aud` trong token là "token này cấp cho ai". So cả chuỗi, đừng so một phần.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Không. Với connector, Anthropic gọi thẳng tới server, nên app thấy block thì tool đã chạy. Tắt tool đó trong connector và khai nó thành client tool.
2. Không. Vấn đề là Anthropic không tới được địa chỉ đó. App tự làm MCP client, hoặc dùng tunnel nếu bắt buộc giữ connector. Tunnel đang ở giai đoạn research preview.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Đồng đội clone về không có server | Cài ở phạm vi `local` hoặc `user` | Gửi file cấu hình qua chat |
| Token nằm trong git | Ghi giá trị thật vào cấu hình | Xoá ở commit sau rồi thôi |
| Có `url` mà báo lỗi cấu hình | Thiếu `type`, bị đọc thành stdio | Cài lại server |
| Server thêm tool, Claude dùng luôn | Mặc định mọi tool đều bật | Dặn Claude đừng dùng tool lạ |
| Connector không tới được server | Server nội bộ hoặc stdio | Thêm token |
| Token của dịch vụ khác vẫn vào được | Không kiểm tra audience | Chỉ kiểm chữ ký và hạn dùng |
</details>

**Thử phá:** trong lời giải của bạn, xoá `default_config`. Ca nào đỏ, và tool nào vừa được bật mà không ai chọn?

## Lab 8.4: Nhiều tool và chọn cơ chế

**Tình huống:** trợ lý của hãng trạm sạc xe điện có 40 tool, hay chọn nhầm. Câu hỏi "trạm nào lỗ" làm 300 bảng doanh thu tràn vào context.

**File cần sửa:** [bai/m8_4_chon_co_che.py](../bai/m8_4_chon_co_che.py)

```powershell
python cham.py 8.4
```

**Đoán trước khi sửa**
1. Đặt `defer_loading: true` cho tool xoá trạm. Claude còn gọi được nó không?
2. Tool đã gộp có `ma_phieu`, nhưng việc "mở phiếu" thì chưa có mã. Có đưa `ma_phieu` vào `required` không?

<details><summary>Gợi ý, mở khi bí</summary>

- Làm theo thứ tự: gộp trước, rồi mới tới tìm kiếm tool.
- Công cụ tìm kiếm phải luôn được nạp sẵn.
- `allowed_callers` ghi ở từng tool, và chỉ ở tool cần lặp.
- Đoạn code đang dừng ở đâu thì gửi kết quả về đúng chỗ đó. Response có ghi ID của nó.
- Chọn cơ chế: hỏi "ai khởi động" trước, rồi "đó là cách làm hay là kết nối", cuối cùng "bao nhiêu app dùng".
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Còn. Claude tìm thấy là gọi được. Muốn cấm thì bỏ tool khỏi request.
2. Không. Đưa vào là ép Claude bịa một mã. Schema chỉ bắt buộc phần chung, code của tool kiểm tra phần riêng của từng việc.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Hàng chục tool gần giống nhau | Mỗi biến thể là một tool | Thêm tool search ngay, không gộp |
| Tiền input cao vì định nghĩa tool | Nạp hết mọi tool ở mỗi request | Cắt ngắn mô tả |
| 400 khi mọi tool đều hoãn nạp | Không còn tool nào được nạp sẵn | Bỏ tool search |
| Hàng trăm kết quả tràn vào context | Gọi từng tool một | Tăng cửa sổ context |
| Quy trình dài nằm trong system prompt | Chỉ thỉnh thoảng mới dùng, nên là skill | Dựng MCP server |
| Việc bắt buộc mà có lúc bị quên | Để Claude tự nhớ, nên là hook | Viết hoa trong `CLAUDE.md` |
</details>

**Thử phá:** trong lời giải của bạn, thêm một khối chữ sau các `tool_result` ở `tiep_tuc`. API giả không báo gì, vì tool thường cho phép điều đó. Ca nào bắt được lỗi này?

## Làm thật với Claude Code

Nối server vườn thực vật của lab 8.2 vào Claude Code. Cần đã cài và đăng nhập Claude Code, và lab 8.2 đã xanh. Phần này gọi Claude thật nên có dùng hạn mức của bạn.

Đứng ở thư mục `lab_de_thi`, ghi nhớ đường dẫn tới server:

```powershell
$server = (Resolve-Path "bai/m8_2_mcp_server.py").Path
```

Tạo một project nháp ở ngoài repo:

```powershell
New-Item -ItemType Directory -Force "$HOME/vuon-nhap"
```

```powershell
Set-Location "$HOME/vuon-nhap"
```

Tạo dữ liệu:

```powershell
'{"C-001": {"ten": "Bang lang", "khu": "A", "lit_moi_lan": 3}}' | Out-File vuon.json -Encoding ascii
```

Đăng ký server. Mọi thứ sau `--` là lệnh chạy server. Phạm vi mặc định là `local`: chỉ mình bạn, chỉ project này.

```powershell
claude mcp add --env "VUON_DB=$PWD/vuon.json" --transport stdio vuon -- python $server
```

Kiểm tra kết nối. Cần thấy `vuon` ở trạng thái Connected:

```powershell
claude mcp list
```

Mở Claude Code:

```powershell
claude
```

Thử bốn việc trong phiên đó:

1. Gõ `/mcp` để xem server và các tool.
2. Hỏi "cây C-001 tên gì?". Claude xin gọi `tra_cay`.
3. Gõ `/mcp__vuon__lap_lich_tuoi A`. Đây là prompt, chỉ bạn khởi động được.
4. Gõ `@vuon:vuon://quy-trinh/tuoi` kèm một câu hỏi. Đây là resource, bạn tự đính kèm.

Đổi tên `vuon.json` rồi hỏi lại câu 2. Claude phải nói là **không tra được**, đừng nói là không có cây.

Xong thì gỡ server:

```powershell
claude mcp remove vuon
```

Nguồn: [Claude Code, trang MCP](https://code.claude.com/docs/en/mcp)
