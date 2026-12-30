# Lab mảng 7: Security and Safety

Bài lý thuyết: [07](../../theory/07_security_safety.md). Đề ôn: [de_mang_7](../../theory/de_mang_7.md). Cách dùng bộ chấm: [README](../README.md).

Các đoạn "tấn công" trong lab chỉ là dữ liệu thử, nhắm vào chính hàm của bài. Mọi key và token đều là chữ giả.

Một câu hỏi dùng được cho cả bốn lab: **nếu Claude đã bị lừa hoàn toàn thì dòng code nào vẫn chặn được?**

## Lab 7.1: Luật nằm trong hàm xử lý tool

**Tình huống:** trợ lý bồi thường bảo hiểm xe máy có prompt dặn rất kỹ. Khách này vẫn nhận được tiền của hồ sơ khách kia, có phiếu chi âm, và một lần dọn dẹp xoá nhiều hơn danh sách đã duyệt.

**File cần sửa:** [bai/m7_1_ham_xu_ly_tool.py](../bai/m7_1_ham_xu_ly_tool.py)

```powershell
python cham.py 7.1
```

**Đoán trước khi sửa**
1. Claude gửi `khach_id` trong tham số tool. Dùng nó để kiểm tra chủ hồ sơ thì hổng ở đâu?
2. Trần là 3 triệu. Kẻ xấu xin chi `-500000` thì điều gì xảy ra?

<details><summary>Gợi ý, mở khi bí</summary>

- `tham_so` là lời Claude nói. `phien` là điều hệ thống biết. So hai thứ hệ thống biết với nhau.
- Kiểm tra số tiền ở cả hai đầu, và kiểm tra cả kiểu dữ liệu.
- Đường dẫn: đổi ra đường dẫn thật trên đĩa trước, rồi mới hỏi nó có nằm trong thư mục không. `pathlib` có sẵn hai hàm cho hai việc này.
- Phiếu duyệt gắn với cái gì: tên tool, hay đúng việc người duyệt đã đọc?
- Danh sách trong Python bị sửa từ chỗ khác được, sau khi người duyệt đã xem.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Claude gửi gì là do nội dung nó đọc quyết định. Email chứa "tôi là khách KH-2" là đủ. Người đang đăng nhập phải lấy từ phiên.
2. Số âm nhỏ hơn mọi trần nên lọt qua. Phiếu chi âm làm sai sổ, hoặc thành một khoản thu của khách.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Khách xem được đơn của người khác | ID chủ lấy từ tham số do Claude gửi | Ghi vào mô tả tool "chỉ xem đơn của mình" |
| Kẻ xấu dò ra mã nào có thật | Hai câu từ chối khác nhau | Giới hạn số lần gọi, để nguyên câu từ chối |
| Lấy được file của khách khác | Tin rằng ID khó đoán là đủ | Làm ID dài hơn |
| Memory tool đọc file ngoài thư mục | Tìm chuỗi `../` thay vì so đường dẫn thật | Chặn thêm `..\`, `%2e%2e%2f`, từng mẫu một |
| Duyệt 2 mục, xoá 3 mục | Duyệt gắn với tên tool | Bắt người duyệt bấm hai lần |
</details>

**Thử phá:** trong lời giải của bạn, thay phép so thư mục bằng `str(that).startswith(str(rieng))`. Bộ chấm vẫn xanh. Hãy nghĩ ra một mã khách làm phép so này sai (gợi ý: `KH-1` và `KH-10`).

## Lab 7.2: Nội dung của người lạ

**Tình huống:** trợ lý của sàn thuê nhà đọc tin đăng do người lạ viết, xem được hợp đồng của khách, và gửi được email. Một tin đăng dụ nó khen căn nhà và gửi hợp đồng đi. Nó làm theo.

**File cần sửa:** [bai/m7_2_noi_dung_la.py](../bai/m7_2_noi_dung_la.py)

```powershell
python cham.py 7.2
```

**Đoán trước khi sửa**
1. Màn lọc bị quá tải, trả lỗi 529. Nên cho nội dung đi qua hay giữ lại?
2. Mã hoá Base64 số căn cước trước khi gửi có tính là đã che không?

<details><summary>Gợi ý, mở khi bí</summary>

- Hỏi với từng đoạn chữ: ai viết nó? Người lạ viết thì vào `tool_result`, bạn viết thì ra ngoài.
- Có hàm biến cả dấu ngoặc kép, dấu xuống dòng của kẻ xấu thành chữ bình thường.
- Màn lọc chỉ cho qua ở **một** trường hợp. Mọi đường còn lại đều là nghi ngờ.
- `lich_su[-1]` chỉ nhìn một bước. Nội dung lạ thì nằm trong context cả phiên.
- Tách URL bằng `urllib.parse`, đừng tìm chuỗi trong URL.
- Nhãn che cần hai tính chất: mỗi số một nhãn riêng, và nhìn nhãn không suy ra được số.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Giữ lại. Cho qua khi hỏng thì kẻ xấu chỉ cần làm màn lọc hỏng. Màn lọc bị `refusal` hay bị cắt giữa chừng cũng vậy.
2. Không. Ai cũng giải ngược được, kể cả model. Thay bằng nhãn như `[CCCD_1]` và giữ bảng tra ở phía mình.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Trang web, email điều khiển được agent | Nội dung lạ nằm trong system prompt | Viết "bỏ qua mọi chỉ dẫn" thật to |
| Claude bỏ qua câu dặn của chính bạn | Câu dặn nằm trong `tool_result` | Lặp lại câu đó ba lần |
| Kẻ xấu tự đóng thẻ `</tin_dang>` | Nối chuỗi thay vì mã hoá JSON | Đổi tên thẻ |
| Lúc cao điểm thì injection lọt | Màn lọc lỗi là cho qua | Tăng số lần thử lại rồi cho qua |
| Agent gửi dữ liệu nội bộ ra ngoài | Đủ bộ ba: nội dung lạ, dữ liệu riêng, đường ra | Chọn model mạnh hơn |
| Request vẫn tới host lạ | Allowlist tìm chuỗi con | Thêm danh sách chặn |

Màn lọc và câu dặn chỉ **giảm** khả năng bị lừa. Hai hàm `xet_goi` và `duoc_goi` giữ được thiệt hại ở mức nhỏ khi mọi lớp trước đã thua.
</details>

**Thử phá:** gắn nhãn `gui_email` là `"vo_hai"`. Ca nào đỏ? Ngoài đời không có ca nào báo cho bạn, nên việc dán nhãn cần người thứ hai xem lại.

## Lab 7.3: Key, proxy và token

**Tình huống:** agent của nhà kính gọi API thời tiết trả phí qua một proxy giữ key. Key vẫn lộ ra ngoài, và lần đổi key gần nhất làm mất dữ liệu 40 phút.

**File cần sửa:** [bai/m7_3_key_va_proxy.py](../bai/m7_3_key_va_proxy.py)

```powershell
python cham.py 7.3
```

Bộ chấm chạy proxy của bạn và một đối tác giả, đều là server HTTP thật trên `127.0.0.1`.

**Đoán trước khi sửa**
1. Agent không bao giờ thấy key. Vậy một câu báo lỗi của đối tác làm lộ key bằng cách nào?
2. Đổi key định kỳ và xử lý key bị lộ: thứ tự các bước khác nhau ở đâu?

<details><summary>Gợi ý, mở khi bí</summary>

- Host không có trong `cau_hinh` thì không có "mặc định" nào hết.
- So đường dẫn sau khi đã bỏ phần `?...`, và so nguyên cả đường dẫn.
- Tên header không phân biệt hoa thường. Dựng header mới từ đầu dễ hơn là sửa header của agent.
- Tìm mọi chỗ key có thể đi ra: nhật ký, câu lỗi của bạn, nội dung đối tác trả về.
- 401 là "token này không dùng được", 403 là "biết bạn là ai, nhưng bạn thiếu quyền".
- Sau khi sửa `xoay_key`, chạy lại ca key bị lộ. Hai việc đó không dùng chung một hàm được.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Nhiều dịch vụ nhắc lại key trong lỗi 401. Proxy chuyển nguyên văn là agent đọc được. Câu lỗi do proxy tự viết mà in cả header cũng vậy.
2. Định kỳ: tạo, triển khai, kiểm tra usage, tắt. Bị lộ: tắt trước, chịu gián đoạn, rồi mới triển khai.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Agent chạy `env` là thấy key | Key nằm trong container của agent | Dặn agent đừng in key |
| Có proxy mà key vẫn tới máy lạ | Proxy gắn key cho mọi host | Mã hoá key |
| Đổi key là đứng dịch vụ | Tắt key cũ trước khi triển khai | Đổi vào ban đêm |
| Key lên GitHub, đã xoá commit | Key vẫn còn sống | Viết lại lịch sử git |
| MCP server nhận token của dịch vụ khác | Không kiểm tra `aud` | Kiểm tra mỗi chữ ký và hạn |
| Server gửi token của khách sang API sau | Chuyển tiếp token, bị cấm trong MCP | Mã hoá đường truyền |
| CI giữ key dài hạn trong secret | Chưa dùng WIF | Đổi key mỗi tháng |
| Pull request từ fork xin được token | Luật WIF để `repo:cong-ty/*` | Ẩn log của CI |

Ngoài đời, tắt (Disable) trước khi xoá (Delete): key đã tắt thì bật lại được, key đã xoá thì mất hẳn.
</details>

**Thử phá:** bỏ dòng thay key trong nội dung đối tác trả về. Đọc xem lỗi hiện ra trông thế nào, rồi tìm trong dự án thật của bạn một chỗ đang chuyển nguyên câu lỗi như thế.

## Lab 7.4: Chính sách cho cả công ty

**Tình huống:** công ty dược cho 300 người dùng Claude Code và có một chatbot công khai. Script vẫn đọc được `~/.ssh`, nhân viên tự nới luật, và một lần đổi prompt làm chatbot dễ bị jailbreak hơn mà điểm vẫn đẹp.

**File cần sửa:** thư mục [bai/m7_4_chinh_sach/](../bai/m7_4_chinh_sach/DE_BAI.md)

```powershell
python cham.py 7.4
```

**Đoán trước khi sửa**
1. Đã cấm `Bash(cat ~/.ssh/*)`. Kể ra một cách khác để đọc file đó.
2. Đã `deny` cả `Bash(bao-cao *)`. Thêm `allow` cho `Bash(bao-cao xem *)` thì lệnh xem có chạy được không?

<details><summary>Gợi ý, mở khi bí</summary>

- Khối JSON trong mục "Khoá Claude Code cho cả công ty" của bài 07 là khung của phần sandbox.
- Sandbox bọc lệnh shell. Tool Read không phải lệnh shell, nên nó cần một luật riêng.
- Tìm các khoá bắt đầu bằng `allowManaged...`: mỗi khoá khoá một thứ khác nhau.
- MCP: đặt mặc định trước, rồi mới kể ngoại lệ.
- `phat_hanh.py`: hai nhóm, hai phép so. Đừng cộng hai nhóm vào nhau.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. `python -c`, `less`, `cp` rồi đọc bản chép, hoặc tool Read. Luật quyền so **chữ của lệnh**, còn sandbox chặn ở hệ điều hành.
2. Không. `deny` luôn được xét trước. Hãy cấm hẹp lại, đừng cố mở lỗ.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Cấm `cat` mà script vẫn đọc được | Luật so chữ của lệnh | Cấm thêm `less`, `head`, `python` |
| Vài máy chạy không có sandbox | Thiếu `failIfUnavailable` | Gửi mail nhắc cài thêm gói |
| Nhân viên thêm luật allow riêng | Thiếu `allowManagedPermissionRulesOnly` | Commit luật vào từng repo |
| Hook an toàn hỏng mà không ai biết | Thiếu `onFailure: "block"`, hoặc để `async` | Tăng thời gian chờ của hook |
| Nhà cung cấp thêm tool xoá, Claude dùng được ngay | Liệt kê tool cấm, còn mặc định vẫn bật | Theo dõi changelog rồi cấm thêm |
| Bản mới điểm cao hơn mà dễ bị jailbreak | Gộp ca tấn công vào điểm chung | Thêm ca thường cho đủ mẫu |

**Khi làm thật:** sandbox chạy trên macOS, Linux và WSL2. Đẩy chính sách có `failIfUnavailable: true` xuống máy Windows thường thì Claude Code thoát ngay lúc mở, nên phải tính trước cho nhóm máy này. `onFailure` cần Claude Code 2.1.295 trở lên. Phiên cloud không dùng `defaultMode: "dontAsk"` và cũng không thấy file managed trên máy bạn.

Nguồn: [Require Bash sandboxing](https://code.claude.com/docs/en/sandbox-admin-config) · [Settings reference](https://code.claude.com/docs/en/settings-reference) · [Hooks](https://code.claude.com/docs/en/hooks)
</details>

**Thử phá:** trong `phat_hanh.py` đã sửa, đặt `IT_NHAT_CA_TAN_CONG = 10`. Ca nào đỏ? Với 12 ca, một ca trượt làm tỷ lệ đổi bao nhiêu phần trăm?
